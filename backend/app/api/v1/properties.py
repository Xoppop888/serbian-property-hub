import math
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.sql.elements import ColumnElement

from app.api.schemas.common import PaginatedResponse
from app.api.schemas.location import LocationOut
from app.api.schemas.property import (
    ListingSummaryOut,
    PriceHistoryOut,
    PropertyCardOut,
    PropertyCompareOut,
    PropertyDetailOut,
    PropertyFeatureOut,
    PropertyMapPinOut,
    PropertyMediaOut,
    PropertyReportIn,
    PropertyReportOut,
    TranslationOut,
)
from app.db.enums import CurrencyCode, DealType, LanguageCode, ListingStatus, PropertyType
from app.db.models.parsers import ParserLog
from app.db.models.properties import Listing, Property
from app.db.session import get_db
from app.search.service import (
    PropertySearchParams,
    build_property_filters,
    build_search_cache_key,
    get_cached_search,
    get_map_markers,
    set_cached_search,
)

router = APIRouter(prefix="/properties", tags=["properties"])


def _build_property_card(prop: Property) -> PropertyCardOut:
    now = datetime.now(UTC)
    primary_listing = prop.listings[0] if prop.listings else None
    ru_translation = None
    if primary_listing:
        for tr in primary_listing.translations:
            if tr.language == LanguageCode.RU:
                ru_translation = tr
                break

    primary_media = next((m for m in prop.media if m.is_primary), None)
    if not primary_media and prop.media:
        primary_media = prop.media[0]

    title_sr = (
        primary_listing.title_sr if primary_listing else f"{prop.property_type.value.title()}"
    )
    desc_sr = (
        (primary_listing.description_sr[:160] + "...")
        if primary_listing
        and primary_listing.description_sr
        and len(primary_listing.description_sr) > 160
        else (primary_listing.description_sr if primary_listing else None)
    )
    desc_ru = (
        (ru_translation.description[:160] + "...")
        if ru_translation and ru_translation.description and len(ru_translation.description) > 160
        else (ru_translation.description if ru_translation else None)
    )

    is_new = False
    if prop.first_seen_at:
        first_seen = (
            prop.first_seen_at
            if prop.first_seen_at.tzinfo is not None
            else prop.first_seen_at.replace(tzinfo=UTC)
        )
        is_new = (now - first_seen) <= timedelta(hours=48)

    return PropertyCardOut(
        id=prop.id,
        deal_type=prop.deal_type,
        property_type=prop.property_type,
        title_sr=title_sr,
        title_ru=ru_translation.title if ru_translation else None,
        description_short_sr=desc_sr,
        description_short_ru=desc_ru,
        price_eur=prop.price_eur,
        price_rsd=prop.price_rsd,
        currency=prop.currency,
        area_sqm=prop.area_sqm,
        rooms=prop.rooms,
        floor=prop.floor,
        total_floors=prop.total_floors,
        location=LocationOut.model_validate(prop.location) if prop.location else None,
        primary_image_url=primary_media.url if primary_media else None,
        source_name=primary_listing.source.name
        if primary_listing and primary_listing.source
        else None,
        external_url=primary_listing.external_url if primary_listing else None,
        published_at=primary_listing.published_at if primary_listing else prop.first_seen_at,
        is_suspiciously_cheap=prop.is_suspiciously_cheap,
        is_new=is_new,
    )


def _build_property_detail(prop: Property, similar: list[Property]) -> PropertyDetailOut:
    listings_out = [
        ListingSummaryOut(
            id=lst.id,
            source_code=lst.source.code if lst.source else "unknown",
            source_name=lst.source.name if lst.source else "Unknown",
            external_id=lst.external_id,
            external_url=lst.external_url,
            title_sr=lst.title_sr,
            description_sr=lst.description_sr,
            price=lst.price,
            currency=lst.currency,
            published_at=lst.published_at,
            translations=[TranslationOut.model_validate(t) for t in lst.translations],
        )
        for lst in prop.listings
    ]
    return PropertyDetailOut(
        id=prop.id,
        deal_type=prop.deal_type,
        property_type=prop.property_type,
        status=prop.status,
        address=prop.address,
        latitude=prop.latitude,
        longitude=prop.longitude,
        price_eur=prop.price_eur,
        price_rsd=prop.price_rsd,
        currency=prop.currency,
        area_sqm=prop.area_sqm,
        rooms=prop.rooms,
        floor=prop.floor,
        total_floors=prop.total_floors,
        year_built=prop.year_built,
        is_suspiciously_cheap=prop.is_suspiciously_cheap,
        first_seen_at=prop.first_seen_at,
        last_seen_at=prop.last_seen_at,
        location=LocationOut.model_validate(prop.location) if prop.location else None,
        features=PropertyFeatureOut.model_validate(prop.features) if prop.features else None,
        media=[
            PropertyMediaOut.model_validate(m)
            for m in sorted(prop.media, key=lambda x: x.sort_order)
        ],
        listings=listings_out,
        price_history=[
            PriceHistoryOut.model_validate(ph)
            for ph in sorted(prop.price_history, key=lambda x: x.recorded_at)
        ],
        similar_properties=[_build_property_card(s) for s in similar],
    )


@router.get("", response_model=PaginatedResponse[PropertyCardOut])
async def list_properties(
    q: str | None = Query(default=None, max_length=120),
    deal_type: DealType | None = None,
    property_type: PropertyType | None = None,
    city_slug: str | None = None,
    district_slug: str | None = None,
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    currency: CurrencyCode = CurrencyCode.EUR,
    min_area: Decimal | None = Query(default=None, ge=0),
    max_area: Decimal | None = Query(default=None, ge=0),
    rooms: Decimal | None = Query(default=None, ge=0),
    source_codes: str | None = Query(default=None, description="Comma-separated source codes"),
    new_only: bool = False,
    sort_by: str = Query(default="newest", pattern="^(newest|price_asc|price_desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[PropertyCardOut]:
    codes = [c.strip() for c in source_codes.split(",") if c.strip()] if source_codes else None
    params = PropertySearchParams(
        q=q,
        deal_type=deal_type,
        property_type=property_type,
        city_slug=city_slug,
        district_slug=district_slug,
        min_price=min_price,
        max_price=max_price,
        currency=currency,
        min_area=min_area,
        max_area=max_area,
        rooms=rooms,
        source_codes=codes,
        new_only=new_only,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )
    cache_key = build_search_cache_key(params)
    cached = await get_cached_search(cache_key)
    if cached:
        return PaginatedResponse[PropertyCardOut].model_validate(cached)

    filters = build_property_filters(params)
    where_clause = and_(*filters)
    total = (await db.execute(select(func.count(Property.id)).where(where_clause))).scalar_one()

    price_col = Property.price_eur if currency == CurrencyCode.EUR else Property.price_rsd
    order_clause: ColumnElement[Any] = desc(Property.first_seen_at)
    if sort_by == "price_asc":
        order_clause = price_col.asc().nulls_last()
    elif sort_by == "price_desc":
        order_clause = price_col.desc().nulls_last()

    stmt = (
        select(Property)
        .where(where_clause)
        .options(
            selectinload(Property.location),
            selectinload(Property.media),
            selectinload(Property.listings).selectinload(Listing.source),
            selectinload(Property.listings).selectinload(Listing.translations),
        )
        .order_by(order_clause, desc(Property.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = (await db.execute(stmt)).scalars().unique().all()

    total_pages = max(1, math.ceil(total / page_size)) if total else 1
    response = PaginatedResponse[PropertyCardOut](
        items=[_build_property_card(prop) for prop in rows],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
    await set_cached_search(cache_key, response.model_dump(mode="json"))
    return response


@router.get("/map", response_model=list[PropertyMapPinOut])
async def list_property_map_pins(
    deal_type: DealType | None = None,
    property_type: PropertyType | None = None,
    city_slug: str | None = None,
    north: float | None = None,
    south: float | None = None,
    east: float | None = None,
    west: float | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[PropertyMapPinOut]:
    params = PropertySearchParams(
        deal_type=deal_type,
        property_type=property_type,
        city_slug=city_slug,
    )
    props = await get_map_markers(db, params, north=north, south=south, east=east, west=west)
    return [PropertyMapPinOut.model_validate(p) for p in props]


@router.get("/compare", response_model=PropertyCompareOut)
async def compare_properties(
    ids: str = Query(..., description="Comma-separated property IDs (max 5)"),
    db: AsyncSession = Depends(get_db),
) -> PropertyCompareOut:
    try:
        id_list = [int(x.strip()) for x in ids.split(",") if x.strip()]
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Property IDs must be integers.",
        ) from exc

    if not id_list or len(id_list) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide between 1 and 5 property IDs.",
        )

    stmt = (
        select(Property)
        .where(Property.id.in_(id_list))
        .options(
            selectinload(Property.location),
            selectinload(Property.features),
            selectinload(Property.media),
            selectinload(Property.price_history),
            selectinload(Property.listings).selectinload(Listing.source),
            selectinload(Property.listings).selectinload(Listing.translations),
        )
    )
    props = (await db.execute(stmt)).scalars().unique().all()
    return PropertyCompareOut(items=[_build_property_detail(p, []) for p in props])


@router.get("/{property_id}", response_model=PropertyDetailOut)
async def get_property_detail(
    property_id: int,
    db: AsyncSession = Depends(get_db),
) -> PropertyDetailOut:
    stmt = (
        select(Property)
        .where(Property.id == property_id)
        .options(
            selectinload(Property.location),
            selectinload(Property.features),
            selectinload(Property.media),
            selectinload(Property.price_history),
            selectinload(Property.listings).selectinload(Listing.source),
            selectinload(Property.listings).selectinload(Listing.translations),
        )
    )
    prop = (await db.execute(stmt)).scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

    similar_stmt = (
        select(Property)
        .where(
            Property.id != prop.id,
            Property.status == ListingStatus.ACTIVE,
            Property.deal_type == prop.deal_type,
            Property.property_type == prop.property_type,
            Property.location_id == prop.location_id,
        )
        .options(
            selectinload(Property.location),
            selectinload(Property.media),
            selectinload(Property.listings).selectinload(Listing.source),
            selectinload(Property.listings).selectinload(Listing.translations),
        )
        .order_by(desc(Property.first_seen_at))
        .limit(4)
    )
    similar = list((await db.execute(similar_stmt)).scalars().unique().all())
    return _build_property_detail(prop, similar)


@router.post(
    "/{property_id}/report", response_model=PropertyReportOut, status_code=status.HTTP_201_CREATED
)
async def report_property(
    property_id: int,
    payload: PropertyReportIn,
    db: AsyncSession = Depends(get_db),
) -> PropertyReportOut:
    prop = (
        await db.execute(
            select(Property)
            .where(Property.id == property_id)
            .options(selectinload(Property.listings))
        )
    ).scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")

    source_id = prop.listings[0].source_id if prop.listings else None
    if source_id is not None:
        log = ParserLog(
            job_id=None,
            source_id=source_id,
            level="WARNING",
            message=f"User report for property #{property_id}: {payload.reason}",
            external_url=prop.listings[0].external_url if prop.listings else None,
            details={
                "property_id": property_id,
                "listing_id": payload.listing_id,
                "reporter_telegram_id": payload.reporter_telegram_id,
                "reason": payload.reason,
            },
        )
        db.add(log)
        await db.commit()

    return PropertyReportOut(
        status="received",
        property_id=property_id,
        message="Report recorded for moderator review.",
    )
