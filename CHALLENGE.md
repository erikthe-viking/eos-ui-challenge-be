# EOS — Backend Coding Challenge

## Overview

You're building a REST API to manage **drilling and completion jobs** for an oil and gas operator. Each job represents work at a "pad" (a drilling site) and carries a status, region, planned duration, and completion percentage.

Starter scaffolding and seed data are provided. The implementation — including database setup, seeding, and tests — is up to you.

---

## Setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload   # API at http://localhost:8000
```

Interactive API docs will be available at `http://localhost:8000/docs` once the server is running.

---

## What's Provided

| File | Purpose |
|---|---|
| `app/main.py` | FastAPI app entry point |
| `app/models.py` | Pydantic response schema |
| `app/data.py` | Seed data — use this to populate your database |
| `app/routers/jobs.py` | Stubbed router — your implementation goes here |

---

## Requirements

### Database

Set up a local **SQLite** database using **SQLAlchemy**. Write a seed script to populate it from the data in `app/data.py`. How you structure the database layer is up to you.

### Endpoints

Implement the following endpoints. The request/response contracts, status codes, and error handling are part of the challenge — design them as you would for a production API.

| Endpoint | Description |
|---|---|
| `GET /api/jobs` | Return a list of jobs. Support filtering by at least region and status. |
| `GET /api/jobs/regions` | Return a list of unique region names. |
| `GET /api/jobs/{job_id}` | Return a single job by ID. |
| `POST /api/jobs` | Create a new job. The server should generate the job ID. |
| `PATCH /api/jobs/{job_id}/status` | Update the status of a job. Valid statuses are: `Active`, `Planned`, `Complete`, `On Hold`. |

### Tests

Include a **pytest** test suite covering the key behaviors of your API. Breadth and thoughtfulness matter more than line count.

---

## Submission

Please submit either:

- A ZIP of the project (excluding `.venv/`), or
- A link to a Git branch / fork

Include a short note (3–5 sentences) on the decisions you made and any tradeoffs or assumptions.
