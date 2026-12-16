import pytest

from app.data import SEED_DATA


@pytest.mark.parametrize("query, total", [
    ("", 20),
    ("region=Permian", 4),
    ("status=Active", 7),
    ("status=Active&status=On Hold", 11),
    ("region=Permian&region=Bakken", 6),
    ("region=Permian&status=Active", 3),
    ("region=Nowhere", 0),
    ("region=permian", 0),
])
async def test_filters(client, query, total):
    response = await client.get(f"/api/jobs?{query}")
    assert response.status_code == 200
    assert len(response.json()) == total
    assert response.headers["X-Total-Count"] == str(total)


async def test_jobs_are_ordered_by_start_date(client):
    response = await client.get("/api/jobs?region=Permian")
    assert [job["job_id"] for job in response.json()] == ["job-001", "job-004", "job-009", "job-017"]


async def test_paging_keeps_the_filtered_total(client):
    response = await client.get("/api/jobs?region=Permian&limit=2&offset=1")
    assert [job["job_id"] for job in response.json()] == ["job-004", "job-009"]
    assert response.headers["X-Total-Count"] == "4"


async def test_offset_past_the_end(client):
    response = await client.get("/api/jobs?offset=50")
    assert response.status_code == 200
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "20"


@pytest.mark.parametrize("query", [
    "status=Nonsense", "limit=0", "limit=501", "offset=-1", f"offset={10**30}",
])
async def test_invalid_query_returns_422(client, query):
    assert (await client.get(f"/api/jobs?{query}")).status_code == 422


async def test_browsers_can_read_the_total(client):
    response = await client.get("/api/jobs", headers={"Origin": "http://example.com"})
    assert response.headers["Access-Control-Expose-Headers"] == "X-Total-Count"


async def test_regions_are_unique_and_sorted(client):
    response = await client.get("/api/jobs/regions")
    assert response.status_code == 200
    assert response.json() == ["Bakken", "DJ Basin", "Eagle Ford", "Haynesville", "Marcellus", "Permian"]


async def test_get_job(client):
    response = await client.get("/api/jobs/job-001")
    assert response.status_code == 200
    assert response.json() == SEED_DATA[0]


async def test_get_missing_job(client):
    response = await client.get("/api/jobs/job-999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Job 'job-999' not found"}
