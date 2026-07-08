"""
Business Brain — Database Engine & Session
Handles both SQLite (local dev) and PostgreSQL (production) transparently.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import settings


# ── Declarative Base ──────────────────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ── Engine Factory ────────────────────────────────────────────────────────────
def _make_sync_engine():
    url = settings.DATABASE_URL
    if settings.is_sqlite:
        engine = create_engine(
            url,
            connect_args={"check_same_thread": False},
            echo=settings.ENVIRONMENT == "development",
        )
        # Enable WAL mode for concurrent read/write on SQLite
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_conn, _):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine
    else:
        return create_engine(url, echo=settings.ENVIRONMENT == "development")


def _make_async_engine():
    url = settings.DATABASE_URL
    if settings.is_sqlite:
        async_url = url.replace("sqlite:///", "sqlite+aiosqlite:///")
    else:
        async_url = url.replace("postgresql://", "postgresql+asyncpg://")
    return create_async_engine(async_url, echo=settings.ENVIRONMENT == "development")


sync_engine = _make_sync_engine()
async_engine = _make_async_engine()

SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# ── Dependency Injectors ──────────────────────────────────────────────────────
def get_sync_db() -> Session:
    db = SyncSessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


# ── Startup Helper ────────────────────────────────────────────────────────────
def init_db():
    """Create all tables (used in dev / tests). Alembic handles prod migrations."""
    from app.models import models  # noqa: F401 — registers models on Base
    Base.metadata.create_all(bind=sync_engine)
