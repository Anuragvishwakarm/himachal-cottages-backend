from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.admin import Admin
from app.schemas.admin import AdminResponse
from app.schemas.auth import (
    AdminLoginRequest,
    ChangePasswordRequest,
    MessageResponse,
    TokenResponse,
)


router = APIRouter()


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def admin_login(
    payload: AdminLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    normalized_email = payload.email.lower().strip()

    result = await db.execute(
        select(Admin).where(
            func.lower(Admin.email) == normalized_email
        )
    )

    admin = result.scalar_one_or_none()

    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(
        payload.password,
        admin.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is inactive",
        )

    access_token, expires_in = create_access_token(
        subject=admin.id,
        additional_claims={
            "role": admin.role,
            "is_superadmin": admin.is_superadmin,
        },
    )

    admin.last_login_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(admin)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=expires_in,
        admin=admin,
    )


@router.get(
    "/me",
    response_model=AdminResponse,
)
async def get_my_admin_profile(
    current_admin: Admin = Depends(get_current_admin),
):
    return current_admin


@router.patch(
    "/change-password",
    response_model=MessageResponse,
)
async def change_admin_password(
    payload: ChangePasswordRequest,
    current_admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    if not verify_password(
        payload.current_password,
        current_admin.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    if payload.current_password == payload.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "New password must be different "
                "from the current password"
            ),
        )

    current_admin.hashed_password = hash_password(
        payload.new_password
    )

    await db.commit()

    return {
        "message": "Password changed successfully"
    }