"""Job queries and business rules. Nothing here knows about HTTP."""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import JobStatus
from app.orm import Job


class JobNotFoundError(Exception):
    def __init__(self, job_id: str):
        super().__init__(f"Job '{job_id}' not found")


async def list_jobs(
    db: AsyncSession,
    *,
    regions: Sequence[str],
    statuses: Sequence[JobStatus],
    limit: int,
    offset: int,
) -> tuple[list[Job], int]:
    """One page of matching jobs, plus how many match in total."""
    query = select(Job)
    if regions:
        query = query.where(Job.region_name.in_(regions))
    if statuses:
        query = query.where(Job.status_name.in_(statuses))

    total = await db.scalar(select(func.count()).select_from(query.subquery()))
    page = query.order_by(Job.plan_start_date, Job.job_id).limit(limit).offset(offset)
    return list(await db.scalars(page)), total


async def list_regions(db: AsyncSession) -> list[str]:
    query = select(Job.region_name).distinct().order_by(Job.region_name)
    return list(await db.scalars(query))


async def get_job(db: AsyncSession, job_id: str) -> Job:
    job = await db.get(Job, job_id)
    if job is None:
        raise JobNotFoundError(job_id)
    return job
