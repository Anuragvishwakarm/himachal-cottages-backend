from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.settings_repository import (
    SettingsRepository,
)
from app.schemas.settings import SettingsUpdate


async def get_settings(
    db: AsyncSession,
):
    settings = await SettingsRepository.get(db)

    if settings is None:
        settings = await SettingsRepository.create_default(
            db
        )

    return settings


async def update_settings(
    db: AsyncSession,
    data: SettingsUpdate,
):
    settings = await get_settings(db)

    update_data = data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(
            settings,
            key,
            value,
        )

    return await SettingsRepository.save(
        db,
        settings,
    )