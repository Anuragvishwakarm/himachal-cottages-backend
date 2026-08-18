from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict


class DashboardLocationResponse(BaseModel):
    id: int
    project_name: str
    address: str
    city: str
    state: str
    pincode: str | None = None
    google_map_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


class DashboardSummaryResponse(BaseModel):
    total_villas: int
    available_villas: int
    reserved_villas: int
    sold_villas: int

    total_enquiries: int
    new_enquiries: int
    contacted_enquiries: int
    converted_enquiries: int

    total_site_visits: int
    pending_site_visits: int
    confirmed_site_visits: int
    completed_site_visits: int

    today_enquiries: int
    today_site_visits: int


class RecentVillaResponse(BaseModel):
    id: int
    title: str
    slug: str
    price: float
    status: str
    is_featured: bool
    created_at: datetime

    location: DashboardLocationResponse | None = None

    model_config = ConfigDict(from_attributes=True)


class RecentEnquiryResponse(BaseModel):
    id: int
    name: str
    phone: str
    email: str | None = None
    villa_id: int | None = None
    subject: str | None = None
    status: str
    source: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecentSiteVisitResponse(BaseModel):
    id: int
    villa_id: int | None = None
    name: str
    phone: str
    email: str | None = None
    city: str | None = None
    visit_date: date
    visit_time: time
    number_of_visitors: int
    transport_required: bool
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)