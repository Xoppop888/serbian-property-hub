from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from .properties import Property


class Location(Base, TimestampMixin):
    __tablename__ = "locations"
    __table_args__ = (
        UniqueConstraint("city_slug", "district_slug", name="uq_locations_city_district"),
        Index("ix_locations_city_slug", "city_slug"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    city_slug: Mapped[str] = mapped_column(String(100), nullable=False)
    city_name_sr: Mapped[str] = mapped_column(String(128), nullable=False)
    city_name_ru: Mapped[str] = mapped_column(String(128), nullable=False)
    district_slug: Mapped[str | None] = mapped_column(String(100), nullable=True)
    district_name_sr: Mapped[str | None] = mapped_column(String(128), nullable=True)
    district_name_ru: Mapped[str | None] = mapped_column(String(128), nullable=True)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("locations.id", ondelete="SET NULL"),
        nullable=True,
    )
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_popular: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    parent: Mapped["Location | None"] = relationship(remote_side=[id], backref="districts")
    properties: Mapped[list["Property"]] = relationship(back_populates="location")
