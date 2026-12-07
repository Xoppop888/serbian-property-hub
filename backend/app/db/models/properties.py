from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.db.enums import (
    CurrencyCode,
    DealType,
    DuplicateReviewStatus,
    LanguageCode,
    ListingStatus,
    PropertyType,
)

if TYPE_CHECKING:
    from .locations import Location
    from .sources import Source


class Property(Base, TimestampMixin):
    __tablename__ = "properties"
    __table_args__ = (
        Index("ix_properties_deal_type_prop_type", "deal_type", "property_type"),
        Index("ix_properties_location_status", "location_id", "status"),
        Index("ix_properties_price_eur", "price_eur"),
        Index("ix_properties_area_sqm", "area_sqm"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    canonical_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    deal_type: Mapped[DealType] = mapped_column(
        Enum(DealType, name="deal_type", native_enum=False),
        nullable=False,
    )
    property_type: Mapped[PropertyType] = mapped_column(
        Enum(PropertyType, name="property_type", native_enum=False),
        nullable=False,
    )
    location_id: Mapped[int | None] = mapped_column(
        ForeignKey("locations.id", ondelete="SET NULL"),
        nullable=True,
    )
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    price_eur: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    price_rsd: Mapped[Decimal | None] = mapped_column(Numeric(16, 2), nullable=True)
    currency: Mapped[CurrencyCode] = mapped_column(
        Enum(CurrencyCode, name="currency_code", native_enum=False),
        default=CurrencyCode.EUR,
        nullable=False,
    )
    area_sqm: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    rooms: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)
    floor: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_floors: Mapped[int | None] = mapped_column(Integer, nullable=True)
    year_built: Mapped[int | None] = mapped_column(Integer, nullable=True)

    status: Mapped[ListingStatus] = mapped_column(
        Enum(ListingStatus, name="listing_status", native_enum=False),
        default=ListingStatus.ACTIVE,
        nullable=False,
    )
    is_suspiciously_cheap: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_promoted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    first_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    location: Mapped["Location | None"] = relationship(back_populates="properties")
    listings: Mapped[list["Listing"]] = relationship(
        back_populates="property",
        foreign_keys="Listing.property_id",
    )
    features: Mapped["PropertyFeature | None"] = relationship(
        back_populates="property",
        uselist=False,
        cascade="all, delete-orphan",
    )
    media: Mapped[list["PropertyMedia"]] = relationship(
        back_populates="property",
        cascade="all, delete-orphan",
    )
    price_history: Mapped[list["PriceHistory"]] = relationship(
        back_populates="property",
        cascade="all, delete-orphan",
    )


class Listing(Base, TimestampMixin):
    __tablename__ = "listings"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_listings_source_external_id"),
        Index("ix_listings_status_published", "status", "published_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    property_id: Mapped[int | None] = mapped_column(
        ForeignKey("properties.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    suspected_property_id: Mapped[int | None] = mapped_column(
        ForeignKey("properties.id", ondelete="SET NULL"),
        nullable=True,
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"),
        nullable=False,
    )
    external_id: Mapped[str] = mapped_column(String(128), nullable=False)
    external_url: Mapped[str] = mapped_column(String(1024), unique=True, nullable=False)

    title_sr: Mapped[str] = mapped_column(String(500), nullable=False)
    description_sr: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    currency: Mapped[CurrencyCode] = mapped_column(
        Enum(CurrencyCode, name="currency_code", native_enum=False),
        default=CurrencyCode.EUR,
        nullable=False,
    )
    status: Mapped[ListingStatus] = mapped_column(
        Enum(ListingStatus, name="listing_status", native_enum=False),
        default=ListingStatus.ACTIVE,
        nullable=False,
    )
    duplicate_review_status: Mapped[DuplicateReviewStatus] = mapped_column(
        Enum(DuplicateReviewStatus, name="duplicate_review_status", native_enum=False),
        default=DuplicateReviewStatus.NONE,
        nullable=False,
    )
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    contact_info: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_scraped_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    source: Mapped["Source"] = relationship(back_populates="listings")
    property: Mapped["Property | None"] = relationship(
        back_populates="listings",
        foreign_keys=[property_id],
    )
    translations: Mapped[list["Translation"]] = relationship(
        back_populates="listing",
        cascade="all, delete-orphan",
    )
    price_history: Mapped[list["PriceHistory"]] = relationship(
        back_populates="listing",
        cascade="all, delete-orphan",
    )


class Translation(Base, TimestampMixin):
    __tablename__ = "translations"
    __table_args__ = (
        UniqueConstraint("listing_id", "language", name="uq_translations_listing_language"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    listing_id: Mapped[int] = mapped_column(
        ForeignKey("listings.id", ondelete="CASCADE"),
        nullable=False,
    )
    language: Mapped[LanguageCode] = mapped_column(
        Enum(LanguageCode, name="language_code", native_enum=False),
        default=LanguageCode.RU,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    features_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_text_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    provider: Mapped[str] = mapped_column(String(64), default="openai", nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    listing: Mapped["Listing"] = relationship(back_populates="translations")


class PropertyFeature(Base, TimestampMixin):
    __tablename__ = "property_features"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    property_id: Mapped[int] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    condition: Mapped[str | None] = mapped_column(String(100), nullable=True)
    furnished: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    heating: Mapped[str | None] = mapped_column(String(100), nullable=True)
    parking: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    terrace_balcony: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    elevator: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    air_conditioning: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    extra_attributes: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    property: Mapped["Property"] = relationship(back_populates="features")


class PropertyMedia(Base, TimestampMixin):
    __tablename__ = "property_media"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    property_id: Mapped[int] = mapped_column(
        ForeignKey("properties.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    listing_id: Mapped[int | None] = mapped_column(
        ForeignKey("listings.id", ondelete="SET NULL"),
        nullable=True,
    )
    url: Mapped[str] = mapped_column(String(1024), nullable=False)
    perceptual_hash: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    storage_allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    property: Mapped["Property"] = relationship(back_populates="media")


class PriceHistory(Base, TimestampMixin):
    __tablename__ = "price_history"
    __table_args__ = (Index("ix_price_history_listing_recorded", "listing_id", "recorded_at"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    listing_id: Mapped[int] = mapped_column(
        ForeignKey("listings.id", ondelete="CASCADE"),
        nullable=False,
    )
    property_id: Mapped[int | None] = mapped_column(
        ForeignKey("properties.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    price: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[CurrencyCode] = mapped_column(
        Enum(CurrencyCode, name="currency_code", native_enum=False),
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    listing: Mapped["Listing"] = relationship(back_populates="price_history")
    property: Mapped["Property | None"] = relationship(back_populates="price_history")
