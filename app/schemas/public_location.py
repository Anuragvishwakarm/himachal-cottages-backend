from pydantic import BaseModel, ConfigDict


class PublicLocationVillaResponse(BaseModel):
    id: int
    title: str
    slug: str

    short_description: str | None = None

    price: float | None = None
    area_sqft: float | None = None
    bedrooms: int | None = None
    bathrooms: int | None = None

    address: str | None = None

    status: str
    is_featured: bool

    primary_image_url: str | None = None


class PublicLocationNearbyPlaceResponse(BaseModel):
    id: int
    name: str

    category: str | None = None
    distance_km: float | None = None
    travel_time: str | None = None

    description: str | None = None
    icon: str | None = None

    sort_order: int = 0

    model_config = ConfigDict(
        from_attributes=True
    )


class PublicLocationListResponse(BaseModel):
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

    villa_count: int
    available_villa_count: int

    starting_price: float | None = None
    primary_image_url: str | None = None


class PublicLocationDetailResponse(BaseModel):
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

    villa_count: int
    available_villa_count: int

    starting_price: float | None = None
    primary_image_url: str | None = None

    villas: list[PublicLocationVillaResponse]
    nearby_places: list[PublicLocationNearbyPlaceResponse]