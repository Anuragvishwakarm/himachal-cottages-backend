from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field
from app.enums.property import (
    PropertyCategory,
    PropertyType,
)

class VillaStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    SOLD = "SOLD"
    HIDDEN = "HIDDEN"

class VillaLocationSummary(BaseModel):
    id: int
    project_name: str
    city: str
    state: str

    model_config = ConfigDict(
        from_attributes=True
    )


class VillaCreate(BaseModel):
    title: str
    slug: str

    property_category: PropertyCategory = (
        PropertyCategory.RESIDENTIAL
    )

    property_type: PropertyType = (
        PropertyType.VILLA
    )

    short_description: str | None = None
    description: str | None = None

    price: float

    area_sqft: float | None = None
    bedrooms: int | None = None
    bathrooms: int | None = None

    address: str | None = None
    location_id: int | None = None

    status: str = "AVAILABLE"
    is_featured: bool = False
    is_active: bool = True


class VillaUpdate(BaseModel):
    title: str | None = None
    slug: str | None = None

    property_category: PropertyCategory | None = None
    property_type: PropertyType | None = None

    short_description: str | None = None
    description: str | None = None

    price: float | None = None

    area_sqft: float | None = None
    bedrooms: int | None = None
    bathrooms: int | None = None

    address: str | None = None
    location_id: int | None = None

    status: str | None = None
    is_featured: bool | None = None
    is_active: bool | None = None


class VillaResponse(BaseModel):
    id: int
    title: str
    slug: str

    property_category: PropertyCategory
    property_type: PropertyType

    short_description: str | None = None
    description: str | None = None

    price: float | None = None
    area_sqft: float | None = None
    bedrooms: int | None = None
    bathrooms: int | None = None

    address: str | None = None
    location_id: int | None = None

    location: VillaLocationSummary | None = None

    status: str
    is_featured: bool
    is_active: bool

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )