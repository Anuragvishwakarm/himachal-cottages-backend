from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.amenity import Amenity
from app.models.floor_plan import FloorPlan
from app.models.nearby_place import NearbyPlace
from app.models.villa import Villa
from app.models.villa_image import VillaImage


async def get_public_villa_by_slug(
    db: AsyncSession,
    slug: str,
):
    result = await db.execute(
        select(Villa)
        .options(
            selectinload(Villa.location),
            selectinload(Villa.images),
            selectinload(Villa.amenities),
            selectinload(Villa.floor_plans),
        )
        .where(
            Villa.slug == slug,
            Villa.is_active.is_(True),
        )
    )

    villa = result.scalar_one_or_none()

    if not villa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Villa not found",
        )

    images = sorted(
        villa.images,
        key=lambda item: (
            not item.is_primary,
            item.sort_order,
            item.id,
        ),
    )

    amenities = sorted(
        [
            amenity
            for amenity in villa.amenities
            if amenity.is_active
        ],
        key=lambda item: (
            item.sort_order,
            item.name,
        ),
    )

    floor_plans = sorted(
        [
            floor_plan
            for floor_plan in villa.floor_plans
            if floor_plan.is_active
        ],
        key=lambda item: (
            item.display_order,
            item.id,
        ),
    )

    nearby_places = []

    if villa.location_id is not None:
        nearby_result = await db.execute(
            select(NearbyPlace)
            .where(
                NearbyPlace.villa_id == villa.id,
                NearbyPlace.is_active.is_(True),
            )
            .order_by(
                NearbyPlace.sort_order.asc(),
                NearbyPlace.id.asc(),
            )
        )

        nearby_places = list(
            nearby_result.scalars().all()
        )

    similar_query = (
        select(Villa)
        .options(
            selectinload(Villa.images)
        )
        .where(
            Villa.id != villa.id,
            Villa.is_active.is_(True),
        )
        .order_by(
            Villa.is_featured.desc(),
            Villa.id.desc(),
        )
        .limit(4)
    )

    if villa.location_id is not None:
        similar_query = similar_query.where(
            Villa.location_id
            == villa.location_id
        )

    similar_result = await db.execute(
        similar_query
    )

    similar_villas = []

    for item in similar_result.scalars().all():
        primary_image = next(
            (
                image
                for image in item.images
                if image.is_primary
            ),
            None,
        )

        if primary_image is None and item.images:
            primary_image = sorted(
                item.images,
                key=lambda image: (
                    image.sort_order,
                    image.id,
                ),
            )[0]

        similar_villas.append(
            {
                "id": item.id,
                "title": item.title,
                "slug": item.slug,
                "short_description":
                    item.short_description,
                "price": item.price,
                "area_sqft": item.area_sqft,
                "bedrooms": item.bedrooms,
                "bathrooms": item.bathrooms,
                "status": item.status,
                "is_featured":
                    item.is_featured,
                "primary_image_url":
                    primary_image.image_url
                    if primary_image
                    else None,
            }
        )

    return {
        "id": villa.id,
        "title": villa.title,
        "slug": villa.slug,
        "short_description":
            villa.short_description,
        "description": villa.description,
        "price": villa.price,
        "area_sqft": villa.area_sqft,
        "bedrooms": villa.bedrooms,
        "bathrooms": villa.bathrooms,
        "address": villa.address,
        "status": villa.status,
        "is_featured": villa.is_featured,
        "is_active": villa.is_active,
        "created_at": villa.created_at,
        "updated_at": villa.updated_at,
        "location": villa.location,
        "images": images,
        "amenities": amenities,
        "floor_plans": floor_plans,
        "nearby_places": nearby_places,
        "similar_villas": similar_villas,
    }