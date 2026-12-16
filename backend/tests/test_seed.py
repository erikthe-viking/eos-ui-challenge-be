from datetime import date

from sqlalchemy import func, select

from app.models import JobStatus
from app.orm import Job
from app.seed import seed_jobs


async def test_seed_loads_every_job(db):
    assert await db.scalar(select(func.count()).select_from(Job)) == 20
    job = await db.get(Job, "job-006")
    assert job.status_name == JobStatus.ON_HOLD
    assert job.plan_start_date == date(2025, 2, 14)


async def test_seeding_again_adds_nothing_and_keeps_edits(db):
    job = await db.get(Job, "job-001")
    job.pad_name = "Edited"
    await db.commit()

    assert await seed_jobs(db) == 0
    await db.refresh(job)
    assert job.pad_name == "Edited"
