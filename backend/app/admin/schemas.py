from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.db.enums import DuplicateReviewStatus, IntegrationMode, ParserJobStatus, UserRole


class CityStatOut(BaseModel):
    city_slug: str
    city_name_sr: str
    city_name_ru: str
    property_count: int
    avg_price_eur: Decimal | None = None


class AdminStatsOut(BaseModel):
    total_properties: int
    active_properties: int
    total_listings: int
    total_users: int
    pending_duplicates: int
    recent_errors: int
    city_stats: list[CityStatOut]


class AdminSourceUpdate(BaseModel):
    is_enabled: bool | None = None
    integration_mode: IntegrationMode | None = None
    rate_limit_rpm: int | None = None


class AdminParserJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_id: int
    status: ParserJobStatus
    items_found: int
    items_created: int
    items_updated: int
    items_archived: int
    error_count: int
    started_at: datetime | None = None
    finished_at: datetime | None = None


class AdminLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_id: int
    level: str
    message: str
    external_url: str | None = None
    created_at: datetime


class DuplicateCandidateOut(BaseModel):
    listing_id: int
    title_sr: str
    external_url: str
    property_id: int | None
    suspected_property_id: int | None
    duplicate_review_status: DuplicateReviewStatus


class DuplicateResolveIn(BaseModel):
    action: str  # "confirm" | "distinct"


class AdminTranslationUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    is_verified: bool | None = None


class AdminUserRoleUpdate(BaseModel):
    role: UserRole
