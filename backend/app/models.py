from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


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


class JobCreate(BaseModel):
    # Reject unknown fields, so a typo or a client-sent job_id is not ignored.
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "pad_name": "Bakken Omega",
                    "region_name": "Bakken",
                    "plan_start_date": "2026-01-15",
                    "days_planned": 30,
                    "status_name": "Active",
                    "percent_complete": 40,
                }
            ]
        },
    )

    pad_name: str = Field(min_length=1, max_length=100)
    region_name: str = Field(min_length=1, max_length=100)
    plan_start_date: date
    days_planned: int = Field(ge=1, le=3650)
    status_name: JobStatus = JobStatus.PLANNED
    percent_complete: int = Field(default=0, ge=0, le=100)

    @model_validator(mode="after")
    def check_progress(self):
        if error := progress_error(self.status_name, self.percent_complete):
            raise ValueError(error)
        return self


class JobStatusUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid", json_schema_extra={"examples": [{"status_name": "Complete"}]}
    )

    status_name: JobStatus


class ErrorResponse(BaseModel):
    detail: str
