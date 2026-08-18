import re

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.location import Location
from app.models.villa import Villa
from app.schemas.villa import (
    VillaCreate,
    VillaUpdate,
)


def generate_slug(value: str) -> str:
    """
    Property title ko URL-friendly slug me convert karta hai.

    Example:
        Kasauli Pine View Villa
        -> kasauli-pine-view-villa
    """
    value = value.strip().lower()

    value = re.sub(
        r"[^a-z0-9]+",
        "-",
        value,
    )

    return value.strip("-")


def villa_detail_query():
    """
    Villa ke saath related Location load karega.

    Isse VillaResponse me nested location object safely
    serialize ho sakega.
    """
    return select(Villa).options(
        selectinload(Villa.location)
    )


async def get_villa_or_404(
    db: AsyncSession,
    villa_id: int,
) -> Villa:
    result = await db.execute(
        villa_detail_query().where(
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


async def validate_location(
    db: AsyncSession,
    location_id: int | None,
) -> Location | None:
    if location_id is None:
        return None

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


async def generate_unique_slug(
    db: AsyncSession,
    title: str,
    exclude_villa_id: int | None = None,
) -> str:
    base_slug = generate_slug(title)

    if not base_slug:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Property title must contain "
                "letters or numbers"
            ),
        )

    slug = base_slug
    counter = 2

    while True:
        query = select(Villa).where(
            Villa.slug == slug
        )

        if exclude_villa_id is not None:
            query = query.where(
                Villa.id != exclude_villa_id
            )

        result = await db.execute(query)

        existing_villa = (
            result.scalar_one_or_none()
        )

        if not existing_villa:
            return slug

        slug = f"{base_slug}-{counter}"
        counter += 1


async def create_villa(
    db: AsyncSession,
    data: VillaCreate,
) -> Villa:
    await validate_location(
        db,
        data.location_id,
    )

    clean_title = data.title.strip()

    if not clean_title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Property title is required",
        )

    slug = await generate_unique_slug(
        db,
        clean_title,
    )

    create_data = data.model_dump(
        exclude={
            "title",
            "slug",
        }
    )

    villa = Villa(
        **create_data,
        title=clean_title,
        slug=slug,
    )

    db.add(villa)

    try:
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    # Create ke baad nested location ke saath record return.
    return await get_villa_or_404(
        db,
        villa.id,
    )


async def list_villas(
    db: AsyncSession,
) -> list[Villa]:
    """
    Saare properties ko nested location ke saath return karega.

    Important:
    Yahan VillaImage query nahi honi chahiye.
    """
    result = await db.execute(
        villa_detail_query().order_by(
            Villa.id.desc()
        )
    )

    return list(
        result.scalars().unique().all()
    )


async def get_villa(
    db: AsyncSession,
    villa_id: int,
) -> Villa:
    return await get_villa_or_404(
        db,
        villa_id,
    )


async def update_villa(
    db: AsyncSession,
    villa_id: int,
    data: VillaUpdate,
) -> Villa:
    villa = await get_villa_or_404(
        db,
        villa_id,
    )

    update_data = data.model_dump(
        exclude_unset=True
    )

    if "location_id" in update_data:
        await validate_location(
            db,
            update_data["location_id"],
        )

    if "title" in update_data:
        raw_title = update_data["title"]

        if raw_title is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Property title cannot be null"
                ),
            )

        clean_title = raw_title.strip()

        if not clean_title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Property title is required",
            )

        update_data["title"] = clean_title

        update_data["slug"] = (
            await generate_unique_slug(
                db,
                clean_title,
                exclude_villa_id=villa.id,
            )
        )

    # Slug frontend se manually update nahi hoga.
    # Title change hone par automatically regenerate hoga.
    if (
        "slug" in update_data
        and "title" not in update_data
    ):
        update_data.pop("slug")

    for field_name, value in update_data.items():
        setattr(
            villa,
            field_name,
            value,
        )

    try:
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    # Updated property ko nested location ke saath return.
    return await get_villa_or_404(
        db,
        villa.id,
    )


async def delete_villa(
    db: AsyncSession,
    villa_id: int,
):
    villa = await get_villa_or_404(
        db,
        villa_id,
    )

    try:
        await db.delete(villa)
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return {
        "message": (
            "Property deleted successfully"
        )
    }