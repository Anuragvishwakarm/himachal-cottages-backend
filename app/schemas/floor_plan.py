from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


# ============================================================
# Nested response summaries
# ============================================================

class FloorPlanLocationSummary(BaseModel):
    id: int
    project_name: str

    city: str | None = None
    state: str | None = None
    pincode: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class FloorPlanVillaSummary(BaseModel):
    id: int
    title: str
    slug: str

    location_id: int | None = None

    location: (
        FloorPlanLocationSummary | None
    ) = None

    model_config = ConfigDict(
        from_attributes=True
    )


# ============================================================
# Create
# ============================================================

class FloorPlanCreate(BaseModel):
    villa_id: int

    title: str = Field(
        min_length=2,
        max_length=200,
    )

    floor_name: str | None = Field(
        default=None,
        max_length=120,
    )

    description: str | None = None

    bedrooms: int | None = Field(
        default=None,
        ge=0,
    )

    bathrooms: int | None = Field(
        default=None,
        ge=0,
    )

    balconies: int | None = Field(
        default=None,
        ge=0,
    )

    area_sqft: float | None = Field(
        default=None,
        gt=0,
    )

    display_order: int = Field(
        default=0,
        ge=0,
    )

    is_active: bool = True


# ============================================================
# Update
# ============================================================

class FloorPlanUpdate(BaseModel):
    villa_id: int | None = None

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )

    floor_name: str | None = Field(
        default=None,
        max_length=120,
    )

    description: str | None = None

    bedrooms: int | None = Field(
        default=None,
        ge=0,
    )

    bathrooms: int | None = Field(
        default=None,
        ge=0,
    )

    balconies: int | None = Field(
        default=None,
        ge=0,
    )

    area_sqft: float | None = Field(
        default=None,
        gt=0,
    )

    display_order: int | None = Field(
        default=None,
        ge=0,
    )

    is_active: bool | None = None


# ============================================================
# Response
# ============================================================

class FloorPlanResponse(BaseModel):
    id: int
    villa_id: int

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

    created_at: datetime
    updated_at: datetime

    villa: FloorPlanVillaSummary | None = None

    model_config = ConfigDict(
        from_attributes=True
    )