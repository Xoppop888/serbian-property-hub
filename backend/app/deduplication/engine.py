import math
import re
import statistics
from dataclasses import dataclass, field
from decimal import Decimal
from difflib import SequenceMatcher

SERBIAN_TRANSLIT = str.maketrans(
    {
        "č": "c",
        "ć": "c",
        "š": "s",
        "ž": "z",
        "đ": "dj",
        "Č": "c",
        "Ć": "c",
        "Š": "s",
        "Ž": "z",
        "Đ": "dj",
    }
)


def normalize_serbian_text(text: str | None) -> str:
    if not text:
        return ""
    lowered = text.translate(SERBIAN_TRANSLIT).lower()
    cleaned = re.sub(r"[^a-z0-9\s]", " ", lowered)
    return re.sub(r"\s+", " ", cleaned).strip()


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lam / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@dataclass
class PropertyCandidate:
    property_id: int | None
    deal_type: str
    property_type: str
    city_slug: str | None = None
    address: str | None = None
    area_sqm: Decimal | None = None
    rooms: Decimal | None = None
    price_eur: Decimal | None = None
    latitude: float | None = None
    longitude: float | None = None
    title_sr: str = ""
    description_sr: str | None = None
    photo_hashes: set[str] = field(default_factory=set)
    storage_allowed: bool = False


@dataclass
class DeduplicationDecision:
    action: str  # "merge" | "review" | "create_new"
    matched_property_id: int | None
    score: float
    matched_signals: list[str]


def score_candidate_pair(
    incoming: PropertyCandidate, existing: PropertyCandidate
) -> DeduplicationDecision:
    if incoming.deal_type != existing.deal_type or incoming.property_type != existing.property_type:
        return DeduplicationDecision("create_new", None, 0.0, [])

    if incoming.city_slug and existing.city_slug and incoming.city_slug != existing.city_slug:
        return DeduplicationDecision("create_new", None, 0.0, [])

    score = 0.0
    signals: list[str] = []

    # 1. Address similarity
    addr_a = normalize_serbian_text(incoming.address)
    addr_b = normalize_serbian_text(existing.address)
    if addr_a and addr_b:
        ratio = SequenceMatcher(None, addr_a, addr_b).ratio()
        if ratio >= 0.78:
            score += 0.25
            signals.append("address")

    # 2. Area within +-5%
    if incoming.area_sqm and existing.area_sqm and existing.area_sqm > 0:
        diff_ratio = abs(incoming.area_sqm - existing.area_sqm) / existing.area_sqm
        if diff_ratio <= Decimal("0.05"):
            score += 0.20
            signals.append("area")

    # 3. Rooms exact match
    if (
        incoming.rooms is not None
        and existing.rooms is not None
        and incoming.rooms == existing.rooms
    ):
        score += 0.15
        signals.append("rooms")

    # 4. Price within +-8%
    if incoming.price_eur and existing.price_eur and existing.price_eur > 0:
        price_diff = abs(incoming.price_eur - existing.price_eur) / existing.price_eur
        if price_diff <= Decimal("0.08"):
            score += 0.15
            signals.append("price")

    # 5. Geolocation within 100 meters
    if (
        incoming.latitude is not None
        and incoming.longitude is not None
        and existing.latitude is not None
        and existing.longitude is not None
    ):
        dist = haversine_meters(
            incoming.latitude,
            incoming.longitude,
            existing.latitude,
            existing.longitude,
        )
        if dist <= 100.0:
            score += 0.25
            signals.append("geo")

    # 6. Text similarity
    text_a = normalize_serbian_text(f"{incoming.title_sr} {incoming.description_sr or ''}")
    text_b = normalize_serbian_text(f"{existing.title_sr} {existing.description_sr or ''}")
    if text_a and text_b:
        text_ratio = SequenceMatcher(None, text_a[:300], text_b[:300]).ratio()
        if text_ratio >= 0.65:
            score += 0.15
            signals.append("text")

    # 7. Photo perceptual hashes (ONLY if storage_allowed on both)
    if (
        incoming.storage_allowed
        and existing.storage_allowed
        and incoming.photo_hashes
        and existing.photo_hashes
        and (incoming.photo_hashes & existing.photo_hashes)
    ):
        score += 0.25
        signals.append("photo_hash")

    score = round(min(score, 1.0), 3)

    # Hard rule: never merge on a single matching signal
    if len(signals) < 2:
        return DeduplicationDecision("create_new", None, score, signals)

    if len(signals) >= 3 and score >= 0.70:
        return DeduplicationDecision("merge", existing.property_id, score, signals)

    if score >= 0.45:
        return DeduplicationDecision("review", existing.property_id, score, signals)

    return DeduplicationDecision("create_new", None, score, signals)


def evaluate_deduplication(
    incoming: PropertyCandidate,
    existing_candidates: list[PropertyCandidate],
) -> DeduplicationDecision:
    best = DeduplicationDecision("create_new", None, 0.0, [])
    for candidate in existing_candidates:
        decision = score_candidate_pair(incoming, candidate)
        if decision.score > best.score:
            best = decision
    return best


def is_suspiciously_cheap(
    price_eur: Decimal | None,
    area_sqm: Decimal | None,
    peer_prices_per_sqm: list[Decimal],
    threshold_ratio: Decimal = Decimal("0.45"),
) -> bool:
    if not price_eur or not area_sqm or area_sqm <= 0 or len(peer_prices_per_sqm) < 5:
        return False
    price_per_sqm = price_eur / area_sqm
    median_price = Decimal(str(statistics.median(peer_prices_per_sqm)))
    if median_price <= 0:
        return False
    return price_per_sqm < (median_price * threshold_ratio)
