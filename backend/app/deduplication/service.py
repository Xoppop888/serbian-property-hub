from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.enums import DuplicateReviewStatus, ListingStatus
from app.db.models.properties import Listing, Property
from app.deduplication.engine import (
    DeduplicationDecision,
    PropertyCandidate,
    evaluate_deduplication,
    is_suspiciously_cheap,
)


def run_property_dedup_check(
    session: Session, listing: Listing, prop: Property
) -> DeduplicationDecision:
    stmt = (
        select(Property)
        .where(
            Property.id != prop.id,
            Property.status == ListingStatus.ACTIVE,
            Property.deal_type == prop.deal_type,
            Property.property_type == prop.property_type,
            Property.location_id == prop.location_id,
        )
        .options(selectinload(Property.listings), selectinload(Property.location))
        .limit(100)
    )
    peers = session.execute(stmt).scalars().unique().all()

    incoming = PropertyCandidate(
        property_id=prop.id,
        deal_type=prop.deal_type.value,
        property_type=prop.property_type.value,
        city_slug=prop.location.city_slug if prop.location else None,
        address=prop.address,
        area_sqm=prop.area_sqm,
        rooms=prop.rooms,
        price_eur=prop.price_eur,
        latitude=prop.latitude,
        longitude=prop.longitude,
        title_sr=listing.title_sr,
        description_sr=listing.description_sr,
    )

    existing_candidates: list[PropertyCandidate] = []
    peer_sqm_prices: list[Decimal] = []
    for peer in peers:
        if peer.price_eur and peer.area_sqm and peer.area_sqm > 0:
            peer_sqm_prices.append(peer.price_eur / peer.area_sqm)
        peer_listing = peer.listings[0] if peer.listings else None
        existing_candidates.append(
            PropertyCandidate(
                property_id=peer.id,
                deal_type=peer.deal_type.value,
                property_type=peer.property_type.value,
                city_slug=peer.location.city_slug if peer.location else None,
                address=peer.address,
                area_sqm=peer.area_sqm,
                rooms=peer.rooms,
                price_eur=peer.price_eur,
                latitude=peer.latitude,
                longitude=peer.longitude,
                title_sr=peer_listing.title_sr if peer_listing else "",
                description_sr=peer_listing.description_sr if peer_listing else None,
            )
        )

    decision = evaluate_deduplication(incoming, existing_candidates)
    if decision.action == "merge" and decision.matched_property_id:
        listing.property_id = decision.matched_property_id
        listing.duplicate_review_status = DuplicateReviewStatus.CONFIRMED
        prop.status = ListingStatus.ARCHIVED
    elif decision.action == "review" and decision.matched_property_id:
        listing.suspected_property_id = decision.matched_property_id
        listing.duplicate_review_status = DuplicateReviewStatus.SUSPECTED

    prop.is_suspiciously_cheap = is_suspiciously_cheap(
        prop.price_eur,
        prop.area_sqm,
        peer_sqm_prices,
    )
    session.commit()
    return decision
