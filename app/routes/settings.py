from pathlib import Path
import uuid

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.admin import Admin
from app.schemas.settings import (
    SettingsResponse,
    SettingsUpdate,
)
from app.services import settings_service


router = APIRouter()


UPLOAD_ROOT = Path("uploads/settings")

UPLOAD_DIRECTORIES = {
    "logo": UPLOAD_ROOT / "logo",
    "favicon": UPLOAD_ROOT / "favicon",
    "hero": UPLOAD_ROOT / "hero",
    "brochure": UPLOAD_ROOT / "brochure",
}

for directory in UPLOAD_DIRECTORIES.values():
    directory.mkdir(
        parents=True,
        exist_ok=True,
    )


IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".svg",
    ".ico",
}

PDF_EXTENSIONS = {
    ".pdf",
}

MAX_IMAGE_SIZE = 5 * 1024 * 1024
MAX_BROCHURE_SIZE = 20 * 1024 * 1024


def delete_local_file(
    file_url: str | None,
) -> None:
    if not file_url:
        return

    if not file_url.startswith(
        "/uploads/settings/"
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


async def save_asset(
    file: UploadFile,
    asset_type: str,
) -> str:
    if asset_type not in UPLOAD_DIRECTORIES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid settings asset type",
        )

    original_filename = file.filename or ""

    extension = Path(
        original_filename
    ).suffix.lower()

    if asset_type == "brochure":
        allowed_extensions = PDF_EXTENSIONS
        max_size = MAX_BROCHURE_SIZE
        error_message = "Only PDF brochure is allowed"
    else:
        allowed_extensions = IMAGE_EXTENSIONS
        max_size = MAX_IMAGE_SIZE
        error_message = (
            "Only JPG, JPEG, PNG, WEBP, SVG "
            "and ICO image files are allowed"
        )

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_message,
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )

    if len(content) > max_size:
        size_mb = max_size // (
            1024 * 1024
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"File size must not exceed "
                f"{size_mb} MB"
            ),
        )

    unique_filename = (
        f"{uuid.uuid4().hex}{extension}"
    )

    target_directory = (
        UPLOAD_DIRECTORIES[asset_type]
    )

    target_path = (
        target_directory / unique_filename
    )

    target_path.write_bytes(content)

    return (
        f"/uploads/settings/"
        f"{asset_type}/"
        f"{unique_filename}"
    )


@router.get(
    "/",
    response_model=SettingsResponse,
)
async def get_public_settings(
    db: AsyncSession = Depends(get_db),
):
    return await settings_service.get_settings(
        db
    )


@router.put(
    "/",
    response_model=SettingsResponse,
)
async def update_website_settings(
    data: SettingsUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    return await settings_service.update_settings(
        db,
        data,
    )


@router.post(
    "/upload/{asset_type}",
)
async def upload_settings_asset(
    asset_type: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    settings = await settings_service.get_settings(
        db
    )

    field_mapping = {
        "logo": "logo_url",
        "favicon": "favicon_url",
        "hero": "hero_image_url",
        "brochure": "brochure_url",
    }

    field_name = field_mapping.get(
        asset_type
    )

    if not field_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid settings asset type",
        )

    old_url = getattr(
        settings,
        field_name,
        None,
    )

    new_url = await save_asset(
        file,
        asset_type,
    )

    try:
        setattr(
            settings,
            field_name,
            new_url,
        )

        await db.commit()
        await db.refresh(settings)

        delete_local_file(old_url)

        return {
            "asset_type": asset_type,
            "url": new_url,
            "message": (
                f"{asset_type.title()} "
                "uploaded successfully"
            ),
        }

    except Exception:
        await db.rollback()
        delete_local_file(new_url)
        raise