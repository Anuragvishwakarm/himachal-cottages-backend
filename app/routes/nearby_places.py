from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.admin import Admin
from app.schemas.nearby_place import (
    NearbyPlaceCreate,
    NearbyPlaceResponse,
    NearbyPlaceUpdate,
)
from app.services import nearby_place_service


router = APIRouter()


@router.get(
    "/",
    response_model=list[NearbyPlaceResponse],
)
async def list_nearby_places(
    location_id: int | None = Query(
        default=None
    ),
    villa_id: int | None = Query(
        default=None
    ),
    active_only: bool = Query(
        default=False
    ),
    db: AsyncSession = Depends(get_db),
):
    return await nearby_place_service.list_nearby_places(
        db,
        location_id=location_id,
        villa_id=villa_id,
        active_only=active_only,
    )


@router.get(
    "/villa/{villa_id}",
    response_model=list[NearbyPlaceResponse],
)
async def get_villa_nearby_places(
    villa_id: int,
    active_only: bool = Query(
        default=True
    ),
    db: AsyncSession = Depends(get_db),
):
    return await nearby_place_service.list_nearby_places(
        db,
        villa_id=villa_id,
        active_only=active_only,
    )


@router.get(
    "/{nearby_place_id}",
    response_model=NearbyPlaceResponse,
)
async def get_nearby_place(
    nearby_place_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await nearby_place_service.get_nearby_place(
        db,
        nearby_place_id,
    )


@router.post(
    "/",
    response_model=NearbyPlaceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_nearby_place(
    data: NearbyPlaceCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    return await nearby_place_service.create_nearby_place(
        db,
        data,
    )


@router.put(
    "/{nearby_place_id}",
    response_model=NearbyPlaceResponse,
)
async def update_nearby_place(
    nearby_place_id: int,
    data: NearbyPlaceUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    return await nearby_place_service.update_nearby_place(
        db,
        nearby_place_id,
        data,
    )


@router.delete(
    "/{nearby_place_id}",
)
async def delete_nearby_place(
    nearby_place_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(
        get_current_admin
    ),
):
    return await nearby_place_service.delete_nearby_place(
        db,
        nearby_place_id,
    )