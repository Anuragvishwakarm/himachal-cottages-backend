from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.admin import Admin
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    RecentEnquiryResponse,
    RecentSiteVisitResponse,
    RecentVillaResponse,
)
from app.services import dashboard_service


router = APIRouter()


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse,
)
async def dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Admin dashboard summary.

    Requires a valid admin JWT token.
    """

    return await dashboard_service.get_dashboard_summary(
        db
    )


@router.get(
    "/recent-villas",
    response_model=list[RecentVillaResponse],
)
async def recent_villas(
    limit: int = Query(
        default=5,
        ge=1,
        le=50,
    ),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Return recently created villas.
    """

    return await dashboard_service.get_recent_villas(
        db,
        limit,
    )


@router.get(
    "/recent-enquiries",
    response_model=list[RecentEnquiryResponse],
)
async def recent_enquiries(
    limit: int = Query(
        default=5,
        ge=1,
        le=50,
    ),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Return latest enquiries.
    """

    return await dashboard_service.get_recent_enquiries(
        db,
        limit,
    )


@router.get(
    "/recent-site-visits",
    response_model=list[RecentSiteVisitResponse],
)
async def recent_site_visits(
    limit: int = Query(
        default=5,
        ge=1,
        le=50,
    ),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Return latest site visit bookings.
    """

    return await dashboard_service.get_recent_site_visits(
        db,
        limit,
    )