from datetime import date

import pytest

from app.models import JobStatus
from app.orm import Job
from app.services.jobs import InvalidStatusChangeError, get_job, update_status


@pytest.mark.parametrize("job_id, status, percent", [
    ("job-001", "On Hold", 62),  # an ordinary change keeps progress
    ("job-004", "Complete", 100),  # was at 35
    ("job-003", "Active", 100),  # reopened
    ("job-002", "Active", 0),
    ("job-001", "Active", 62),  # the same status again
])
async def test_status_change(client, job_id, status, percent):
    response = await client.patch(f"/api/jobs/{job_id}/status", json={"status_name": status})
    assert response.status_code == 200
    assert response.json()["status_name"] == status
    assert response.json()["percent_complete"] == percent
    assert (await client.get(f"/api/jobs/{job_id}")).json() == response.json()


@pytest.mark.parametrize("job_id", ["job-001", "job-003"])
async def test_job_with_progress_cannot_return_to_planned(client, job_id):
    before = (await client.get(f"/api/jobs/{job_id}")).json()
    response = await client.patch(f"/api/jobs/{job_id}/status", json={"status_name": "Planned"})
    assert response.status_code == 409
    assert isinstance(response.json()["detail"], str)
    assert (await client.get(f"/api/jobs/{job_id}")).json() == before


async def test_missing_job(client):
    response = await client.patch("/api/jobs/job-999/status", json={"status_name": "Active"})
    assert response.status_code == 404
    assert response.json() == {"detail": "Job 'job-999' not found"}


@pytest.mark.parametrize("body", [
    {},
    {"status_name": "Nonsense"},
    {"status_name": None},
    {"status_name": "Active", "percent_complete": 5},
])
async def test_invalid_body_returns_422(client, body):
    response = await client.patch("/api/jobs/job-001/status", json=body)
    assert response.status_code == 422


async def test_simultaneous_changes_cannot_break_the_rule(session_factory):
    async with session_factory() as db:
        db.add(Job(
            job_id="job-race", pad_name="Race", region_name="Bakken",
            plan_start_date=date(2026, 1, 1), days_planned=10,
            status_name=JobStatus.ACTIVE, percent_complete=0,
        ))
        await db.commit()

    async with session_factory() as first, session_factory() as second:
        # Keep the reference: sessions hold loaded objects weakly.
        stale = await get_job(first, "job-race")
        assert stale.percent_complete == 0
        await update_status(second, "job-race", JobStatus.COMPLETE)
        # The first request still sees 0 percent, so its Python check passes.
        with pytest.raises(InvalidStatusChangeError):
            await update_status(first, "job-race", JobStatus.PLANNED)

    async with session_factory() as db:
        job = await db.get(Job, "job-race")
        assert (job.status_name, job.percent_complete) == (JobStatus.COMPLETE, 100)
