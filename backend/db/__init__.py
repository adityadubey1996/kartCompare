"""KartCompare database package.

Re-exports the DB module contract so the backend can import flat names:

    from backend.db import Base, get_session, init_db
    from backend.db import Guest, CompareRequest, ConsentRecord
"""
from __future__ import annotations

from .models import CompareRequest, ConsentRecord, Guest
from .session import (
    AsyncSessionLocal,
    Base,
    engine,
    get_session,
    init_db,
)

__all__ = [
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_session",
    "init_db",
    "Guest",
    "CompareRequest",
    "ConsentRecord",
]
