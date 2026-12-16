import os
from collections.abc import AsyncIterator
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.orm import Base

# Built from this file's location so the server and seed script always share
# one database, whatever directory they are started from.
DEFAULT_PATH = Path(__file__).resolve().parents[1] / "eos.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite+aiosqlite:///{DEFAULT_PATH}")

engine = create_async_engine(DATABASE_URL)
# Keep loaded values after commit: async sessions cannot lazy-load them again.
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def create_tables(engine: AsyncEngine) -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
