import re

from fastapi import (
    HTTPException,
    status,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)
from sqlalchemy.orm import selectinload

from app.models.floor_plan import (
    FloorPlan,
)
from app.models.villa import Villa
from app.repositories.floor_plan_repository import (
    FloorPlanRepository,
)
from app.schemas.floor_plan import (
    FloorPlanCreate,
    FloorPlanUpdate,
)


def generate_slug(
    value: str,
) -> str:
    value = value.strip().lower()

    value = re.sub(
        r"[^a-z0-9]+",
        "-",
        value,
    )

    return value.strip("-")


async def validate_villa(
    db: AsyncSession,
    villa_id: int,
) -> Villa:
    result = await db.execute(
        select(Villa)
        .options(
            selectinload(
                Villa.location
            )
        )
        .where(
            Villa.id == villa_id
        )
    )

    villa = (
        result.scalar_one_or_none()
    )

    if not villa:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail="Property not found",
        )

    return villa


async def get_floor_plan_or_404(
    db: AsyncSession,
    floor_plan_id: int,
) -> FloorPlan:
    floor_plan = await (
        FloorPlanRepository.get_by_id(
            db,
            floor_plan_id,
        )
    )

    if not floor_plan:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail="Floor plan not found",
        )

    return floor_plan


async def create_floor_plan(
    db: AsyncSession,
    data: FloorPlanCreate,
) -> FloorPlan:
    await validate_villa(
        db,
        data.villa_id,
    )

    normalized_title = (
        data.title.strip()
    )

    if not normalized_title:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=(
                "Floor plan title is required"
            ),
        )

    generated_slug = generate_slug(
        normalized_title
    )

    if not generated_slug:
        raise HTTPException(
            status_code=(
                status.HTTP_400_BAD_REQUEST
            ),
            detail=(
                "Floor plan title must contain "
                "letters or numbers"
            ),
        )

    existing = await (
        FloorPlanRepository
        .get_by_villa_and_slug(
            db,
            data.villa_id,
            generated_slug,
        )
    )

    if existing:
        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=(
                "A floor plan with this title "
                "already exists for this property"
            ),
        )

    floor_plan = FloorPlan(
        **data.model_dump(
            exclude={"title"}
        ),
        title=normalized_title,
        slug=generated_slug,
    )

    created = await (
        FloorPlanRepository.create(
            db,
            floor_plan,
        )
    )

    if not created:
        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail=(
                "Floor plan could not be created"
            ),
        )

    return created


async def list_floor_plans(
    db: AsyncSession,
    villa_id: int | None = None,
    active_only: bool = False,
) -> list[FloorPlan]:
    if villa_id is not None:
        await validate_villa(
            db,
            villa_id,
        )

    return await (
        FloorPlanRepository.list_all(
            db,
            villa_id=villa_id,
            active_only=active_only,
        )
    )


async def get_floor_plan(
    db: AsyncSession,
    floor_plan_id: int,
) -> FloorPlan:
    return await get_floor_plan_or_404(
        db,
        floor_plan_id,
    )


async def update_floor_plan(
    db: AsyncSession,
    floor_plan_id: int,
    data: FloorPlanUpdate,
) -> FloorPlan:
    floor_plan = (
        await get_floor_plan_or_404(
            db,
            floor_plan_id,
        )
    )

    update_data = data.model_dump(
        exclude_unset=True
    )

    # Slug frontend se manually
    # update nahi hoga.
    update_data.pop(
        "slug",
        None,
    )

    target_villa_id = (
        update_data.get(
            "villa_id",
            floor_plan.villa_id,
        )
    )

    if "villa_id" in update_data:
        await validate_villa(
            db,
            target_villa_id,
        )

    if "title" in update_data:
        raw_title = (
            update_data["title"]
        )

        if raw_title is None:
            raise HTTPException(
                status_code=(
                    status.HTTP_400_BAD_REQUEST
                ),
                detail=(
                    "Floor plan title "
                    "cannot be null"
                ),
            )

        target_title = (
            raw_title.strip()
        )

        if not target_title:
            raise HTTPException(
                status_code=(
                    status.HTTP_400_BAD_REQUEST
                ),
                detail=(
                    "Floor plan title is required"
                ),
            )
    else:
        target_title = (
            floor_plan.title
        )

    target_slug = generate_slug(
        target_title
    )

    duplicate = await (
        FloorPlanRepository
        .get_by_villa_and_slug(
            db,
            target_villa_id,
            target_slug,
            exclude_id=floor_plan.id,
        )
    )

    if duplicate:
        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=(
                "A floor plan with this title "
                "already exists for this property"
            ),
        )

    if "title" in update_data:
        update_data["title"] = (
            target_title
        )

        update_data["slug"] = (
            target_slug
        )

    for key, value in (
        update_data.items()
    ):
        setattr(
            floor_plan,
            key,
            value,
        )

    saved = await (
        FloorPlanRepository.save(
            db,
            floor_plan,
        )
    )

    if not saved:
        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail=(
                "Floor plan could not be updated"
            ),
        )

    return saved


async def delete_floor_plan(
    db: AsyncSession,
    floor_plan_id: int,
) -> dict[str, str]:
    floor_plan = (
        await get_floor_plan_or_404(
            db,
            floor_plan_id,
        )
    )

    await FloorPlanRepository.delete(
        db,
        floor_plan,
    )

    return {
        "message": (
            "Floor plan deleted successfully"
        )
    }