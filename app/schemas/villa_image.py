from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VillaImageBase(BaseModel):
    image_url: str
    alt_text: str | None = None
    is_primary: bool = False
    sort_order: int = 0


class VillaImageCreate(VillaImageBase):
    villa_id: int


class VillaImageUpdate(BaseModel):
    alt_text: str | None = None
    is_primary: bool | None = None
    sort_order: int | None = None



class VillaImageLocationSummary(BaseModel):
    id: int
    project_name: str
    city: str | None = None
    state: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class VillaImageVillaSummary(BaseModel):
    id: int
    title: str
    location_id: int | None = None
    location: VillaImageLocationSummary | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class VillaImageResponse(BaseModel):
    id: int
    villa_id: int
    image_url: str

    alt_text: str | None = None
    is_primary: bool
    sort_order: int

    villa: VillaImageVillaSummary | None = None

    model_config = ConfigDict(
        from_attributes=True
    )
