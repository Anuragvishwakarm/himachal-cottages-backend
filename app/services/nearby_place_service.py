from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.location import Location
from app.models.nearby_place import NearbyPlace
from app.models.villa import Villa
from app.schemas.nearby_place import (
    NearbyPlaceCreate,
    NearbyPlaceUpdate,
)


def nearby_place_query():
    return (
        select(NearbyPlace)
        .options(
            selectinload(
                NearbyPlace.location
            ),
            selectinload(
                NearbyPlace.villa
            ),
        )
    )


async def get_nearby_place_or_404(
    db: AsyncSession,
    nearby_place_id: int,
) -> NearbyPlace:
    result = await db.execute(
        nearby_place_query().where(
            NearbyPlace.id == nearby_place_id
        )
    )

    nearby_place = result.scalar_one_or_none()

    if not nearby_place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nearby place not found",
        )

    return nearby_place


async def validate_location(
    db: AsyncSession,
    location_id: int,
) -> Location:
    result = await db.execute(
        select(Location).where(
            Location.id == location_id
        )
    )

    location = result.scalar_one_or_none()

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found",
        )

    return location


async def validate_villa_for_location(
    db: AsyncSession,
    villa_id: int,
    location_id: int,
) -> Villa:
    result = await db.execute(
        select(Villa).where(
            Villa.id == villa_id,
            Villa.location_id == location_id,
        )
    )

    villa = result.scalar_one_or_none()

    if not villa:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Selected villa does not belong "
                "to the selected location"
            ),
        )

    return villa


async def list_nearby_places(
    db: AsyncSession,
    location_id: int | None = None,
    villa_id: int | None = None,
    active_only: bool = False,
) -> list[NearbyPlace]:
    query = nearby_place_query()

    if location_id is not None:
        query = query.where(
            NearbyPlace.location_id == location_id
        )

    if villa_id is not None:
        query = query.where(
            NearbyPlace.villa_id == villa_id
        )

    if active_only:
        query = query.where(
            NearbyPlace.is_active.is_(True)
        )

    query = query.order_by(
        NearbyPlace.sort_order.asc(),
        NearbyPlace.id.asc(),
    )

    result = await db.execute(query)

    return list(
        result.scalars().unique().all()
    )


async def get_nearby_place(
    db: AsyncSession,
    nearby_place_id: int,
) -> NearbyPlace:
    return await get_nearby_place_or_404(
        db,
        nearby_place_id,
    )


async def create_nearby_place(
    db: AsyncSession,
    data: NearbyPlaceCreate,
) -> NearbyPlace:
    await validate_location(
        db,
        data.location_id,
    )

    await validate_villa_for_location(
        db,
        data.villa_id,
        data.location_id,
    )

    nearby_place = NearbyPlace(
        **data.model_dump()
    )

    db.add(nearby_place)
    await db.commit()

    return await get_nearby_place_or_404(
        db,
        nearby_place.id,
    )


async def update_nearby_place(
    db: AsyncSession,
    nearby_place_id: int,
    data: NearbyPlaceUpdate,
) -> NearbyPlace:
    nearby_place = await get_nearby_place_or_404(
        db,
        nearby_place_id,
    )

    update_data = data.model_dump(
        exclude_unset=True
    )

    target_location_id = update_data.get(
        "location_id",
        nearby_place.location_id,
    )

    target_villa_id = update_data.get(
        "villa_id",
        nearby_place.villa_id,
    )

    await validate_location(
        db,
        target_location_id,
    )

    await validate_villa_for_location(
        db,
        target_villa_id,
        target_location_id,
    )

    for key, value in update_data.items():
        setattr(
            nearby_place,
            key,
            value,
        )

    await db.commit()

    return await get_nearby_place_or_404(
        db,
        nearby_place.id,
    )


async def delete_nearby_place(
    db: AsyncSession,
    nearby_place_id: int,
):
    nearby_place = await get_nearby_place_or_404(
        db,
        nearby_place_id,
    )

    await db.delete(nearby_place)
    await db.commit()

    return {
        "message": "Nearby place deleted successfully"
    }