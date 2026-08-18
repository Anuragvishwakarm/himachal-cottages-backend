from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, func

from app.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column


class Settings(Base):
    __tablename__ = "settings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # ----------------------------
    # Website
    # ----------------------------

    website_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        default="Himachal Cottages",
    )

    tagline: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True,
    )

    logo_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    favicon_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # ----------------------------
    # Hero Section
    # ----------------------------

    hero_title: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True,
    )

    hero_subtitle: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    hero_image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # ----------------------------
    # Contact
    # ----------------------------

    phone: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    whatsapp: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    office_address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ----------------------------
    # Social
    # ----------------------------

    facebook_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    instagram_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    youtube_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    linkedin_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # ----------------------------
    # SEO
    # ----------------------------

    seo_title: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True,
    )

    seo_description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    seo_keywords: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ----------------------------
    # Footer
    # ----------------------------

    footer_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    copyright_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ----------------------------
    # CTA
    # ----------------------------

    brochure_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    enquiry_button_text: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    booking_button_text: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    # ----------------------------
    # Business Hours
    # ----------------------------

    working_days: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    working_hours: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    google_map_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    # ----------------------------

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )