from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.db.enums import CurrencyCode, DealType, PropertyType


@dataclass
class NormalizedListing:
    source_code: str
    external_id: str
    external_url: str
    title_sr: str
    deal_type: DealType
    property_type: PropertyType
    price: Decimal | None = None
    currency: CurrencyCode = CurrencyCode.EUR
    description_sr: str | None = None
    city_slug: str | None = None
    city_name_sr: str | None = None
    district_name_sr: str | None = None
    address: str | None = None
    area_sqm: Decimal | None = None
    rooms: Decimal | None = None
    floor: int | None = None
    total_floors: int | None = None
    year_built: int | None = None
    condition: str | None = None
    furnished: bool | None = None
    heating: str | None = None
    parking: bool | None = None
    terrace_balcony: bool | None = None
    elevator: bool | None = None
    air_conditioning: bool | None = None
    media_urls: list[str] = field(default_factory=list)
    storage_allowed: bool = False
    latitude: float | None = None
    longitude: float | None = None
    published_at: datetime | None = None
    source_updated_at: datetime | None = None
    contact_info: dict[str, Any] | None = None
    raw_payload: dict[str, Any] | None = None
