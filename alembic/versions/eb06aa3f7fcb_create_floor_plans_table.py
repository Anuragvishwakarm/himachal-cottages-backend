"""create floor plans table

Revision ID: eb06aa3f7fcb
Revises: e4b25c286468
Create Date: 2026-07-13 11:20:55.591520
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "eb06aa3f7fcb"
down_revision: Union[str, Sequence[str], None] = "e4b25c286468"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "floor_plans",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("villa_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("slug", sa.String(length=220), nullable=False),
        sa.Column("floor_name", sa.String(length=120), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("image_url", sa.String(length=1000), nullable=True),
        sa.Column("pdf_url", sa.String(length=1000), nullable=True),
        sa.Column("bedrooms", sa.Integer(), nullable=True),
        sa.Column("bathrooms", sa.Integer(), nullable=True),
        sa.Column("balconies", sa.Integer(), nullable=True),
        sa.Column("area_sqft", sa.Float(), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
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
        sa.ForeignKeyConstraint(
            ["villa_id"],
            ["villas.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "villa_id",
            "slug",
            name="uq_floor_plan_villa_slug",
        ),
    )

    op.create_index(
        op.f("ix_floor_plans_id"),
        "floor_plans",
        ["id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_floor_plans_villa_id"),
        "floor_plans",
        ["villa_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_floor_plans_villa_id"),
        table_name="floor_plans",
    )

    op.drop_index(
        op.f("ix_floor_plans_id"),
        table_name="floor_plans",
    )

    op.drop_table("floor_plans")