from enum import Enum


class UserRole(str, Enum):
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"


class LanguageCode(str, Enum):
    SR = "sr"
    RU = "ru"


class DealType(str, Enum):
    SALE = "sale"
    RENT = "rent"


class PropertyType(str, Enum):
    APARTMENT = "apartment"
    HOUSE = "house"
    LAND = "land"
    COMMERCIAL = "commercial"


class CurrencyCode(str, Enum):
    EUR = "EUR"
    RSD = "RSD"


class ListingStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    PENDING_REVIEW = "pending_review"
    REJECTED = "rejected"


class DuplicateReviewStatus(str, Enum):
    NONE = "none"
    SUSPECTED = "suspected"
    CONFIRMED = "confirmed"
    DISTINCT = "distinct"


class IntegrationMode(str, Enum):
    OFFICIAL_API = "official_api"
    PARTNER_FEED = "partner_feed"
    AUTHORIZED_SCRAPE = "authorized_scrape"
    MANUAL_IMPORT = "manual_import"
    DISABLED = "disabled"


class ParserJobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class NotificationType(str, Enum):
    NEW_LISTING = "new_listing"
    PRICE_DROP = "price_drop"
    CITY_ALERT = "city_alert"
    SYSTEM = "system"
