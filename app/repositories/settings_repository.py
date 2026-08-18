from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.settings import Settings


class SettingsRepository:
    @staticmethod
    async def get(
        db: AsyncSession,
    ) -> Settings | None:
        result = await db.execute(
            select(Settings)
            .order_by(Settings.id.asc())
            .limit(1)
        )

        return result.scalar_one_or_none()


    @staticmethod
    async def create_default(
        db: AsyncSession,
    ) -> Settings:
        settings = Settings(
            website_name="Himachal Cottages",
            tagline="Premium Mountain Living",
            hero_title="Luxury Living in the Himalayas",
            hero_subtitle=(
                "Discover premium cottages and villas "
                "across Himachal Pradesh."
            ),
            enquiry_button_text="Send Enquiry",
            booking_button_text="Book Site Visit",
            is_active=True,
        )

        db.add(settings)
        await db.commit()
        await db.refresh(settings)

        return settings


    @staticmethod
    async def save(
        db: AsyncSession,
        settings: Settings,
    ) -> Settings:
        await db.commit()
        await db.refresh(settings)

        return settings