"""Legal document endpoints — serve Terms & Privacy markdown + versions.

Markdown lives in ``<repo>/legal/*.md`` (terms.md, privacy.md). The current
policy/terms versions come from ``settings`` so the frontend can detect when a
user must re-consent.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException

from ..config import settings

router = APIRouter(prefix="/api/legal", tags=["legal"])

# backend/routers/legal.py -> backend/routers -> backend -> repo root -> legal/
_LEGAL_DIR = Path(__file__).resolve().parents[2] / "legal"

# Accept either the short (terms.md) or descriptive (TERMS_OF_SERVICE.md)
# filename, since the legal docs are owned by another agent.
_TERMS_CANDIDATES = ("terms.md", "TERMS_OF_SERVICE.md", "TERMS.md")
_PRIVACY_CANDIDATES = ("privacy.md", "PRIVACY_POLICY.md", "PRIVACY.md")


def _read_legal(candidates: tuple[str, ...]) -> str:
    for name in candidates:
        path = _LEGAL_DIR / name
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise HTTPException(status_code=404, detail=f"Legal document not found ({candidates[0]})")


@router.get("/terms")
async def get_terms() -> dict:
    """Return the Terms of Service markdown + its version."""
    return {
        "version": settings.terms_version,
        "content": _read_legal(_TERMS_CANDIDATES),
    }


@router.get("/privacy")
async def get_privacy() -> dict:
    """Return the Privacy Policy markdown + its version."""
    return {
        "version": settings.policy_version,
        "content": _read_legal(_PRIVACY_CANDIDATES),
    }


@router.get("/versions")
async def get_versions() -> dict:
    """Return the current legal document versions for consent checks."""
    return {
        "terms_version": settings.terms_version,
        "policy_version": settings.policy_version,
        "data_retention_days": settings.data_retention_days,
    }
