from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.public_villa import (
    PublicVillaDetailResponse,
)
from app.services import (
    public_villa_service,
)


router = APIRouter()


@router.get(
    "/{slug}",
    response_model=PublicVillaDetailResponse,
)
async def get_public_villa_detail(
    slug: str,
    db: AsyncSession = Depends(get_db),
):
    return await (
        public_villa_service
        .get_public_villa_by_slug(
            db,
            slug,
        )
    )