from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.location import Location
from app.models.nearby_place import NearbyPlace
from app.models.villa import Villa
from app.models.villa_image import VillaImage


def get_primary_image_url(
    villa: Villa,
) -> str | None:
    """
    Return primary villa image.

    Priority:
    1. is_primary=True
    2. lowest sort_order
    3. lowest image id
    """

    images = list(villa.images or [])

    if not images:
        return None

    primary_image = next(
        (
            image
            for image in images
            if image.is_primary
        ),
        None,
    )

    if primary_image:
        return primary_image.image_url

    sorted_images = sorted(
        images,
        key=lambda image: (
            image.sort_order,
            image.id,
        ),
    )

    return sorted_images[0].image_url


def build_villa_response(
    villa: Villa,
) -> dict:
    return {
        "id": villa.id,
        "title": villa.title,
        "slug": villa.slug,
        "short_description":
            villa.short_description,
        "price": villa.price,
        "area_sqft": villa.area_sqft,
        "bedrooms": villa.bedrooms,
        "bathrooms": villa.bathrooms,
        "address": villa.address,
        "status": villa.status,
        "is_featured": villa.is_featured,
        "primary_image_url":
            get_primary_image_url(villa),
    }


def get_starting_price(
    villas: list[Villa],
) -> float | None:
    prices = [
        float(villa.price)
        for villa in villas
        if villa.price is not None
        and villa.status == "AVAILABLE"
    ]

    if not prices:
        return None

    return min(prices)


def get_location_primary_image(
    villas: list[Villa],
) -> str | None:
    """
    Location ke liye image choose karega:

    1. Featured villa primary image
    2. Kisi bhi active villa ki primary image
    """

    featured_villas = sorted(
        villas,
        key=lambda villa: (
            not villa.is_featured,
            villa.id,
        ),
    )

    for villa in featured_villas:
        image_url = get_primary_image_url(
            villa
        )

        if image_url:
            return image_url

    return None


async def get_public_locations(
    db: AsyncSession,
) -> list[dict]:
    location_result = await db.execute(
        select(Location)
        .where(
            Location.is_active.is_(True)
        )
        .order_by(
            Location.project_name.asc()
        )
    )

    locations = list(
        location_result.scalars().all()
    )

    response: list[dict] = []

    for location in locations:
        villa_result = await db.execute(
            select(Villa)
            .options(
                selectinload(Villa.images)
            )
            .where(
                Villa.location_id
                == location.id,
                Villa.is_active.is_(True),
            )
            .order_by(
                Villa.is_featured.desc(),
                Villa.id.desc(),
            )
        )

        villas = list(
            villa_result.scalars().all()
        )

        available_villas = [
            villa
            for villa in villas
            if villa.status == "AVAILABLE"
        ]

        response.append(
            {
                "id": location.id,
                "project_name":
                    location.project_name,
                "address":
                    location.address,
                "city":
                    location.city,
                "state":
                    location.state,
                "pincode":
                    location.pincode,
                "google_map_url":
                    location.google_map_url,
                "latitude":
                    location.latitude,
                "longitude":
                    location.longitude,
                "contact_phone":
                    location.contact_phone,
                "contact_email":
                    location.contact_email,
                "villa_count":
                    len(villas),
                "available_villa_count":
                    len(available_villas),
                "starting_price":
                    get_starting_price(
                        villas
                    ),
                "primary_image_url":
                    get_location_primary_image(
                        villas
                    ),
            }
        )

    return response


async def get_public_location_detail(
    db: AsyncSession,
    location_id: int,
) -> dict:
    location_result = await db.execute(
        select(Location).where(
            Location.id == location_id,
            Location.is_active.is_(True),
        )
    )

    location = (
        location_result.scalar_one_or_none()
    )

    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found",
        )

    villa_result = await db.execute(
        select(Villa)
        .options(
            selectinload(Villa.images)
        )
        .where(
            Villa.location_id == location.id,
            Villa.is_active.is_(True),
        )
        .order_by(
            Villa.is_featured.desc(),
            Villa.id.desc(),
        )
    )

    villas = list(
        villa_result.scalars().all()
    )

    available_villas = [
        villa
        for villa in villas
        if villa.status == "AVAILABLE"
    ]

    nearby_result = await db.execute(
        select(NearbyPlace)
        .where(
            NearbyPlace.location_id
            == location.id,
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

    return {
        "id": location.id,
        "project_name":
            location.project_name,
        "address":
            location.address,
        "city":
            location.city,
        "state":
            location.state,
        "pincode":
            location.pincode,
        "google_map_url":
            location.google_map_url,
        "latitude":
            location.latitude,
        "longitude":
            location.longitude,
        "contact_phone":
            location.contact_phone,
        "contact_email":
            location.contact_email,

        "villa_count":
            len(villas),

        "available_villa_count":
            len(available_villas),

        "starting_price":
            get_starting_price(villas),

        "primary_image_url":
            get_location_primary_image(
                villas
            ),

        "villas": [
            build_villa_response(villa)
            for villa in villas
        ],

        "nearby_places":
            nearby_places,
    }