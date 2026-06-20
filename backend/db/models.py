"""SQLAlchemy 2.0 ORM models for KartCompare (DPDP / privacy-by-design).

Tables:
  - guests           : one row per anonymous visitor (guest-id cookie).
  - compare_requests : one row per price-comparison job.
  - consent_records  : append-only consent ledger.

Design notes:
  - UUID primary keys are stored as strings for sqlite/postgres portability.
  - JSON columns use the generic SQLAlchemy JSON type (works on both).
  - Timestamps are timezone-aware with server-side defaults where sensible.
  - Raw IP is stored separately from its anonymised form (DPDP minimisation).
"""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy import JSON as SA_JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .session import Base


def _new_uuid() -> str:
    """Generate a new UUID4 as a string (portable across sqlite/postgres)."""
    return str(uuid.uuid4())


class Guest(Base):
    """An anonymous visitor identified by the signed ``kc_guest`` cookie."""

    __tablename__ = "guests"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    first_ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    first_ip_anon: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True)
    country: Mapped[str | None] = mapped_column(String(64), nullable=True)
    city: Mapped[str | None] = mapped_column(String(128), nullable=True)

    compare_requests: Mapped[list[CompareRequest]] = relationship(
        back_populates="guest",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    consent_records: Mapped[list[ConsentRecord]] = relationship(
        back_populates="guest",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class CompareRequest(Base):
    """A single price-comparison job and its outcome."""

    __tablename__ = "compare_requests"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    guest_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("guests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[str | None] = mapped_column(
        String(64), nullable=True, index=True
    )

    share_url: Mapped[str] = mapped_column(Text, nullable=False)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lon: Mapped[float] = mapped_column(Float, nullable=False)

    ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    ip_anon: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True)
    city: Mapped[str | None] = mapped_column(String(128), nullable=True)

    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="pending"
    )
    item_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cheapest_platform: Mapped[str | None] = mapped_column(
        String(32), nullable=True
    )
    total_savings: Mapped[float | None] = mapped_column(Float, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    result_json: Mapped[dict | None] = mapped_column(SA_JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    guest: Mapped[Guest] = relationship(back_populates="compare_requests")


class ConsentRecord(Base):
    """Append-only record that a guest accepted (or declined) the policies."""

    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_uuid
    )
    guest_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("guests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    policy_version: Mapped[str] = mapped_column(String(32), nullable=False)
    terms_version: Mapped[str] = mapped_column(String(32), nullable=False)
    consent_given: Mapped[bool] = mapped_column(Boolean, nullable=False)
    ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    guest: Mapped[Guest] = relationship(back_populates="consent_records")
