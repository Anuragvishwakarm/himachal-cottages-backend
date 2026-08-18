from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SettingsUpdate(BaseModel):
    website_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )

    tagline: str | None = Field(
        default=None,
        max_length=300,
    )

    logo_url: str | None = Field(
        default=None,
        max_length=500,
    )

    favicon_url: str | None = Field(
        default=None,
        max_length=500,
    )

    hero_title: str | None = Field(
        default=None,
        max_length=300,
    )

    hero_subtitle: str | None = None

    hero_image_url: str | None = Field(
        default=None,
        max_length=500,
    )

    phone: str | None = Field(
        default=None,
        max_length=50,
    )

    whatsapp: str | None = Field(
        default=None,
        max_length=50,
    )

    email: EmailStr | None = None

    office_address: str | None = None

    facebook_url: str | None = Field(
        default=None,
        max_length=500,
    )

    instagram_url: str | None = Field(
        default=None,
        max_length=500,
    )

    youtube_url: str | None = Field(
        default=None,
        max_length=500,
    )

    linkedin_url: str | None = Field(
        default=None,
        max_length=500,
    )

    seo_title: str | None = Field(
        default=None,
        max_length=300,
    )

    seo_description: str | None = None
    seo_keywords: str | None = None

    footer_text: str | None = None
    copyright_text: str | None = None

    brochure_url: str | None = Field(
        default=None,
        max_length=500,
    )

    enquiry_button_text: str | None = Field(
        default=None,
        max_length=150,
    )

    booking_button_text: str | None = Field(
        default=None,
        max_length=150,
    )

    working_days: str | None = Field(
        default=None,
        max_length=200,
    )

    working_hours: str | None = Field(
        default=None,
        max_length=200,
    )

    google_map_url: str | None = Field(
        default=None,
        max_length=1000,
    )

    is_active: bool | None = None


class SettingsResponse(BaseModel):
    id: int

    website_name: str
    tagline: str | None = None

    logo_url: str | None = None
    favicon_url: str | None = None

    hero_title: str | None = None
    hero_subtitle: str | None = None
    hero_image_url: str | None = None

    phone: str | None = None
    whatsapp: str | None = None
    email: EmailStr | None = None
    office_address: str | None = None

    facebook_url: str | None = None
    instagram_url: str | None = None
    youtube_url: str | None = None
    linkedin_url: str | None = None

    seo_title: str | None = None
    seo_description: str | None = None
    seo_keywords: str | None = None

    footer_text: str | None = None
    copyright_text: str | None = None

    brochure_url: str | None = None
    enquiry_button_text: str | None = None
    booking_button_text: str | None = None

    working_days: str | None = None
    working_hours: str | None = None
    google_map_url: str | None = None

    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )