"""Database engine and session management (async SQLAlchemy + PostgreSQL)."""

from __future__ import annotations

import logging
import os
from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.utils.common_utils import CONFIG

logger = logging.getLogger(__name__)

_async_engine: Any = None
_async_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_database_url() -> str:
    """Build async PostgreSQL URL from config (env vars override for Docker)."""
    db = CONFIG.config.get("DATABASE") or CONFIG.config.get("database") or {}
    host = os.environ.get("DATABASE_HOST") or db.get("host", "localhost")
    port = int(os.environ.get("DATABASE_PORT", 0) or db.get("port", 5432))
    user = os.environ.get("DATABASE_USER") or db.get("user", "postgres")
    password = os.environ.get("DATABASE_PASSWORD") or db.get("password", "postgres")
    name = os.environ.get("DATABASE_NAME") or db.get("name", "ogc_processes")
    return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"


def get_engine():
    """Return the async engine (None if not initialized)."""
    return _async_engine


def init_engine() -> None:
    """Create async engine and session factory. Call once at app startup."""
    global _async_engine, _async_session_factory
    url = get_database_url()
    _async_engine = create_async_engine(
        url,
        echo=False,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )
    _async_session_factory = async_sessionmaker(
        _async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    logger.info("Database engine initialized")


async def dispose_engine() -> None:
    """Dispose engine. Call on app shutdown."""
    global _async_engine
    if _async_engine is not None:
        await _async_engine.dispose()
        _async_engine = None
    logger.info("Database engine disposed")


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yield an async session."""
    if _async_session_factory is None:
        raise RuntimeError("Database not initialized; call init_engine() in lifespan")
    async with _async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for models."""

    pass
