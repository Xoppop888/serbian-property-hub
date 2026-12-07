from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin
from app.db.enums import ParserJobStatus

if TYPE_CHECKING:
    from .sources import Source


class ParserJob(Base, TimestampMixin):
    __tablename__ = "parser_jobs"
    __table_args__ = (Index("ix_parser_jobs_source_status", "source_id", "status"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"),
        nullable=False,
    )
    status: Mapped[ParserJobStatus] = mapped_column(
        Enum(ParserJobStatus, name="parser_job_status", native_enum=False),
        default=ParserJobStatus.PENDING,
        nullable=False,
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    items_found: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    items_created: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    items_updated: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    items_archived: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    source: Mapped["Source"] = relationship(back_populates="parser_jobs")
    logs: Mapped[list["ParserLog"]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
    )


class ParserLog(Base, TimestampMixin):
    __tablename__ = "parser_logs"
    __table_args__ = (Index("ix_parser_logs_job_level", "job_id", "level"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    job_id: Mapped[int | None] = mapped_column(
        ForeignKey("parser_jobs.id", ondelete="CASCADE"),
        nullable=True,
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"),
        nullable=False,
    )
    level: Mapped[str] = mapped_column(String(20), default="INFO", nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    external_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    details: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    job: Mapped["ParserJob | None"] = relationship(back_populates="logs")
    source: Mapped["Source"] = relationship(back_populates="parser_logs")
