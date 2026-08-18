from datetime import date
from sqlalchemy.orm import selectinload
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enquiry import Enquiry
from app.models.site_visit import SiteVisit
from app.models.villa import Villa


class DashboardRepository:
    @staticmethod
    async def count_villas(
        db: AsyncSession,
        villa_status: str | None = None,
    ) -> int:
        query = select(func.count(Villa.id))

        if villa_status is not None:
            query = query.where(
                Villa.status == villa_status
            )

        result = await db.execute(query)

        return result.scalar_one()


    @staticmethod
    async def count_enquiries(
        db: AsyncSession,
        enquiry_status: str | None = None,
    ) -> int:
        query = select(func.count(Enquiry.id))

        if enquiry_status is not None:
            query = query.where(
                Enquiry.status == enquiry_status
            )

        result = await db.execute(query)

        return result.scalar_one()


    @staticmethod
    async def count_site_visits(
        db: AsyncSession,
        visit_status: str | None = None,
    ) -> int:
        query = select(func.count(SiteVisit.id))

        if visit_status is not None:
            query = query.where(
                SiteVisit.status == visit_status
            )

        result = await db.execute(query)

        return result.scalar_one()


    @staticmethod
    async def count_today_enquiries(
        db: AsyncSession,
    ) -> int:
        today = date.today()

        query = select(
            func.count(Enquiry.id)
        ).where(
            func.date(Enquiry.created_at) == today
        )

        result = await db.execute(query)

        return result.scalar_one()


    @staticmethod
    async def count_today_site_visits(
        db: AsyncSession,
    ) -> int:
        today = date.today()

        query = select(
            func.count(SiteVisit.id)
        ).where(
            SiteVisit.visit_date == today
        )

        result = await db.execute(query)

        return result.scalar_one()


    @staticmethod
    async def get_recent_villas(
        db: AsyncSession,
        limit: int = 5,
    ) -> list[Villa]:
        query = (
            select(Villa)
            .options(
                selectinload(Villa.location)
            )
            .order_by(Villa.created_at.desc())
            .limit(limit)
        )

        result = await db.execute(query)

        return list(result.scalars().all())

    @staticmethod
    async def get_recent_enquiries(
        db: AsyncSession,
        limit: int = 5,
    ) -> list[Enquiry]:
        query = (
            select(Enquiry)
            .order_by(Enquiry.created_at.desc())
            .limit(limit)
        )

        result = await db.execute(query)

        return list(result.scalars().all())


    @staticmethod
    async def get_recent_site_visits(
        db: AsyncSession,
        limit: int = 5,
    ) -> list[SiteVisit]:
        query = (
            select(SiteVisit)
            .order_by(
                SiteVisit.created_at.desc()
            )
            .limit(limit)
        )

        result = await db.execute(query)

        return list(result.scalars().all())