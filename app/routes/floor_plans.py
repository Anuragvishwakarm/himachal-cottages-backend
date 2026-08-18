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
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.admin import Admin
from app.schemas.floor_plan import (
    FloorPlanCreate,
    FloorPlanResponse,
    FloorPlanUpdate,
)
from app.services import floor_plan_service


router = APIRouter()


# ============================================================
# Upload configuration
# ============================================================

IMAGE_UPLOAD_DIR = Path(
    "uploads/floor-plans/images"
)

PDF_UPLOAD_DIR = Path(
    "uploads/floor-plans/pdfs"
)

IMAGE_UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

PDF_UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

ALLOWED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}

ALLOWED_PDF_EXTENSIONS = {
    ".pdf",
}

MAX_IMAGE_SIZE = 5 * 1024 * 1024
MAX_PDF_SIZE = 15 * 1024 * 1024


async def save_upload_file(
    upload: UploadFile,
    target_directory: Path,
    allowed_extensions: set[str],
    max_size: int,
) -> str:
    filename = upload.filename or ""

    extension = Path(
        filename
    ).suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file format",
        )

    content = await upload.read()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )

    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is too large",
        )

    unique_filename = (
        f"{uuid.uuid4().hex}{extension}"
    )

    target_path = (
        target_directory / unique_filename
    )

    target_path.write_bytes(content)

    return unique_filename


def delete_local_file(
    file_url: str | None,
) -> None:
    if not file_url:
        return

    if not file_url.startswith(
        "/uploads/floor-plans/"
    ):
        return

    file_path = Path(
        file_url.removeprefix("/")
    )

    if (
        file_path.exists()
        and file_path.is_file()
    ):
        file_path.unlink()


# ============================================================
# Public routes
# ============================================================

@router.get(
    "/villa/{villa_id}",
    response_model=list[FloorPlanResponse],
)
async def get_villa_floor_plans(
    villa_id: int,
    active_only: bool = Query(
        default=True
    ),
    db: AsyncSession = Depends(get_db),
):
    return await floor_plan_service.list_floor_plans(
        db,
        villa_id=villa_id,
        active_only=active_only,
    )


@router.get(
    "/",
    response_model=list[FloorPlanResponse],
)
async def list_floor_plans(
    villa_id: int | None = Query(
        default=None
    ),
    active_only: bool = Query(
        default=True
    ),
    db: AsyncSession = Depends(get_db),
):
    return await floor_plan_service.list_floor_plans(
        db,
        villa_id=villa_id,
        active_only=active_only,
    )


# ============================================================
# Admin upload routes
#
# IMPORTANT:
# These routes must stay before "/{floor_plan_id}".
# ============================================================

@router.post(
    "/upload",
    response_model=FloorPlanResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_floor_plan_with_files(
    villa_id: int = Form(...),
    title: str = Form(...),
    floor_name: str | None = Form(
        default=None
    ),
    description: str | None = Form(
        default=None
    ),
    bedrooms: int | None = Form(
        default=None
    ),
    bathrooms: int | None = Form(
        default=None
    ),
    balconies: int | None = Form(
        default=None
    ),
    area_sqft: float | None = Form(
        default=None
    ),
    display_order: int = Form(
        default=0
    ),
    is_active: bool = Form(
        default=True
    ),
    image: UploadFile | None = File(
        default=None
    ),
    pdf: UploadFile | None = File(
        default=None
    ),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    data = FloorPlanCreate(
        villa_id=villa_id,
        title=title,
        floor_name=floor_name,
        description=description,
        bedrooms=bedrooms,
        bathrooms=bathrooms,
        balconies=balconies,
        area_sqft=area_sqft,
        display_order=display_order,
        is_active=is_active,
    )

    floor_plan = (
        await floor_plan_service
        .create_floor_plan(
            db,
            data,
        )
    )

    saved_image_url: str | None = None
    saved_pdf_url: str | None = None

    try:
        if image is not None:
            image_filename = (
                await save_upload_file(
                    image,
                    IMAGE_UPLOAD_DIR,
                    ALLOWED_IMAGE_EXTENSIONS,
                    MAX_IMAGE_SIZE,
                )
            )

            saved_image_url = (
                "/uploads/floor-plans/images/"
                f"{image_filename}"
            )

            floor_plan.image_url = (
                saved_image_url
            )

        if pdf is not None:
            pdf_filename = (
                await save_upload_file(
                    pdf,
                    PDF_UPLOAD_DIR,
                    ALLOWED_PDF_EXTENSIONS,
                    MAX_PDF_SIZE,
                )
            )

            saved_pdf_url = (
                "/uploads/floor-plans/pdfs/"
                f"{pdf_filename}"
            )

            floor_plan.pdf_url = (
                saved_pdf_url
            )

            await db.commit()

            return await (
                floor_plan_service
                .get_floor_plan(
                    db,
                    floor_plan.id,
                )
            )



    except Exception:
        await db.rollback()

        delete_local_file(
            saved_image_url
        )

        delete_local_file(
            saved_pdf_url
        )

        raise


@router.put(
    "/{floor_plan_id}/upload",
    response_model=FloorPlanResponse,
)
async def update_floor_plan_with_files(
    floor_plan_id: int,
    villa_id: int | None = Form(
        default=None
    ),
    title: str | None = Form(
        default=None
    ),
    floor_name: str | None = Form(
        default=None
    ),
    description: str | None = Form(
        default=None
    ),
    bedrooms: int | None = Form(
        default=None
    ),
    bathrooms: int | None = Form(
        default=None
    ),
    balconies: int | None = Form(
        default=None
    ),
    area_sqft: float | None = Form(
        default=None
    ),
    display_order: int | None = Form(
        default=None
    ),
    is_active: bool | None = Form(
        default=None
    ),
    image: UploadFile | None = File(
        default=None
    ),
    pdf: UploadFile | None = File(
        default=None
    ),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    old_floor_plan = (
        await floor_plan_service
        .get_floor_plan(
            db,
            floor_plan_id,
        )
    )

    old_image_url = (
        old_floor_plan.image_url
    )

    old_pdf_url = (
        old_floor_plan.pdf_url
    )

    update_values = {}

    if villa_id is not None:
        update_values["villa_id"] = (
            villa_id
        )

    if title is not None:
        update_values["title"] = title

    if floor_name is not None:
        update_values["floor_name"] = (
            floor_name
        )

    if description is not None:
        update_values["description"] = (
            description
        )

    if bedrooms is not None:
        update_values["bedrooms"] = (
            bedrooms
        )

    if bathrooms is not None:
        update_values["bathrooms"] = (
            bathrooms
        )

    if balconies is not None:
        update_values["balconies"] = (
            balconies
        )

    if area_sqft is not None:
        update_values["area_sqft"] = (
            area_sqft
        )

    if display_order is not None:
        update_values[
            "display_order"
        ] = display_order

    if is_active is not None:
        update_values["is_active"] = (
            is_active
        )

    update_data = FloorPlanUpdate(
        **update_values
    )

    floor_plan = (
        await floor_plan_service
        .update_floor_plan(
            db,
            floor_plan_id,
            update_data,
        )
    )

    new_image_url: str | None = None
    new_pdf_url: str | None = None

    try:
        if image is not None:
            image_filename = (
                await save_upload_file(
                    image,
                    IMAGE_UPLOAD_DIR,
                    ALLOWED_IMAGE_EXTENSIONS,
                    MAX_IMAGE_SIZE,
                )
            )

            new_image_url = (
                "/uploads/floor-plans/images/"
                f"{image_filename}"
            )

            floor_plan.image_url = (
                new_image_url
            )

        if pdf is not None:
            pdf_filename = (
                await save_upload_file(
                    pdf,
                    PDF_UPLOAD_DIR,
                    ALLOWED_PDF_EXTENSIONS,
                    MAX_PDF_SIZE,
                )
            )

            new_pdf_url = (
                "/uploads/floor-plans/pdfs/"
                f"{pdf_filename}"
            )

            floor_plan.pdf_url = (
                new_pdf_url
            )

            await db.commit()

            if new_image_url is not None:
                delete_local_file(
                    old_image_url
                )

            if new_pdf_url is not None:
                delete_local_file(
                    old_pdf_url
                )

            return await (
                floor_plan_service
                .get_floor_plan(
                    db,
                    floor_plan.id,
                )
            )

        # return floor_plan

    except Exception:
        await db.rollback()

        delete_local_file(
            new_image_url
        )

        delete_local_file(
            new_pdf_url
        )

        raise


# ============================================================
# Single public route
#
# Keep this after "/upload" routes.
# ============================================================

@router.get(
    "/{floor_plan_id}",
    response_model=FloorPlanResponse,
)
async def get_floor_plan(
    floor_plan_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await floor_plan_service.get_floor_plan(
        db,
        floor_plan_id,
    )


# ============================================================
# Existing JSON admin route
#
# Isko API/mobile compatibility ke liye rakh sakte hain.
# Admin frontend upload route use karega.
# ============================================================

@router.post(
    "/",
    response_model=FloorPlanResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_floor_plan(
    data: FloorPlanCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    return await floor_plan_service.create_floor_plan(
        db,
        data,
    )


@router.put(
    "/{floor_plan_id}",
    response_model=FloorPlanResponse,
)
async def update_floor_plan(
    floor_plan_id: int,
    data: FloorPlanUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    return await floor_plan_service.update_floor_plan(
        db,
        floor_plan_id,
        data,
    )


@router.delete(
    "/{floor_plan_id}",
)
async def delete_floor_plan(
    floor_plan_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    floor_plan = (
        await floor_plan_service
        .get_floor_plan(
            db,
            floor_plan_id,
        )
    )

    image_url = floor_plan.image_url
    pdf_url = floor_plan.pdf_url

    result = (
        await floor_plan_service
        .delete_floor_plan(
            db,
            floor_plan_id,
        )
    )

    delete_local_file(image_url)
    delete_local_file(pdf_url)

    return result