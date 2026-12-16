from fastapi import APIRouter

from app.models import JobSummaryItem

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobSummaryItem])
async def get_jobs():
    raise NotImplementedError


@router.get("/regions", response_model=list[str])
async def get_regions():
    raise NotImplementedError


@router.get("/{job_id}", response_model=JobSummaryItem)
async def get_job(job_id: str):
    raise NotImplementedError


@router.post("", response_model=JobSummaryItem, status_code=201)
async def create_job():
    raise NotImplementedError


@router.patch("/{job_id}/status", response_model=JobSummaryItem)
async def update_job_status(job_id: str):
    raise NotImplementedError
