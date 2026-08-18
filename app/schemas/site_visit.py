from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


SiteVisitStatus = Literal[
    "PENDING",
    "CONFIRMED",
    "COMPLETED",
    "CANCELLED",
    "NO_SHOW",
]


class SiteVisitBase(BaseModel):
    villa_id: int | None = None

    name: str = Field(
        min_length=2,
        max_length=150,
    )

    phone: str = Field(
        min_length=8,
        max_length=20,
    )

    email: EmailStr | None = None
    city: str | None = None

    visit_date: date
    visit_time: time

    number_of_visitors: int = Field(
        default=1,
        ge=1,
        le=20,
    )

    transport_required: bool = False
    pickup_location: str | None = None
    message: str | None = None

    @model_validator(mode="after")
    def validate_transport_details(self):
        if self.transport_required and not self.pickup_location:
            raise ValueError(
                "pickup_location is required when transport_required is true"
            )

        return self


class SiteVisitCreate(SiteVisitBase):
    pass


class SiteVisitUpdate(BaseModel):
    villa_id: int | None = None
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    city: str | None = None
    visit_date: date | None = None
    visit_time: time | None = None
    number_of_visitors: int | None = Field(
        default=None,
        ge=1,
        le=20,
    )
    transport_required: bool | None = None
    pickup_location: str | None = None
    message: str | None = None


class SiteVisitStatusUpdate(BaseModel):
    status: SiteVisitStatus
    admin_note: str | None = None


class SiteVisitResponse(SiteVisitBase):
    id: int
    status: str
    admin_note: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)