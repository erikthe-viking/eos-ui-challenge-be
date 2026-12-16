"""Load the sample jobs: python -m app.seed"""

import asyncio
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.data import SEED_DATA
from app.database import SessionLocal, create_tables, engine
from app.orm import Job


async def seed_jobs(db: AsyncSession) -> int:
    """Add the sample jobs that are missing. Existing rows are left alone."""
    existing = set(await db.scalars(select(Job.job_id)))
    new_jobs = [
        Job(**item | {"plan_start_date": date.fromisoformat(item["plan_start_date"])})
        for item in SEED_DATA
        if item["job_id"] not in existing
    ]
    db.add_all(new_jobs)
    await db.commit()
    return len(new_jobs)


async def main() -> None:
    await create_tables(engine)
    async with SessionLocal() as db:
        added = await seed_jobs(db)
    await engine.dispose()
    print(f"Added {added} jobs ({len(SEED_DATA) - added} already present)")


if __name__ == "__main__":
    asyncio.run(main())
