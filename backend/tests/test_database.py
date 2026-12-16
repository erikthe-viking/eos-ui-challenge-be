import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.models import JobStatus, progress_error

BACKEND = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("status, percent, ok", [
    ("Complete", 100, True), ("Complete", 99, False),
    ("Planned", 0, True), ("Planned", 1, False),
    ("Active", 0, True), ("Active", 100, True), ("On Hold", 50, True),
])
def test_progress_rule(status, percent, ok):
    assert (progress_error(JobStatus(status), percent) is None) is ok


@pytest.mark.parametrize("change", [
    "status_name = 'Complete'",  # job-001 is at 62%
    "status_name = 'Planned'",
    "status_name = 'Nonsense'",
    "percent_complete = 101",
    "days_planned = 0",
])
async def test_database_rejects_invalid_rows(db, change):
    with pytest.raises(IntegrityError):
        await db.execute(text(f"UPDATE jobs SET {change} WHERE job_id = 'job-001'"))


def test_default_database_path_ignores_working_directory(tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
    env["PYTHONPATH"] = str(BACKEND)
    result = subprocess.run(
        [sys.executable, "-c", "from app.database import DATABASE_URL; print(DATABASE_URL)"],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=True,
    )
    assert result.stdout.strip() == f"sqlite+aiosqlite:///{BACKEND / 'eos.db'}"
