from __future__ import annotations

import logging

from app.repository.base import Base, dispose_engine, get_engine, init_engine
from app.repository import models  # noqa: F401 - register Process, Job with Base.metadata

logger = logging.getLogger(__name__)


async def on_startup() -> None:
    """Initialize database: create engine and tables. Seed processes via: python -m scripts.seed_processes"""
    init_engine()
    engine = get_engine()
    if engine is None:
        return
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created (if not exist)")

async def on_shutdown() -> None:
    """Dispose database engine on shutdown."""
    await dispose_engine()
