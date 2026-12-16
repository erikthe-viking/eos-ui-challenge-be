from uuid import UUID

import pytest

VALID = {
    "pad_name": "Bakken Omega",
    "region_name": "Bakken",
    "plan_start_date": "2026-01-15",
    "days_planned": 30,
}


async def test_create_job_uses_defaults_and_is_saved(client):
    response = await client.post("/api/jobs", json=VALID)
    assert response.status_code == 201
    job = response.json()
    UUID(job["job_id"].removeprefix("job-"))
    assert job == VALID | {"job_id": job["job_id"], "status_name": "Planned", "percent_complete": 0}
    assert response.headers["Location"] == f"/api/jobs/{job['job_id']}"
    assert (await client.get(response.headers["Location"])).json() == job


async def test_create_job_already_underway(client):
    body = VALID | {"status_name": "Active", "percent_complete": 40}
    response = await client.post("/api/jobs", json=body)
    assert response.status_code == 201
    assert response.json()["status_name"] == "Active"
    assert response.json()["percent_complete"] == 40


async def test_names_are_trimmed(client):
    response = await client.post("/api/jobs", json=VALID | {"pad_name": "  Bakken Omega  "})
    assert response.json()["pad_name"] == "Bakken Omega"


@pytest.mark.parametrize("change", [
    {"pad_name": "   "},
    {"pad_name": "x" * 101},
    {"region_name": ""},
    {"plan_start_date": "not-a-date"},
    {"days_planned": 0},
    {"days_planned": 10**30},
    {"status_name": "Nonsense"},
    {"status_name": "Active", "percent_complete": 101},
    {"status_name": "Complete"},  # percent defaults to 0
    {"percent_complete": 10},  # status defaults to Planned
    {"job_id": "job-mine"},
    {"percent_compelte": 10},
])
async def test_invalid_job_returns_422_and_saves_nothing(client, change):
    response = await client.post("/api/jobs", json=VALID | change)
    assert response.status_code == 422
    assert (await client.get("/api/jobs")).headers["X-Total-Count"] == "20"


@pytest.mark.parametrize("field", VALID)
async def test_required_fields(client, field):
    body = {key: value for key, value in VALID.items() if key != field}
    assert (await client.post("/api/jobs", json=body)).status_code == 422
