from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class LocationBase(BaseModel):
    project_name: str
    address: str
    city: str
    state: str
    pincode: str | None = None
    google_map_url: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    contact_phone: str | None = None
    contact_email: EmailStr | None = None
    is_active: bool = True


class LocationCreate(LocationBase):
    pass


class LocationUpdate(BaseModel):
    project_name: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None
    google_map_url: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    contact_phone: str | None = None
    contact_email: EmailStr | None = None
    is_active: bool | None = None


class LocationResponse(LocationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)