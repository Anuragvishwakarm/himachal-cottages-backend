from fastapi import (
    APIRouter,
    Depends,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.public_location import (
    PublicLocationDetailResponse,
    PublicLocationListResponse,
)
from app.services import (
    public_location_service,
)


router = APIRouter()


@router.get(
    "/",
    response_model=list[
        PublicLocationListResponse
    ],
)
async def list_public_locations(
    db: AsyncSession = Depends(get_db),
):
    return await (
        public_location_service
        .get_public_locations(db)
    )


@router.get(
    "/{location_id}",
    response_model=(
        PublicLocationDetailResponse
    ),
)
async def get_public_location_detail(
    location_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await (
        public_location_service
        .get_public_location_detail(
            db,
            location_id,
        )
    )