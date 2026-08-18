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
from app.schemas.amenity import (
    AmenityCreate,
    AmenityResponse,
    AmenityUpdate,
    VillaAmenityAssignRequest,
    VillaAmenityResponse,
)
from app.services import amenity_service


router = APIRouter()


# ============================================================
# Public endpoints
# ============================================================

@router.get(
    "/",
    response_model=list[AmenityResponse],
)
async def list_amenities(
    active_only: bool = Query(default=True),
    db: AsyncSession = Depends(get_db),
):
    return await amenity_service.list_amenities(
        db,
        active_only,
    )


@router.get(
    "/{amenity_id}",
    response_model=AmenityResponse,
)
async def get_amenity(
    amenity_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await amenity_service.get_amenity(
        db,
        amenity_id,
    )


# ============================================================
# Admin endpoints
# ============================================================

@router.post(
    "/",
    response_model=AmenityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_amenity(
    data: AmenityCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    return await amenity_service.create_amenity(
        db,
        data,
    )


@router.put(
    "/{amenity_id}",
    response_model=AmenityResponse,
)
async def update_amenity(
    amenity_id: int,
    data: AmenityUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    return await amenity_service.update_amenity(
        db,
        amenity_id,
        data,
    )


@router.delete("/{amenity_id}")
async def delete_amenity(
    amenity_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    return await amenity_service.delete_amenity(
        db,
        amenity_id,
    )


# ============================================================
# Villa amenity endpoints
# ============================================================

@router.get(
    "/villa/{villa_id}",
    response_model=VillaAmenityResponse,
)
async def get_villa_amenities(
    villa_id: int,
    db: AsyncSession = Depends(get_db),
):
    villa = await amenity_service.get_villa_amenities(
        db,
        villa_id,
    )

    return {
        "villa_id": villa.id,
        "amenities": villa.amenities,
    }


@router.put(
    "/villa/{villa_id}",
    response_model=VillaAmenityResponse,
)
async def assign_villa_amenities(
    villa_id: int,
    data: VillaAmenityAssignRequest,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    villa = await amenity_service.assign_amenities_to_villa(
        db,
        villa_id,
        data.amenity_ids,
    )

    return {
        "villa_id": villa.id,
        "amenities": villa.amenities,
    }


@router.post(
    "/villa/{villa_id}/{amenity_id}",
    response_model=VillaAmenityResponse,
)
async def add_villa_amenity(
    villa_id: int,
    amenity_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    villa = await amenity_service.add_amenity_to_villa(
        db,
        villa_id,
        amenity_id,
    )

    return {
        "villa_id": villa.id,
        "amenities": villa.amenities,
    }


@router.delete(
    "/villa/{villa_id}/{amenity_id}",
    response_model=VillaAmenityResponse,
)
async def remove_villa_amenity(
    villa_id: int,
    amenity_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    villa = await amenity_service.remove_amenity_from_villa(
        db,
        villa_id,
        amenity_id,
    )

    return {
        "villa_id": villa.id,
        "amenities": villa.amenities,
    }