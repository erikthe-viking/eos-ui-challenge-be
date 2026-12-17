# EOS Job Summary API

[![Tests](https://github.com/erikthe-viking/eos-ui-challenge-be/actions/workflows/tests.yml/badge.svg)](https://github.com/erikthe-viking/eos-ui-challenge-be/actions/workflows/tests.yml)

A REST API for drilling and completion jobs, built with FastAPI, async SQLAlchemy and SQLite.

## Setup

Requires **Python 3.11, 3.12 or 3.13**. The pinned packages do not install on 3.14 or newer.

1. Create and activate a virtual environment, from this `backend/` folder:
   ```bash
   python3.12 -m venv .venv && source .venv/bin/activate   # or python3.11 / python3.13
   ```
2. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Load the sample jobs (safe to run again; it only adds missing jobs):
   ```bash
   python -m app.seed
   ```
4. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

The API runs at http://localhost:8000, with interactive docs at http://localhost:8000/docs.

The database is `backend/eos.db`. Set `DATABASE_URL` to use a different one.

## Tests

```bash
pytest
```

Each test gets its own freshly seeded temporary database.

## Endpoints

| Endpoint | Description | Errors |
|---|---|---|
| `GET /api/jobs` | List jobs | 422 |
| `GET /api/jobs/regions` | Unique region names | |
| `GET /api/jobs/{job_id}` | One job | 404 |
| `POST /api/jobs` | Create a job; the server assigns the ID | 422 |
| `PATCH /api/jobs/{job_id}/status` | Change a job's status | 404, 409, 422 |

**Listing.** `region` and `status` can each be repeated: values of one are combined with OR, and the two filters with AND. Matching is case-sensitive. Use `limit` (default 100, maximum 500) and `offset` to page; the `X-Total-Count` header holds the total number of matches.

```bash
curl -i "http://localhost:8000/api/jobs?region=Permian&status=Active&status=On%20Hold"
```

**Changing status.** Valid statuses are `Active`, `Planned`, `Complete` and `On Hold`. A `Complete` job is always at 100 percent and a `Planned` job at 0. Completing a job sets it to 100; moving a job with progress back to `Planned` returns 409.

```bash
curl -X PATCH http://localhost:8000/api/jobs/job-004/status \
  -H "Content-Type: application/json" -d '{"status_name": "Complete"}'
```

**Creating.** `days_planned` must be 1 to 3650 and names 1 to 100 characters. Unknown fields are rejected.

## Decisions and tradeoffs

I assumed status and progress should never contradict each other, so completing a job sets it to 100 percent and a job with progress cannot return to `Planned`; a database constraint backs this up when requests arrive at the same time. The cost is that completing a job by mistake loses its real percentage, which status history would fix in production. I followed the scaffold's async setup, although it brings no speed benefit with SQLite. New IDs are UUID-based, avoiding the race in "read the last number and add one". For production I would add migrations, authentication and Postgres.
