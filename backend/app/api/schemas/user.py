from pydantic import BaseModel, ConfigDict

from app.db.enums import CurrencyCode, LanguageCode, UserRole


class UserPreferenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    language: LanguageCode
    preferred_currency: CurrencyCode
    notifications_enabled: bool
    price_drop_alerts: bool
    new_listing_alerts: bool
    city_alerts: bool


class UserPreferenceUpdate(BaseModel):
    language: LanguageCode | None = None
    preferred_currency: CurrencyCode | None = None
    notifications_enabled: bool | None = None
    price_drop_alerts: bool | None = None
    new_listing_alerts: bool | None = None
    city_alerts: bool | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    role: UserRole
    subscription_tier: str
    preferences: UserPreferenceOut | None = None


class TelegramAuthIn(BaseModel):
    init_data: str


class TelegramAuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
