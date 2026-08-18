import re

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.amenity import Amenity
from app.models.villa import Villa
from app.schemas.amenity import (
    AmenityCreate,
    AmenityUpdate,
)


# ============================================================
# Slug helpers
# ============================================================

def generate_slug(value: str) -> str:
    value = value.strip().lower()

    value = re.sub(
        r"[^a-z0-9]+",
        "-",
        value,
    )

    return value.strip("-")


async def generate_unique_slug(
    db: AsyncSession,
    name: str,
    exclude_amenity_id: int | None = None,
) -> str:
    base_slug = generate_slug(name)

    if not base_slug:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Amenity name must contain "
                "letters or numbers"
            ),
        )

    slug = base_slug
    counter = 2

    while True:
        query = select(Amenity).where(
            Amenity.slug == slug
        )

        if exclude_amenity_id is not None:
            query = query.where(
                Amenity.id != exclude_amenity_id
            )

        result = await db.execute(query)
        existing = result.scalar_one_or_none()

        if not existing:
            return slug

        slug = f"{base_slug}-{counter}"
        counter += 1


# ============================================================
# Common queries
# ============================================================

def villa_with_amenities_query():
    return select(Villa).options(
        selectinload(Villa.amenities)
    )


async def get_amenity_or_404(
    db: AsyncSession,
    amenity_id: int,
) -> Amenity:
    result = await db.execute(
        select(Amenity).where(
            Amenity.id == amenity_id
        )
    )

    amenity = result.scalar_one_or_none()

    if not amenity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Amenity not found",
        )

    return amenity


async def get_villa_with_amenities_or_404(
    db: AsyncSession,
    villa_id: int,
) -> Villa:
    result = await db.execute(
        villa_with_amenities_query().where(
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


# ============================================================
# Amenity CRUD
# ============================================================

async def list_amenities(
    db: AsyncSession,
    active_only: bool = True,
) -> list[Amenity]:
    query = select(Amenity)

    if active_only:
        query = query.where(
            Amenity.is_active.is_(True)
        )

    query = query.order_by(
        Amenity.sort_order.asc(),
        Amenity.id.asc(),
    )

    result = await db.execute(query)

    return list(
        result.scalars().all()
    )


async def get_amenity(
    db: AsyncSession,
    amenity_id: int,
) -> Amenity:
    return await get_amenity_or_404(
        db,
        amenity_id,
    )


async def create_amenity(
    db: AsyncSession,
    data: AmenityCreate,
) -> Amenity:
    clean_name = data.name.strip()

    if not clean_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amenity name is required",
        )

    slug = await generate_unique_slug(
        db,
        clean_name,
    )

    create_data = data.model_dump(
        exclude={"name"}
    )

    amenity = Amenity(
        **create_data,
        name=clean_name,
        slug=slug,
    )

    db.add(amenity)

    try:
        await db.commit()
        await db.refresh(amenity)

    except Exception:
        await db.rollback()
        raise

    return amenity


async def update_amenity(
    db: AsyncSession,
    amenity_id: int,
    data: AmenityUpdate,
) -> Amenity:
    amenity = await get_amenity_or_404(
        db,
        amenity_id,
    )

    update_data = data.model_dump(
        exclude_unset=True
    )

    # Frontend se slug manually accept nahi karna.
    update_data.pop(
        "slug",
        None,
    )

    if "name" in update_data:
        raw_name = update_data["name"]

        if raw_name is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amenity name cannot be null",
            )

        clean_name = raw_name.strip()

        if not clean_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Amenity name is required",
            )

        update_data["name"] = clean_name

        # Name change hone par slug automatically update hoga.
        update_data["slug"] = (
            await generate_unique_slug(
                db,
                clean_name,
                exclude_amenity_id=amenity.id,
            )
        )

    for field_name, value in update_data.items():
        setattr(
            amenity,
            field_name,
            value,
        )

    try:
        await db.commit()
        await db.refresh(amenity)

    except Exception:
        await db.rollback()
        raise

    return amenity


async def delete_amenity(
    db: AsyncSession,
    amenity_id: int,
):
    amenity = await get_amenity_or_404(
        db,
        amenity_id,
    )

    try:
        await db.delete(amenity)
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return {
        "message": "Amenity deleted successfully"
    }


# ============================================================
# Villa amenity management
# ============================================================

async def get_villa_amenities(
    db: AsyncSession,
    villa_id: int,
) -> Villa:
    return await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )


async def get_amenities_by_ids(
    db: AsyncSession,
    amenity_ids: list[int],
) -> list[Amenity]:
    unique_ids = list(
        dict.fromkeys(amenity_ids)
    )

    if not unique_ids:
        return []

    result = await db.execute(
        select(Amenity).where(
            Amenity.id.in_(unique_ids)
        )
    )

    amenities = list(
        result.scalars().all()
    )

    found_ids = {
        amenity.id
        for amenity in amenities
    }

    missing_ids = [
        amenity_id
        for amenity_id in unique_ids
        if amenity_id not in found_ids
    ]

    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": (
                    "One or more amenities were not found"
                ),
                "missing_amenity_ids": missing_ids,
            },
        )

    return amenities


async def assign_amenities_to_villa(
    db: AsyncSession,
    villa_id: int,
    amenity_ids: list[int],
) -> Villa:
    villa = await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )

    amenities = await get_amenities_by_ids(
        db,
        amenity_ids,
    )

    villa.amenities = amenities

    try:
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )


async def add_amenity_to_villa(
    db: AsyncSession,
    villa_id: int,
    amenity_id: int,
) -> Villa:
    villa = await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )

    amenity = await get_amenity_or_404(
        db,
        amenity_id,
    )

    existing_ids = {
        item.id
        for item in villa.amenities
    }

    if amenity.id not in existing_ids:
        villa.amenities.append(
            amenity
        )

    try:
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )


async def remove_amenity_from_villa(
    db: AsyncSession,
    villa_id: int,
    amenity_id: int,
) -> Villa:
    villa = await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )

    amenity_exists = any(
        amenity.id == amenity_id
        for amenity in villa.amenities
    )

    if not amenity_exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                "This amenity is not assigned "
                "to the selected property"
            ),
        )

    villa.amenities = [
        amenity
        for amenity in villa.amenities
        if amenity.id != amenity_id
    ]

    try:
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return await get_villa_with_amenities_or_404(
        db,
        villa_id,
    )