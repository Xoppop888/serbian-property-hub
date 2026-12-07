import hashlib
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.enums import CurrencyCode, ListingStatus, ParserJobStatus
from app.db.models.locations import Location
from app.db.models.parsers import ParserJob, ParserLog
from app.db.models.properties import (
    Listing,
    PriceHistory,
    Property,
    PropertyFeature,
    PropertyMedia,
)
from app.db.models.sources import Source
from app.parsers.base import BaseParser
from app.parsers.schemas import NormalizedListing

EUR_TO_RSD_RATE = Decimal("117.0")


def _compute_canonical_hash(item: NormalizedListing) -> str:
    raw = f"{item.source_code}:{item.external_id}:{item.external_url}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def ingest_source_listings(
    session: Session, parser: BaseParser, items: list[NormalizedListing]
) -> ParserJob:
    source = session.execute(select(Source).where(Source.code == parser.source_code)).scalar_one()

    job = ParserJob(
        source_id=source.id,
        status=ParserJobStatus.RUNNING,
        started_at=datetime.now(UTC),
        items_found=len(items),
    )
    session.add(job)
    session.flush()

    seen_external_ids: set[str] = set()
    created_count = 0
    updated_count = 0

    for item in items:
        seen_external_ids.add(item.external_id)
        existing = session.execute(
            select(Listing).where(
                Listing.source_id == source.id,
                Listing.external_id == item.external_id,
            )
        ).scalar_one_or_none()

        location_id = None
        if item.city_slug:
            loc = session.execute(
                select(Location).where(
                    Location.city_slug == item.city_slug,
                    Location.district_slug.is_(None),
                )
            ).scalar_one_or_none()
            if loc:
                location_id = loc.id

        price_eur = (
            item.price
            if item.currency == CurrencyCode.EUR
            else (item.price / EUR_TO_RSD_RATE if item.price else None)
        )
        price_rsd = (
            item.price
            if item.currency == CurrencyCode.RSD
            else (item.price * EUR_TO_RSD_RATE if item.price else None)
        )

        if not existing:
            prop = Property(
                canonical_hash=_compute_canonical_hash(item),
                deal_type=item.deal_type,
                property_type=item.property_type,
                location_id=location_id,
                address=item.address,
                latitude=item.latitude,
                longitude=item.longitude,
                price_eur=price_eur,
                price_rsd=price_rsd,
                currency=item.currency,
                area_sqm=item.area_sqm,
                rooms=item.rooms,
                floor=item.floor,
                total_floors=item.total_floors,
                year_built=item.year_built,
                status=ListingStatus.ACTIVE,
                first_seen_at=datetime.now(UTC),
                last_seen_at=datetime.now(UTC),
            )
            session.add(prop)
            session.flush()

            session.add(
                PropertyFeature(
                    property_id=prop.id,
                    condition=item.condition,
                    furnished=item.furnished,
                    heating=item.heating,
                    parking=item.parking,
                    terrace_balcony=item.terrace_balcony,
                    elevator=item.elevator,
                    air_conditioning=item.air_conditioning,
                )
            )

            listing = Listing(
                property_id=prop.id,
                source_id=source.id,
                external_id=item.external_id,
                external_url=item.external_url,
                title_sr=item.title_sr,
                description_sr=item.description_sr,
                price=item.price,
                currency=item.currency,
                status=ListingStatus.ACTIVE,
                raw_payload=item.raw_payload,
                contact_info=item.contact_info,
                published_at=item.published_at,
                source_updated_at=item.source_updated_at,
                last_scraped_at=datetime.now(UTC),
            )
            session.add(listing)
            session.flush()

            for idx, url in enumerate(item.media_urls):
                session.add(
                    PropertyMedia(
                        property_id=prop.id,
                        listing_id=listing.id,
                        url=url,
                        sort_order=idx,
                        is_primary=(idx == 0),
                        storage_allowed=item.storage_allowed,
                    )
                )

            if item.price is not None:
                session.add(
                    PriceHistory(
                        listing_id=listing.id,
                        property_id=prop.id,
                        price=item.price,
                        currency=item.currency,
                        recorded_at=datetime.now(UTC),
                    )
                )
            created_count += 1
        else:
            if item.price is not None and existing.price != item.price:
                session.add(
                    PriceHistory(
                        listing_id=existing.id,
                        property_id=existing.property_id,
                        price=item.price,
                        currency=item.currency,
                        recorded_at=datetime.now(UTC),
                    )
                )
            existing.title_sr = item.title_sr
            existing.description_sr = item.description_sr
            existing.price = item.price
            existing.currency = item.currency
            existing.status = ListingStatus.ACTIVE
            existing.last_scraped_at = datetime.now(UTC)
            if existing.property:
                existing.property.price_eur = price_eur
                existing.property.price_rsd = price_rsd
                existing.property.last_seen_at = datetime.now(UTC)
            updated_count += 1

    # An empty feed can mean a publisher-side outage or malformed export. Never
    # interpret it as proof that every active listing disappeared.
    archived_count = 0
    if items:
        active_listings = (
            session.execute(
                select(Listing).where(
                    Listing.source_id == source.id,
                    Listing.status == ListingStatus.ACTIVE,
                )
            )
            .scalars()
            .all()
        )
        for lst in active_listings:
            if lst.external_id not in seen_external_ids:
                lst.status = ListingStatus.ARCHIVED
                archived_count += 1

    job.items_created = created_count
    job.items_updated = updated_count
    job.items_archived = archived_count
    job.status = ParserJobStatus.COMPLETED
    job.finished_at = datetime.now(UTC)

    session.add(
        ParserLog(
            job_id=job.id,
            source_id=source.id,
            level="INFO",
            message=(
                f"Completed: {created_count} created, {updated_count} updated, "
                f"{archived_count} archived."
            ),
        )
    )
    session.commit()
    return job
