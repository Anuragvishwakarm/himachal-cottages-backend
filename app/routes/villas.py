from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.admin import Admin
from app.schemas.villa import (
    VillaCreate,
    VillaResponse,
    VillaUpdate,
)
from app.services import villa_service


router = APIRouter()


# ============================================================
# Public endpoints
# ============================================================

@router.get(
    "/",
    response_model=list[VillaResponse],
)
async def list_villas(
    db: AsyncSession = Depends(get_db),
):
    """
    Public endpoint.

    Website visitors can see all villas without admin login.
    """

    return await villa_service.list_villas(db)


@router.get(
    "/{villa_id}",
    response_model=VillaResponse,
)
async def get_villa(
    villa_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Public endpoint.

    Website visitors can see a single villa.
    """

    return await villa_service.get_villa(
        db,
        villa_id,
    )


# ============================================================
# Admin protected endpoints
# ============================================================

@router.post(
    "/",
    response_model=VillaResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_villa(
    data: VillaCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Admin-only endpoint.

    A valid admin JWT token is required.
    """

    return await villa_service.create_villa(
        db,
        data,
    )


@router.put(
    "/{villa_id}",
    response_model=VillaResponse,
)
async def update_villa(
    villa_id: int,
    data: VillaUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Admin-only endpoint.

    A valid admin JWT token is required.
    """

    return await villa_service.update_villa(
        db,
        villa_id,
        data,
    )


@router.delete(
    "/{villa_id}",
    status_code=status.HTTP_200_OK,
)
async def delete_villa(
    villa_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin),
):
    """
    Admin-only endpoint.

    A valid admin JWT token is required.
    """

    return await villa_service.delete_villa(
        db,
        villa_id,
    )