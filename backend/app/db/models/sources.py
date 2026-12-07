from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.db.enums import IntegrationMode

if TYPE_CHECKING:
    from .parsers import ParserJob, ParserLog
    from .properties import Listing


class Source(Base, TimestampMixin):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    base_url: Mapped[str] = mapped_column(String(255), nullable=False)
    integration_mode: Mapped[IntegrationMode] = mapped_column(
        Enum(IntegrationMode, name="integration_mode", native_enum=False),
        default=IntegrationMode.DISABLED,
        nullable=False,
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rate_limit_rpm: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    robots_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    tos_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    listings: Mapped[list["Listing"]] = relationship(back_populates="source")
    parser_jobs: Mapped[list["ParserJob"]] = relationship(back_populates="source")
    parser_logs: Mapped[list["ParserLog"]] = relationship(back_populates="source")
