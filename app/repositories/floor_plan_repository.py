from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)
from sqlalchemy.orm import selectinload

from app.models.floor_plan import (
    FloorPlan,
)
from app.models.villa import Villa


class FloorPlanRepository:
    @staticmethod
    def detail_query():
        return select(FloorPlan).options(
            selectinload(
                FloorPlan.villa
            ).selectinload(
                Villa.location
            )
        )

    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        floor_plan_id: int,
    ) -> FloorPlan | None:
        result = await db.execute(
            FloorPlanRepository
            .detail_query()
            .where(
                FloorPlan.id ==
                floor_plan_id
            )
        )

        return (
            result.scalar_one_or_none()
        )

    @staticmethod
    async def get_by_villa_and_slug(
        db: AsyncSession,
        villa_id: int,
        slug: str,
        exclude_id: int | None = None,
    ) -> FloorPlan | None:
        query = select(
            FloorPlan
        ).where(
            FloorPlan.villa_id ==
            villa_id,
            FloorPlan.slug == slug,
        )

        if exclude_id is not None:
            query = query.where(
                FloorPlan.id !=
                exclude_id
            )

        result = await db.execute(
            query
        )

        return (
            result.scalar_one_or_none()
        )

    @staticmethod
    async def list_all(
        db: AsyncSession,
        villa_id: int | None = None,
        active_only: bool = False,
    ) -> list[FloorPlan]:
        query = (
            FloorPlanRepository
            .detail_query()
        )

        if villa_id is not None:
            query = query.where(
                FloorPlan.villa_id ==
                villa_id
            )

        if active_only:
            query = query.where(
                FloorPlan.is_active.is_(
                    True
                )
            )

        query = query.order_by(
            FloorPlan.villa_id.asc(),
            FloorPlan.display_order.asc(),
            FloorPlan.id.asc(),
        )

        result = await db.execute(
            query
        )

        return list(
            result.scalars()
            .unique()
            .all()
        )

    @staticmethod
    async def create(
        db: AsyncSession,
        floor_plan: FloorPlan,
    ) -> FloorPlan:
        db.add(floor_plan)

        try:
            await db.commit()
        except Exception:
            await db.rollback()
            raise

        return await (
            FloorPlanRepository
            .get_by_id(
                db,
                floor_plan.id,
            )
        )

    @staticmethod
    async def save(
        db: AsyncSession,
        floor_plan: FloorPlan,
    ) -> FloorPlan:
        try:
            await db.commit()
        except Exception:
            await db.rollback()
            raise

        return await (
            FloorPlanRepository
            .get_by_id(
                db,
                floor_plan.id,
            )
        )

    @staticmethod
    async def delete(
        db: AsyncSession,
        floor_plan: FloorPlan,
    ) -> None:
        try:
            await db.delete(
                floor_plan
            )
            await db.commit()
        except Exception:
            await db.rollback()
            raise