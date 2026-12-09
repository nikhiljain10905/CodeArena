from typing import AsyncGenerator, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings
from app.db.models import Base

_engine: Optional[AsyncEngine] = None
_session_factory: Optional[async_sessionmaker[AsyncSession]] = None


async def _create_working_engine() -> AsyncEngine:
    settings = get_settings()
    primary_url = settings.DATABASE_URL
    try:
        eng = create_async_engine(primary_url, echo=False, pool_pre_ping=True)
        async with eng.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return eng
    except Exception:
        if not settings.USE_SQLITE_FALLBACK:
            raise
        eng = create_async_engine(settings.SQLITE_DATABASE_URL, echo=False)
        async with eng.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return eng


async def init_db() -> AsyncEngine:
    global _engine, _session_factory
    if _engine is None:
        _engine = await _create_working_engine()
        _session_factory = async_sessionmaker(_engine, expire_on_commit=False, class_=AsyncSession)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    return _engine


def configure_db_for_tests(database_url: str) -> async_sessionmaker[AsyncSession]:
    global _engine, _session_factory
    _engine = create_async_engine(database_url, echo=False)
    _session_factory = async_sessionmaker(_engine, expire_on_commit=False, class_=AsyncSession)
    return _session_factory


async def create_all_tables() -> None:
    if _engine is None:
        await init_db()
    else:
        async with _engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)


async def get_session_factory() -> async_sessionmaker[AsyncSession]:
    if _session_factory is None:
        await init_db()
    assert _session_factory is not None
    return _session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    factory = await get_session_factory()
    async with factory() as session:
        yield session
