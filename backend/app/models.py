from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class JobStatus(StrEnum):
    ACTIVE = "Active"
    PLANNED = "Planned"
    COMPLETE = "Complete"
    ON_HOLD = "On Hold"


def progress_error(status: JobStatus, percent_complete: int) -> str | None:
    """The rule linking status and progress. Returns why it is broken, or None."""
    if status == JobStatus.COMPLETE and percent_complete != 100:
        return "A Complete job must be at 100 percent"
    if status == JobStatus.PLANNED and percent_complete != 0:
        return "A Planned job must be at 0 percent"
    return None


class JobSummaryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_id: str
    pad_name: str
    status_name: JobStatus
    region_name: str
    plan_start_date: date
    days_planned: int
    percent_complete: int
