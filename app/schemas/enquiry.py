from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr


EnquiryStatus = Literal[
    "NEW",
    "CONTACTED",
    "INTERESTED",
    "CONVERTED",
    "CLOSED",
]


class EnquiryBase(BaseModel):
    name: str
    phone: str
    email: EmailStr | None = None
    villa_id: int | None = None
    subject: str | None = None
    message: str | None = None
    source: str = "WEBSITE"


class EnquiryCreate(EnquiryBase):
    pass


class EnquiryUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    villa_id: int | None = None
    subject: str | None = None
    message: str | None = None
    status: EnquiryStatus | None = None
    source: str | None = None


class EnquiryStatusUpdate(BaseModel):
    status: EnquiryStatus


class EnquiryResponse(EnquiryBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)