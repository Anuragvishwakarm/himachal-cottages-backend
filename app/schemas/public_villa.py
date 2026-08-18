from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PublicVillaImageResponse(BaseModel):
    id: int
    image_url: str
    alt_text: str | None = None
    is_primary: bool
    sort_order: int

    model_config = ConfigDict(
        from_attributes=True
    )


class PublicAmenityResponse(BaseModel):
    id: int
    name: str
    slug: str
    icon: str | None = None
    description: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class PublicFloorPlanResponse(BaseModel):
    id: int
    title: str
    slug: str
    floor_name: str | None = None
    description: str | None = None

    image_url: str | None = None
    pdf_url: str | None = None

    bedrooms: int | None = None
    bathrooms: int | None = None
    balconies: int | None = None
    area_sqft: float | None = None

    display_order: int
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )


class PublicLocationResponse(BaseModel):
    id: int
    project_name: str
    address: str
    city: str
    state: str
    pincode: str | None = None

    google_map_url: str | None = None
    latitude: float | None = None
    longitude: float | None = None

    contact_phone: str | None = None
    contact_email: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class PublicNearbyPlaceResponse(BaseModel):
    id: int
    name: str
    category: str | None = None
    distance_km: float | None = None
    travel_time: str | None = None
    description: str | None = None
    icon: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class SimilarVillaResponse(BaseModel):
    id: int
    title: str
    slug: str

    short_description: str | None = None

    price: float | None = None
    area_sqft: float | None = None
    bedrooms: int | None = None
    bathrooms: int | None = None

    status: str
    is_featured: bool

    primary_image_url: str | None = None


class PublicVillaDetailResponse(BaseModel):
    id: int
    title: str
    slug: str

    short_description: str | None = None
    description: str | None = None

    price: float | None = None
    area_sqft: float | None = None
    bedrooms: int | None = None
    bathrooms: int | None = None

    address: str | None = None

    status: str
    is_featured: bool
    is_active: bool

    created_at: datetime
    updated_at: datetime

    location: PublicLocationResponse | None = None

    images: list[PublicVillaImageResponse]
    amenities: list[PublicAmenityResponse]
    floor_plans: list[PublicFloorPlanResponse]
    nearby_places: list[PublicNearbyPlaceResponse]
    similar_villas: list[SimilarVillaResponse]