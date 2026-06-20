"""Consent endpoints (DPDP).

``POST /api/consent`` records the guest's accept/decline against the current
policy/terms versions. ``GET /api/consent`` returns the guest's latest consent
status so the frontend can decide whether to show the consent gate.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..db import get_session
from ..services import logging_service

router = APIRouter(prefix="/api/consent", tags=["consent"])


class ConsentIn(BaseModel):
    accepted: bool


class ConsentStatus(BaseModel):
    consent_given: bool
    policy_version: str | None = None
    terms_version: str | None = None
    created_at: str | None = None
    current_policy_version: str
    current_terms_version: str
    up_to_date: bool


@router.post("", response_model=ConsentStatus)
async def post_consent(
    payload: ConsentIn,
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> ConsentStatus:
    """Record a consent decision for the current guest."""
    guest_id = request.state.guest_id

    # Ensure a guest row exists before recording consent.
    await logging_service.upsert_guest(
        session,
        guest_id=guest_id,
        ip=request.state.client_ip,
        ip_anon=request.state.client_ip_anon,
        user_agent=request.state.user_agent,
    )
    record = await logging_service.record_consent(
        session,
        guest_id=guest_id,
        consent_given=payload.accepted,
        policy_version=settings.policy_version,
        terms_version=settings.terms_version,
        ip=request.state.client_ip,
        user_agent=request.state.user_agent,
    )
    await session.commit()

    return ConsentStatus(
        consent_given=record.consent_given,
        policy_version=record.policy_version,
        terms_version=record.terms_version,
        created_at=record.created_at.isoformat() if record.created_at else None,
        current_policy_version=settings.policy_version,
        current_terms_version=settings.terms_version,
        up_to_date=(
            record.consent_given
            and record.policy_version == settings.policy_version
            and record.terms_version == settings.terms_version
        ),
    )


@router.get("", response_model=ConsentStatus)
async def get_consent(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> ConsentStatus:
    """Return the latest consent status for the current guest."""
    guest_id = request.state.guest_id
    record = await logging_service.get_latest_consent(session, guest_id)

    if record is None:
        return ConsentStatus(
            consent_given=False,
            current_policy_version=settings.policy_version,
            current_terms_version=settings.terms_version,
            up_to_date=False,
        )

    return ConsentStatus(
        consent_given=record.consent_given,
        policy_version=record.policy_version,
        terms_version=record.terms_version,
        created_at=record.created_at.isoformat() if record.created_at else None,
        current_policy_version=settings.policy_version,
        current_terms_version=settings.terms_version,
        up_to_date=(
            record.consent_given
            and record.policy_version == settings.policy_version
            and record.terms_version == settings.terms_version
        ),
    )
