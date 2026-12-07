from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.api.schemas.location import LocationOut
from app.db.enums import CurrencyCode, DealType, LanguageCode, ListingStatus, PropertyType


class PropertyMediaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    sort_order: int
    is_primary: bool


class PropertyFeatureOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    condition: str | None = None
    furnished: bool | None = None
    heating: str | None = None
    parking: bool | None = None
    terrace_balcony: bool | None = None
    elevator: bool | None = None
    air_conditioning: bool | None = None
    extra_attributes: dict[str, Any] | None = None


class PriceHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    price: Decimal
    currency: CurrencyCode
    recorded_at: datetime


class TranslationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    language: LanguageCode
    title: str
    description: str | None = None
    features_summary: str | None = None
    is_verified: bool


class ListingSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_code: str
    source_name: str
    external_id: str
    external_url: str
    title_sr: str
    description_sr: str | None = None
    price: Decimal | None = None
    currency: CurrencyCode
    published_at: datetime | None = None
    translations: list[TranslationOut] = Field(default_factory=list)


class PropertyCardOut(BaseModel):
    id: int
    deal_type: DealType
    property_type: PropertyType
    title_sr: str
    title_ru: str | None = None
    description_short_sr: str | None = None
    description_short_ru: str | None = None
    price_eur: Decimal | None = None
    price_rsd: Decimal | None = None
    currency: CurrencyCode
    area_sqm: Decimal | None = None
    rooms: Decimal | None = None
    floor: int | None = None
    total_floors: int | None = None
    location: LocationOut | None = None
    primary_image_url: str | None = None
    source_name: str | None = None
    external_url: str | None = None
    published_at: datetime | None = None
    is_suspiciously_cheap: bool = False
    is_new: bool = False


class PropertyMapPinOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    latitude: float
    longitude: float
    price_eur: Decimal | None = None
    price_rsd: Decimal | None = None
    currency: CurrencyCode
    deal_type: DealType
    property_type: PropertyType


class PropertyDetailOut(BaseModel):
    id: int
    deal_type: DealType
    property_type: PropertyType
    status: ListingStatus
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    price_eur: Decimal | None = None
    price_rsd: Decimal | None = None
    currency: CurrencyCode
    area_sqm: Decimal | None = None
    rooms: Decimal | None = None
    floor: int | None = None
    total_floors: int | None = None
    year_built: int | None = None
    is_suspiciously_cheap: bool = False
    first_seen_at: datetime | None = None
    last_seen_at: datetime | None = None
    location: LocationOut | None = None
    features: PropertyFeatureOut | None = None
    media: list[PropertyMediaOut] = Field(default_factory=list)
    listings: list[ListingSummaryOut] = Field(default_factory=list)
    price_history: list[PriceHistoryOut] = Field(default_factory=list)
    similar_properties: list[PropertyCardOut] = Field(default_factory=list)


class PropertyCompareOut(BaseModel):
    items: list[PropertyDetailOut]


class PropertyReportIn(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)
    listing_id: int | None = None
    reporter_telegram_id: int | None = None


class PropertyReportOut(BaseModel):
    status: str
    property_id: int
    message: str
