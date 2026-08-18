from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NearbyLocationSummary(BaseModel):
    id: int
    project_name: str
    city: str | None = None
    state: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class NearbyVillaSummary(BaseModel):
    id: int
    title: str
    slug: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class NearbyPlaceCreate(BaseModel):
    location_id: int
    villa_id: int

    name: str = Field(
        min_length=2,
        max_length=150,
    )

    category: str = Field(
        min_length=2,
        max_length=100,
    )

    distance_km: float | None = Field(
        default=None,
        ge=0,
    )

    travel_time: str | None = Field(
        default=None,
        max_length=100,
    )

    description: str | None = None

    icon: str | None = Field(
        default=None,
        max_length=100,
    )

    sort_order: int = Field(
        default=0,
        ge=0,
    )

    is_active: bool = True


class NearbyPlaceUpdate(BaseModel):
    location_id: int | None = None
    villa_id: int | None = None

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    distance_km: float | None = Field(
        default=None,
        ge=0,
    )

    travel_time: str | None = Field(
        default=None,
        max_length=100,
    )

    description: str | None = None

    icon: str | None = Field(
        default=None,
        max_length=100,
    )

    sort_order: int | None = Field(
        default=None,
        ge=0,
    )

    is_active: bool | None = None


class NearbyPlaceResponse(BaseModel):
    id: int

    location_id: int
    villa_id: int

    location: NearbyLocationSummary | None = None
    villa: NearbyVillaSummary | None = None

    name: str
    category: str

    distance_km: float | None = None
    travel_time: str | None = None

    description: str | None = None
    icon: str | None = None

    sort_order: int
    is_active: bool

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )