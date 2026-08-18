"""add property category and type to villas

Revision ID: a5faae5fdd19
Revises: f1695102e0dc
Create Date: 2026-07-15 12:07:14.854737
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a5faae5fdd19"
down_revision: Union[str, Sequence[str], None] = "f1695102e0dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


property_category_enum = sa.Enum(
    "RESIDENTIAL",
    "COMMERCIAL",
    name="property_category_enum",
)

property_type_enum = sa.Enum(
    "VILLA",
    "APARTMENT",
    "APARTMENT_BUILDING",
    "BUILDER_FLOOR",
    "FARMHOUSE",
    "RESIDENTIAL_PLOT",
    "COMMERCIAL_SHOP",
    "OFFICE",
    "WAREHOUSE",
    "HOTEL_RESORT",
    name="property_type_enum",
)


def upgrade() -> None:
    bind = op.get_bind()

    property_category_enum.create(
        bind,
        checkfirst=True,
    )

    property_type_enum.create(
        bind,
        checkfirst=True,
    )

    op.add_column(
        "villas",
        sa.Column(
            "property_category",
            property_category_enum,
            nullable=False,
            server_default="RESIDENTIAL",
        ),
    )

    op.add_column(
        "villas",
        sa.Column(
            "property_type",
            property_type_enum,
            nullable=False,
            server_default="VILLA",
        ),
    )

    op.create_index(
        op.f("ix_villas_property_category"),
        "villas",
        ["property_category"],
        unique=False,
    )

    op.create_index(
        op.f("ix_villas_property_type"),
        "villas",
        ["property_type"],
        unique=False,
    )

    # Existing rows fill hone ke baad DB default hata denge.
    op.alter_column(
        "villas",
        "property_category",
        server_default=None,
    )

    op.alter_column(
        "villas",
        "property_type",
        server_default=None,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_villas_property_type"),
        table_name="villas",
    )

    op.drop_index(
        op.f("ix_villas_property_category"),
        table_name="villas",
    )

    op.drop_column(
        "villas",
        "property_type",
    )

    op.drop_column(
        "villas",
        "property_category",
    )

    bind = op.get_bind()

    property_type_enum.drop(
        bind,
        checkfirst=True,
    )

    property_category_enum.drop(
        bind,
        checkfirst=True,
    )