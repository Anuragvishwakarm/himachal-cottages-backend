"""create settings table

Revision ID: 58aa6aeea39f
Revises: eb06aa3f7fcb
Create Date: 2026-07-13 17:43:20.513280
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "58aa6aeea39f"
down_revision: Union[str, Sequence[str], None] = "eb06aa3f7fcb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "settings",
        sa.Column(
            "id",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "website_name",
            sa.String(length=200),
            nullable=False,
        ),
        sa.Column(
            "tagline",
            sa.String(length=300),
            nullable=True,
        ),
        sa.Column(
            "logo_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "favicon_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "hero_title",
            sa.String(length=300),
            nullable=True,
        ),
        sa.Column(
            "hero_subtitle",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "hero_image_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "phone",
            sa.String(length=50),
            nullable=True,
        ),
        sa.Column(
            "whatsapp",
            sa.String(length=50),
            nullable=True,
        ),
        sa.Column(
            "email",
            sa.String(length=200),
            nullable=True,
        ),
        sa.Column(
            "office_address",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "facebook_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "instagram_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "youtube_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "linkedin_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "seo_title",
            sa.String(length=300),
            nullable=True,
        ),
        sa.Column(
            "seo_description",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "seo_keywords",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "footer_text",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "copyright_text",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "brochure_url",
            sa.String(length=500),
            nullable=True,
        ),
        sa.Column(
            "enquiry_button_text",
            sa.String(length=150),
            nullable=True,
        ),
        sa.Column(
            "booking_button_text",
            sa.String(length=150),
            nullable=True,
        ),
        sa.Column(
            "working_days",
            sa.String(length=200),
            nullable=True,
        ),
        sa.Column(
            "working_hours",
            sa.String(length=200),
            nullable=True,
        ),
        sa.Column(
            "google_map_url",
            sa.String(length=1000),
            nullable=True,
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_settings_id"),
        "settings",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_settings_id"),
        table_name="settings",
    )

    op.drop_table("settings")