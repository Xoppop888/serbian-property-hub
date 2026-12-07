from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.location import LocationOut
from app.db.models.locations import Location
from app.db.session import get_db

router = APIRouter(prefix="/locations", tags=["locations"])


@router.get("", response_model=list[LocationOut])
async def list_locations(
    popular_only: bool = Query(default=False),
    include_districts: bool = Query(default=False),
    db: AsyncSession = Depends(get_db),
) -> list[LocationOut]:
    stmt = select(Location).where(Location.is_active.is_(True))
    if not include_districts:
        stmt = stmt.where(Location.district_slug.is_(None))
    if popular_only:
        stmt = stmt.where(Location.is_popular.is_(True))
    stmt = stmt.order_by(Location.is_popular.desc(), Location.city_name_sr.asc())

    result = await db.execute(stmt)
    return [LocationOut.model_validate(loc) for loc in result.scalars().all()]


@router.get("/{city_slug}/districts", response_model=list[LocationOut])
async def list_city_districts(
    city_slug: str,
    db: AsyncSession = Depends(get_db),
) -> list[LocationOut]:
    stmt = (
        select(Location)
        .where(
            Location.city_slug == city_slug,
            Location.district_slug.is_not(None),
            Location.is_active.is_(True),
        )
        .order_by(Location.district_name_sr.asc())
    )
    result = await db.execute(stmt)
    return [LocationOut.model_validate(loc) for loc in result.scalars().all()]
