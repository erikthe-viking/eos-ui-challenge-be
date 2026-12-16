"""Job queries and business rules. Nothing here knows about HTTP."""

from collections.abc import Sequence
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import JobCreate, JobStatus, progress_error
from app.orm import Job


class JobNotFoundError(Exception):
    def __init__(self, job_id: str):
        super().__init__(f"Job '{job_id}' not found")


class InvalidStatusChangeError(Exception):
    pass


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


async def create_job(db: AsyncSession, data: JobCreate) -> Job:
    # A random ID needs no "read the last one and add one" step, which breaks
    # when two requests arrive together.
    job = Job(job_id=f"job-{uuid4()}", **data.model_dump())
    db.add(job)
    await db.commit()
    return job


async def update_status(db: AsyncSession, job_id: str, new_status: JobStatus) -> Job:
    job = await get_job(db, job_id)
    percent = 100 if new_status == JobStatus.COMPLETE else job.percent_complete
    if error := progress_error(new_status, percent):
        raise InvalidStatusChangeError(error)

    job.status_name = new_status
    job.percent_complete = percent
    try:
        await db.commit()
    except IntegrityError:
        # The row changed after we read it, and the database refused the result.
        await db.rollback()
        raise InvalidStatusChangeError("The job changed at the same time; reload it and try again")
    return job
