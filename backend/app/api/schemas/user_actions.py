from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.db.enums import CurrencyCode, DealType, NotificationType, PropertyType


class SavedSearchCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    deal_type: DealType | None = None
    property_type: PropertyType | None = None
    location_id: int | None = None
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)
    currency: CurrencyCode = CurrencyCode.EUR
    min_area: Decimal | None = Field(default=None, ge=0)
    max_area: Decimal | None = Field(default=None, ge=0)
    rooms: Decimal | None = Field(default=None, ge=0)
    source_ids: list[int] | None = None
    notify_enabled: bool = True


class SavedSearchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    deal_type: DealType | None = None
    property_type: PropertyType | None = None
    location_id: int | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    currency: CurrencyCode
    min_area: Decimal | None = None
    max_area: Decimal | None = None
    rooms: Decimal | None = None
    source_ids: list[int] | None = None
    notify_enabled: bool
    created_at: datetime


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    property_id: int | None = None
    notification_type: NotificationType
    title_sr: str
    title_ru: str
    message_sr: str
    message_ru: str
    is_sent: bool
    sent_at: datetime | None = None
    created_at: datetime
