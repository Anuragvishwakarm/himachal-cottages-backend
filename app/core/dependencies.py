from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.admin import Admin


bearer_scheme = HTTPBearer(
    auto_error=False,
)


async def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db),
) -> Admin:
    """
    Read the Bearer token and return the authenticated admin.
    """

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    if credentials.scheme.lower() != "bearer":
        raise credentials_exception

    try:
        payload = decode_access_token(credentials.credentials)
        admin_id = int(payload["sub"])
    except (ValueError, TypeError, KeyError):
        raise credentials_exception

    result = await db.execute(
        select(Admin).where(Admin.id == admin_id)
    )

    admin = result.scalar_one_or_none()

    if not admin:
        raise credentials_exception

    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is inactive",
        )

    return admin


async def get_current_superadmin(
    current_admin: Admin = Depends(get_current_admin),
) -> Admin:
    """
    Allow access only to a superadmin.
    """

    if not current_admin.is_superadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Superadmin access required",
        )

    return current_admin