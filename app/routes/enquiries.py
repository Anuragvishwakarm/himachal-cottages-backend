from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.enquiry import Enquiry
from app.models.villa import Villa
from app.schemas.enquiry import (
    EnquiryCreate,
    EnquiryResponse,
    EnquiryStatusUpdate,
    EnquiryUpdate,
)
from app.core.dependencies import get_current_admin
from app.models.admin import Admin

router = APIRouter()


@router.post("/", response_model=EnquiryResponse, status_code=status.HTTP_201_CREATED)
async def create_enquiry(
    payload: EnquiryCreate,
    db: AsyncSession = Depends(get_db),
):
    if payload.villa_id:
        result = await db.execute(
            select(Villa).where(Villa.id == payload.villa_id)
        )
        villa = result.scalar_one_or_none()

        if not villa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Villa not found",
            )

    enquiry = Enquiry(**payload.model_dump())

    db.add(enquiry)
    await db.commit()
    await db.refresh(enquiry)

    return enquiry


@router.get("/", response_model=list[EnquiryResponse])
async def list_enquiries(
    status_filter: str | None = Query(default=None),
    villa_id: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    query = select(Enquiry).order_by(Enquiry.id.desc())

    if status_filter:
        query = query.where(Enquiry.status == status_filter)

    if villa_id:
        query = query.where(Enquiry.villa_id == villa_id)

    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{enquiry_id}", response_model=EnquiryResponse)
async def get_enquiry(
    enquiry_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    result = await db.execute(
        select(Enquiry).where(Enquiry.id == enquiry_id)
    )
    enquiry = result.scalar_one_or_none()

    if not enquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enquiry not found",
        )

    return enquiry


@router.put("/{enquiry_id}", response_model=EnquiryResponse)
async def update_enquiry(
    enquiry_id: int,
    payload: EnquiryUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Enquiry).where(Enquiry.id == enquiry_id)
    )
    enquiry = result.scalar_one_or_none()

    if not enquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enquiry not found",
        )

    update_data = payload.model_dump(exclude_unset=True)

    if update_data.get("villa_id"):
        villa_result = await db.execute(
            select(Villa).where(Villa.id == update_data["villa_id"])
        )
        villa = villa_result.scalar_one_or_none()

        if not villa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Villa not found",
            )

    for key, value in update_data.items():
        setattr(enquiry, key, value)

    await db.commit()
    await db.refresh(enquiry)

    return enquiry


@router.patch("/{enquiry_id}/status", response_model=EnquiryResponse)
async def update_enquiry_status(
    enquiry_id: int,
    payload: EnquiryStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    result = await db.execute(
        select(Enquiry).where(Enquiry.id == enquiry_id)
    )
    enquiry = result.scalar_one_or_none()

    if not enquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enquiry not found",
        )

    enquiry.status = payload.status

    await db.commit()
    await db.refresh(enquiry)

    return enquiry


@router.delete("/{enquiry_id}")
async def delete_enquiry(
    enquiry_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    result = await db.execute(
        select(Enquiry).where(Enquiry.id == enquiry_id)
    )
    enquiry = result.scalar_one_or_none()

    if not enquiry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enquiry not found",
        )

    await db.delete(enquiry)
    await db.commit()

    return {
        "message": "Enquiry deleted successfully"
    }