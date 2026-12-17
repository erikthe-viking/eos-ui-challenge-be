from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import ErrorResponse, JobCreate, JobStatus, JobStatusUpdate, JobSummaryItem
from app.services import jobs as job_service

router = APIRouter(prefix="/jobs", tags=["jobs"])

Database = Annotated[AsyncSession, Depends(get_db)]
# Extra response details for the /docs page.
NOT_FOUND = {404: {"model": ErrorResponse, "description": "Job not found"}}
CONFLICT = {
    409: {"model": ErrorResponse, "description": "The change conflicts with the job's progress"}
}
TOTAL_COUNT = {
    200: {
        "headers": {
            "X-Total-Count": {
                "description": "Number of jobs matching the filters, ignoring paging",
                "schema": {"type": "integer"},
            }
        }
    }
}
# A generous cap, far below SQLite's 64-bit limit. Past that limit the query
# would fail with a 500 instead of a 422.
MAX_OFFSET = 2_147_483_647


@router.get("", response_model=list[JobSummaryItem], responses=TOTAL_COUNT)
async def get_jobs(
    db: Database,
    response: Response,
    region: Annotated[list[str] | None, Query()] = None,
    status: Annotated[list[JobStatus] | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0, le=MAX_OFFSET)] = 0,
):
    jobs, total = await job_service.list_jobs(
        db, regions=region or [], statuses=status or [], limit=limit, offset=offset
    )
    response.headers["X-Total-Count"] = str(total)
    return jobs


@router.get("/regions", response_model=list[str])
async def get_regions(db: Database):
    return await job_service.list_regions(db)


@router.get("/{job_id}", response_model=JobSummaryItem, responses=NOT_FOUND)
async def get_job(job_id: str, db: Database):
    return await job_service.get_job(db, job_id)


@router.post("", response_model=JobSummaryItem, status_code=201)
async def create_job(data: JobCreate, db: Database, request: Request, response: Response):
    job = await job_service.create_job(db, data)
    response.headers["Location"] = str(request.app.url_path_for("get_job", job_id=job.job_id))
    return job


@router.patch("/{job_id}/status", response_model=JobSummaryItem, responses=NOT_FOUND | CONFLICT)
async def update_job_status(job_id: str, data: JobStatusUpdate, db: Database):
    return await job_service.update_status(db, job_id, data.status_name)
