from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


# ============================================================
# Amenity create/update
# ============================================================

class AmenityCreate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=150,
    )

    icon: str | None = Field(
        default=None,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=500,
    )

    sort_order: int = Field(
        default=0,
        ge=0,
    )

    is_active: bool = True


class AmenityUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    icon: str | None = Field(
        default=None,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=500,
    )

    sort_order: int | None = Field(
        default=None,
        ge=0,
    )

    is_active: bool | None = None


# ============================================================
# Amenity response
# ============================================================

class AmenityResponse(BaseModel):
    id: int
    name: str
    slug: str

    icon: str | None = None
    description: str | None = None

    sort_order: int
    is_active: bool

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


# ============================================================
# Villa amenity assignment
# ============================================================

class VillaAmenityAssignRequest(BaseModel):
    amenity_ids: list[int] = Field(
        default_factory=list
    )


class VillaAmenityResponse(BaseModel):
    villa_id: int
    amenities: list[AmenityResponse]

    model_config = ConfigDict(
        from_attributes=True
    )