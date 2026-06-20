"""Persistence helpers bridging request context and the DB models.

All functions take an :class:`AsyncSession` and operate on the SQLAlchemy
models exported by ``backend.db``. They are deliberately thin so callers
(routers / queue worker) control transaction boundaries.

Privacy-by-design (DPDP): the raw IP and the anonymised IP are stored in
separate columns; consent is recorded *before* any compare processing; data is
collected only for the documented comparison purpose and retained per
``settings.data_retention_days``.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db import CompareRequest, ConsentRecord, Guest


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid.uuid4())


async def upsert_guest(
    session: AsyncSession,
    *,
    guest_id: str,
    ip: str | None = None,
    ip_anon: str | None = None,
    user_agent: str | None = None,
    country: str | None = None,
    city: str | None = None,
) -> Guest:
    """Create the guest row on first sight or refresh ``last_seen_at``.

    First-seen network context (``first_ip``/``first_ip_anon``/``user_agent``)
    is recorded once and not overwritten on subsequent visits.
    """
    guest = await session.get(Guest, guest_id)
    now = _utcnow()
    if guest is None:
        guest = Guest(
            id=guest_id,
            created_at=now,
            last_seen_at=now,
            first_ip=ip,
            first_ip_anon=ip_anon,
            user_agent=user_agent,
            country=country,
            city=city,
        )
        session.add(guest)
    else:
        guest.last_seen_at = now
        if user_agent and not guest.user_agent:
            guest.user_agent = user_agent
        if city and not guest.city:
            guest.city = city
        if country and not guest.country:
            guest.country = country
    await session.flush()
    return guest


async def create_compare_request(
    session: AsyncSession,
    *,
    guest_id: str,
    job_id: str | None,
    share_url: str,
    lat: float,
    lon: float,
    ip: str | None = None,
    ip_anon: str | None = None,
    user_agent: str | None = None,
    city: str | None = None,
    status: str = "pending",
) -> CompareRequest:
    """Insert a ``CompareRequest`` row linked to the guest + job."""
    row = CompareRequest(
        id=_new_id(),
        guest_id=guest_id,
        job_id=job_id,
        share_url=share_url,
        lat=lat,
        lon=lon,
        ip=ip,
        ip_anon=ip_anon,
        user_agent=user_agent,
        city=city,
        status=status,
        created_at=_utcnow(),
    )
    session.add(row)
    await session.flush()
    return row


async def complete_compare_request(
    session: AsyncSession,
    *,
    job_id: str,
    status: str,
    item_count: int | None = None,
    cheapest_platform: str | None = None,
    total_savings: float | None = None,
    result_json: Any | None = None,
    error: str | None = None,
) -> CompareRequest | None:
    """Mark the compare request for ``job_id`` finished (done/failed).

    Returns the updated row, or ``None`` if no matching request exists.
    """
    result = await session.execute(
        select(CompareRequest).where(CompareRequest.job_id == job_id)
    )
    row = result.scalar_one_or_none()
    if row is None:
        return None

    row.status = status
    row.item_count = item_count
    row.cheapest_platform = cheapest_platform
    row.total_savings = total_savings
    row.result_json = result_json
    row.error = error
    row.completed_at = _utcnow()
    await session.flush()
    return row


async def record_consent(
    session: AsyncSession,
    *,
    guest_id: str,
    consent_given: bool,
    policy_version: str,
    terms_version: str,
    ip: str | None = None,
    user_agent: str | None = None,
) -> ConsentRecord:
    """Append an immutable consent record for the guest."""
    record = ConsentRecord(
        id=_new_id(),
        guest_id=guest_id,
        policy_version=policy_version,
        terms_version=terms_version,
        consent_given=consent_given,
        ip=ip,
        user_agent=user_agent,
        created_at=_utcnow(),
    )
    session.add(record)
    await session.flush()
    return record


async def get_latest_consent(
    session: AsyncSession,
    guest_id: str,
) -> ConsentRecord | None:
    """Return the most recent consent record for the guest, if any."""
    result = await session.execute(
        select(ConsentRecord)
        .where(ConsentRecord.guest_id == guest_id)
        .order_by(ConsentRecord.created_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()
