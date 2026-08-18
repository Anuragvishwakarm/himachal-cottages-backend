from pathlib import Path
import uuid

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.admin import Admin
from app.models.villa import Villa
from app.models.villa_image import VillaImage
from app.schemas.villa_image import (
    VillaImageResponse,
    VillaImageUpdate,
)


router = APIRouter()

UPLOAD_DIR = Path("uploads/villas")
UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}

MAX_FILE_SIZE = 5 * 1024 * 1024


def villa_image_detail_query():
    """
    VillaImage ke saath related Villa aur Location
    dono eager-load karega.
    """
    return select(VillaImage).options(
        selectinload(
            VillaImage.villa
        ).selectinload(
            Villa.location
        )
    )


async def get_villa_or_404(
    db: AsyncSession,
    villa_id: int,
) -> Villa:
    result = await db.execute(
        select(Villa)
        .options(
            selectinload(
                Villa.location
            )
        )
        .where(
            Villa.id == villa_id
        )
    )

    villa = result.scalar_one_or_none()

    if not villa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property not found",
        )

    return villa


async def get_image_or_404(
    db: AsyncSession,
    image_id: int,
) -> VillaImage:
    result = await db.execute(
        villa_image_detail_query().where(
            VillaImage.id == image_id
        )
    )

    villa_image = (
        result.scalar_one_or_none()
    )

    if not villa_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Property image not found",
        )

    return villa_image


async def clear_existing_primary(
    db: AsyncSession,
    villa_id: int,
    exclude_image_id: int | None = None,
) -> None:
    query = select(VillaImage).where(
        VillaImage.villa_id == villa_id,
        VillaImage.is_primary.is_(True),
    )

    if exclude_image_id is not None:
        query = query.where(
            VillaImage.id !=
            exclude_image_id
        )

    result = await db.execute(query)

    existing_primary_images = list(
        result.scalars().all()
    )

    for existing_image in (
        existing_primary_images
    ):
        existing_image.is_primary = False


def delete_local_file(
    image_url: str | None,
) -> None:
    if not image_url:
        return

    if not image_url.startswith(
        "/uploads/villas/"
    ):
        return

    file_path = Path(
        image_url.removeprefix("/")
    )

    if (
        file_path.exists()
        and file_path.is_file()
    ):
        file_path.unlink()


# ============================================================
# Public list endpoints
# ============================================================

@router.get(
    "/",
    response_model=list[
        VillaImageResponse
    ],
)
async def list_villa_images(
    villa_id: int | None = Query(
        default=None
    ),
    primary_only: bool = Query(
        default=False
    ),
    db: AsyncSession = Depends(
        get_db
    ),
):
    query = (
        villa_image_detail_query()
    )

    if villa_id is not None:
        query = query.where(
            VillaImage.villa_id ==
            villa_id
        )

    if primary_only:
        query = query.where(
            VillaImage.is_primary.is_(
                True
            )
        )

    query = query.order_by(
        VillaImage.villa_id.asc(),
        VillaImage.sort_order.asc(),
        VillaImage.id.asc(),
    )

    result = await db.execute(query)

    return list(
        result.scalars()
        .unique()
        .all()
    )


@router.get(
    "/villa/{villa_id}",
    response_model=list[
        VillaImageResponse
    ],
)
async def get_villa_images(
    villa_id: int,
    db: AsyncSession = Depends(
        get_db
    ),
):
    await get_villa_or_404(
        db,
        villa_id,
    )

    result = await db.execute(
        villa_image_detail_query()
        .where(
            VillaImage.villa_id ==
            villa_id
        )
        .order_by(
            VillaImage.sort_order.asc(),
            VillaImage.id.asc(),
        )
    )

    return list(
        result.scalars()
        .unique()
        .all()
    )


@router.get(
    "/{image_id}",
    response_model=VillaImageResponse,
)
async def get_villa_image(
    image_id: int,
    db: AsyncSession = Depends(
        get_db
    ),
):
    return await get_image_or_404(
        db,
        image_id,
    )


# ============================================================
# Admin upload endpoint
# ============================================================

@router.post(
    "/upload",
    response_model=VillaImageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_villa_image(
    villa_id: int = Form(...),
    alt_text: str | None = Form(
        default=None
    ),
    is_primary: bool = Form(
        default=False
    ),
    sort_order: int = Form(
        default=0
    ),
    image: UploadFile = File(...),
    db: AsyncSession = Depends(
        get_db
    ),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    await get_villa_or_404(
        db,
        villa_id,
    )

    original_filename = (
        image.filename or ""
    )

    file_extension = Path(
        original_filename
    ).suffix.lower()

    if (
        file_extension
        not in ALLOWED_EXTENSIONS
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Only JPG, JPEG, PNG and "
                "WEBP files are allowed"
            ),
        )

    file_content = await image.read()

    if not file_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded image is empty",
        )

    if (
        len(file_content) >
        MAX_FILE_SIZE
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Image size must not "
                "exceed 5 MB"
            ),
        )

    unique_filename = (
        f"{uuid.uuid4().hex}"
        f"{file_extension}"
    )

    file_path = (
        UPLOAD_DIR /
        unique_filename
    )

    try:
        file_path.write_bytes(
            file_content
        )

        if is_primary:
            await clear_existing_primary(
                db,
                villa_id,
            )

        image_url = (
            "/uploads/villas/"
            f"{unique_filename}"
        )

        villa_image = VillaImage(
            villa_id=villa_id,
            image_url=image_url,
            alt_text=alt_text,
            is_primary=is_primary,
            sort_order=sort_order,
        )

        db.add(villa_image)
        await db.commit()

        return await get_image_or_404(
            db,
            villa_image.id,
        )

    except Exception:
        await db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise


# ============================================================
# Admin update/delete endpoints
# ============================================================

@router.put(
    "/{image_id}",
    response_model=VillaImageResponse,
)
async def update_villa_image(
    image_id: int,
    payload: VillaImageUpdate,
    db: AsyncSession = Depends(
        get_db
    ),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    villa_image = (
        await get_image_or_404(
            db,
            image_id,
        )
    )

    update_data = (
        payload.model_dump(
            exclude_unset=True
        )
    )

    if (
        update_data.get(
            "is_primary"
        )
        is True
    ):
        await clear_existing_primary(
            db,
            villa_image.villa_id,
            exclude_image_id=(
                villa_image.id
            ),
        )

    for key, value in (
        update_data.items()
    ):
        setattr(
            villa_image,
            key,
            value,
        )

    try:
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return await get_image_or_404(
        db,
        villa_image.id,
    )


@router.delete(
    "/{image_id}",
)
async def delete_villa_image(
    image_id: int,
    db: AsyncSession = Depends(
        get_db
    ),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    villa_image = (
        await get_image_or_404(
            db,
            image_id,
        )
    )

    image_url = (
        villa_image.image_url
    )

    try:
        await db.delete(
            villa_image
        )
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    delete_local_file(
        image_url
    )

    return {
        "message": (
            "Property image "
            "deleted successfully"
        )
    }