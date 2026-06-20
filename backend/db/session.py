"""Async SQLAlchemy engine / session setup for KartCompare.

Exposes:
  - Base                : DeclarativeBase for all ORM models.
  - engine              : AsyncEngine built from DATABASE_URL.
  - AsyncSessionLocal   : async_sessionmaker factory.
  - get_session()       : FastAPI dependency yielding an AsyncSession.
  - init_db()           : create_all helper for dev (sqlite); prod uses Alembic.

DATABASE_URL is read from the environment.
  Dev default : sqlite+aiosqlite:///./kartcompare.db
  Prod        : postgresql+asyncpg://user:pass@host/db
"""
from __future__ import annotations

import os
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

# Default to a local sqlite file for development; override with DATABASE_URL.
DATABASE_URL: str = os.getenv(
    "DATABASE_URL", "sqlite+aiosqlite:///./kartcompare.db"
)


class Base(DeclarativeBase):
    """Declarative base shared by every ORM model and Alembic's metadata."""


engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    future=True,
)

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yield an AsyncSession, committing/rolling back cleanly."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def init_db() -> None:
    """Create all tables for development (sqlite). Production uses Alembic."""
    # Import models so they register on Base.metadata before create_all.
    from . import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
