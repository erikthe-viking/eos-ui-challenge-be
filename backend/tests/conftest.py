import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.database import create_tables
from app.seed import seed_jobs


@pytest.fixture
async def session_factory(tmp_path):
    """A freshly seeded database file for each test."""
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'test.db'}")
    await create_tables(engine)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as db:
        await seed_jobs(db)
    yield factory
    await engine.dispose()


@pytest.fixture
async def db(session_factory):
    async with session_factory() as session:
        yield session
