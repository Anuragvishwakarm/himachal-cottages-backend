from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.site_visit import SiteVisit
from app.models.villa import Villa
from app.schemas.site_visit import (
    SiteVisitCreate,
    SiteVisitResponse,
    SiteVisitStatusUpdate,
    SiteVisitUpdate,
)
from app.core.dependencies import get_current_admin
from app.models.admin import Admin

router = APIRouter()


async def get_site_visit_or_404(
    site_visit_id: int,
    db: AsyncSession,
) -> SiteVisit:
    result = await db.execute(
        select(SiteVisit).where(
            SiteVisit.id == site_visit_id
        )
    )

    site_visit = result.scalar_one_or_none()

    if not site_visit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Site visit not found",
        )

    return site_visit


async def validate_villa(
    villa_id: int | None,
    db: AsyncSession,
) -> None:
    if villa_id is None:
        return

    result = await db.execute(
        select(Villa).where(
            Villa.id == villa_id
        )
    )

    villa = result.scalar_one_or_none()

    if not villa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Villa not found",
        )


@router.post(
    "/",
    response_model=SiteVisitResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_site_visit(
    payload: SiteVisitCreate,
    db: AsyncSession = Depends(get_db),
):
    await validate_villa(
        payload.villa_id,
        db,
    )

    site_visit = SiteVisit(
        **payload.model_dump(),
        status="PENDING",
    )

    db.add(site_visit)
    await db.commit()
    await db.refresh(site_visit)

    return site_visit


@router.get(
    "/",
    response_model=list[SiteVisitResponse],
)
async def list_site_visits(
    status_filter: str | None = Query(default=None),
    villa_id: int | None = Query(default=None),
    visit_date: date | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    query = select(SiteVisit).order_by(
        SiteVisit.visit_date.asc(),
        SiteVisit.visit_time.asc(),
    )

    if status_filter:
        query = query.where(
            SiteVisit.status == status_filter
        )

    if villa_id is not None:
        query = query.where(
            SiteVisit.villa_id == villa_id
        )

    if visit_date is not None:
        query = query.where(
            SiteVisit.visit_date == visit_date
        )

    result = await db.execute(query)

    return result.scalars().all()


@router.get(
    "/{site_visit_id}",
    response_model=SiteVisitResponse,
)
async def get_site_visit(
    site_visit_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    return await get_site_visit_or_404(
        site_visit_id,
        db,
    )


@router.put(
    "/{site_visit_id}",
    response_model=SiteVisitResponse,
)
async def update_site_visit(
    site_visit_id: int,
    payload: SiteVisitUpdate,
    db: AsyncSession = Depends(get_db),
):
    site_visit = await get_site_visit_or_404(
        site_visit_id,
        db,
    )

    update_data = payload.model_dump(
        exclude_unset=True
    )

    if "villa_id" in update_data:
        await validate_villa(
            update_data["villa_id"],
            db,
        )

    transport_required = update_data.get(
        "transport_required",
        site_visit.transport_required,
    )

    pickup_location = update_data.get(
        "pickup_location",
        site_visit.pickup_location,
    )

    if transport_required and not pickup_location:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "pickup_location is required when "
                "transport_required is true"
            ),
        )

    for key, value in update_data.items():
        setattr(site_visit, key, value)

    await db.commit()
    await db.refresh(site_visit)

    return site_visit


@router.patch(
    "/{site_visit_id}/status",
    response_model=SiteVisitResponse,
)
async def update_site_visit_status(
    site_visit_id: int,
    payload: SiteVisitStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    site_visit = await get_site_visit_or_404(
        site_visit_id,
        db,
    )

    site_visit.status = payload.status
    site_visit.admin_note = payload.admin_note

    await db.commit()
    await db.refresh(site_visit)

    return site_visit


@router.delete("/{site_visit_id}")
async def delete_site_visit(
    site_visit_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    site_visit = await get_site_visit_or_404(
        site_visit_id,
        db,
    )

    await db.delete(site_visit)
    await db.commit()

    return {
        "message": "Site visit deleted successfully"
    }