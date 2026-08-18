from enum import Enum

from sqlalchemy import Boolean, Enum as SqlEnum, Integer, String, Text,ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Boolean, DateTime, Integer, String, func
from app.core.database import Base
from datetime import datetime
from app.models.amenity import villa_amenities

from sqlalchemy import Enum as SQLEnum

from app.enums.property import (
    PropertyCategory,
    PropertyType,
)

class VillaStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    SOLD = "SOLD"
    HIDDEN = "HIDDEN"


class Villa(Base):
    __tablename__ = "villas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(220), unique=True, index=True, nullable=False)
    short_description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[int | None] = mapped_column(Integer, nullable=True)
    area_sqft: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bedrooms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bathrooms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    main_image_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[VillaStatus] = mapped_column(SqlEnum(VillaStatus), default=VillaStatus.AVAILABLE)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


    property_category: Mapped[PropertyCategory] = mapped_column(
        SQLEnum(
            PropertyCategory,
            name="property_category_enum",
        ),
        default=PropertyCategory.RESIDENTIAL,
        nullable=False,
        index=True,
    )

    property_type: Mapped[PropertyType] = mapped_column(
        SQLEnum(
            PropertyType,
            name="property_type_enum",
        ),
        default=PropertyType.VILLA,
        nullable=False,
        index=True,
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
    images = relationship(
    "VillaImage",
    back_populates="villa",
    cascade="all, delete-orphan",
    )
    site_visits = relationship(
        "SiteVisit",
        back_populates="villa",
    )
    location_id: Mapped[int | None] = mapped_column(
        ForeignKey("locations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    location = relationship(
        "Location",
        back_populates="villas",
    )
    amenities = relationship(
    "Amenity",
    secondary=villa_amenities,
    back_populates="villas",
    lazy="selectin",
)
    
    floor_plans = relationship(
    "FloorPlan",
    back_populates="villa",
    cascade="all, delete-orphan",
    passive_deletes=True,
)
    
    nearby_places = relationship(
    "NearbyPlace",
    back_populates="villa",
    cascade="all, delete-orphan",
    passive_deletes=True,
)
    
    amenities = relationship(
    "Amenity",
    secondary="villa_amenities",
    back_populates="villas",
    lazy="selectin",
)
