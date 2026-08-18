from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.dashboard_repository import DashboardRepository
from app.schemas.dashboard import DashboardSummaryResponse


async def get_dashboard_summary(
    db: AsyncSession,
) -> DashboardSummaryResponse:
    """
    Return dashboard counts and statistics.

    Queries are executed sequentially because one SQLAlchemy
    AsyncSession should not run concurrent database operations.
    """

    total_villas = await DashboardRepository.count_villas(db)

    available_villas = await DashboardRepository.count_villas(
        db,
        "AVAILABLE",
    )

    reserved_villas = await DashboardRepository.count_villas(
        db,
        "RESERVED",
    )

    sold_villas = await DashboardRepository.count_villas(
        db,
        "SOLD",
    )

    total_enquiries = await DashboardRepository.count_enquiries(db)

    new_enquiries = await DashboardRepository.count_enquiries(
        db,
        "NEW",
    )

    contacted_enquiries = await DashboardRepository.count_enquiries(
        db,
        "CONTACTED",
    )

    converted_enquiries = await DashboardRepository.count_enquiries(
        db,
        "CONVERTED",
    )

    total_site_visits = await DashboardRepository.count_site_visits(db)

    pending_site_visits = await DashboardRepository.count_site_visits(
        db,
        "PENDING",
    )

    confirmed_site_visits = await DashboardRepository.count_site_visits(
        db,
        "CONFIRMED",
    )

    completed_site_visits = await DashboardRepository.count_site_visits(
        db,
        "COMPLETED",
    )

    today_enquiries = await DashboardRepository.count_today_enquiries(db)

    today_site_visits = await DashboardRepository.count_today_site_visits(db)

    return DashboardSummaryResponse(
        total_villas=total_villas,
        available_villas=available_villas,
        reserved_villas=reserved_villas,
        sold_villas=sold_villas,
        total_enquiries=total_enquiries,
        new_enquiries=new_enquiries,
        contacted_enquiries=contacted_enquiries,
        converted_enquiries=converted_enquiries,
        total_site_visits=total_site_visits,
        pending_site_visits=pending_site_visits,
        confirmed_site_visits=confirmed_site_visits,
        completed_site_visits=completed_site_visits,
        today_enquiries=today_enquiries,
        today_site_visits=today_site_visits,
    )


async def get_recent_villas(
    db: AsyncSession,
    limit: int,
):
    return await DashboardRepository.get_recent_villas(
        db,
        limit,
    )


async def get_recent_enquiries(
    db: AsyncSession,
    limit: int,
):
    return await DashboardRepository.get_recent_enquiries(
        db,
        limit,
    )


async def get_recent_site_visits(
    db: AsyncSession,
    limit: int,
):
    return await DashboardRepository.get_recent_site_visits(
        db,
        limit,
    )