from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
import hashlib
import json

from redis.asyncio import Redis
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.enums import CurrencyCode, DealType, ListingStatus, PropertyType
from app.db.models.locations import Location
from app.db.models.properties import Listing, Property, Translation
from app.db.models.sources import Source


@dataclass
class PropertySearchParams:
    q: str | None = None
    deal_type: DealType | None = None
    property_type: PropertyType | None = None
    city_slug: str | None = None
    district_slug: str | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    currency: CurrencyCode = CurrencyCode.EUR
    min_area: Decimal | None = None
    max_area: Decimal | None = None
    rooms: Decimal | None = None
    source_codes: list[str] | None = None
    new_only: bool = False
    sort_by: str = "newest"
    page: int = 1
    page_size: int = 20


def build_property_filters(params: PropertySearchParams) -> list:
    filters = [Property.status == ListingStatus.ACTIVE]

    if params.deal_type:
        filters.append(Property.deal_type == params.deal_type)
    if params.property_type:
        filters.append(Property.property_type == params.property_type)

    price_col = Property.price_eur if params.currency == CurrencyCode.EUR else Property.price_rsd
    if params.min_price is not None:
        filters.append(price_col >= params.min_price)
    if params.max_price is not None:
        filters.append(price_col <= params.max_price)
    if params.min_area is not None:
        filters.append(Property.area_sqm >= params.min_area)
    if params.max_area is not None:
        filters.append(Property.area_sqm <= params.max_area)
    if params.rooms is not None:
        filters.append(Property.rooms == params.rooms)
    if params.new_only:
        filters.append(Property.first_seen_at >= datetime.now(UTC) - timedelta(hours=48))

    if params.city_slug or params.district_slug:
        loc_subq = select(Location.id)
        if params.city_slug:
            loc_subq = loc_subq.where(Location.city_slug == params.city_slug)
        if params.district_slug:
            loc_subq = loc_subq.where(Location.district_slug == params.district_slug)
        filters.append(Property.location_id.in_(loc_subq))

    if params.source_codes:
        listing_subq = (
            select(Listing.property_id)
            .join(Source, Listing.source_id == Source.id)
            .where(Source.code.in_(params.source_codes), Listing.property_id.is_not(None))
        )
        filters.append(Property.id.in_(listing_subq))

    if params.q and params.q.strip():
        pattern = f"%{params.q.strip()}%"
        sr_match = (
            select(Listing.property_id)
            .where(
                Listing.property_id.is_not(None),
                or_(
                    Listing.title_sr.ilike(pattern),
                    Listing.description_sr.ilike(pattern),
                ),
            )
        )
        ru_match = (
            select(Listing.property_id)
            .join(Translation, Translation.listing_id == Listing.id)
            .where(
                Listing.property_id.is_not(None),
                or_(
                    Translation.title.ilike(pattern),
                    Translation.description.ilike(pattern),
                ),
            )
        )
        filters.append(
            or_(
                Property.address.ilike(pattern),
                Property.id.in_(sr_match),
                Property.id.in_(ru_match),
            )
        )

    return filters


async def get_map_markers(
    db: AsyncSession,
    params: PropertySearchParams,
    north: float | None = None,
    south: float | None = None,
    east: float | None = None,
    west: float | None = None,
    limit: int = 200,
) -> list[Property]:
    filters = build_property_filters(params)
    filters.extend([Property.latitude.is_not(None), Property.longitude.is_not(None)])
    if None not in (north, south, east, west):
        filters.extend(
            [
                Property.latitude <= north,
                Property.latitude >= south,
                Property.longitude <= east,
                Property.longitude >= west,
            ]
        )
    stmt = select(Property).where(and_(*filters)).limit(limit)
    return list((await db.execute(stmt)).scalars().all())


def build_search_cache_key(params: PropertySearchParams) -> str:
    raw = json.dumps(params.__dict__, default=str, sort_keys=True)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]
    return f"sph:search:{digest}"


async def get_cached_search(cache_key: str) -> dict | None:
    try:
        client = Redis.from_url(get_settings().redis_url)
        raw = await client.get(cache_key)
        await client.aclose()
        return json.loads(raw) if raw else None
    except Exception:
        return None


async def set_cached_search(cache_key: str, payload: dict, ttl_seconds: int = 60) -> None:
    try:
        client = Redis.from_url(get_settings().redis_url)
        await client.setex(cache_key, ttl_seconds, json.dumps(payload, default=str))
        await client.aclose()
    except Exception:
        pass
