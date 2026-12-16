from pydantic import BaseModel


# The types below reflect the shape of the provided seed data.
# Feel free to improve or extend them — type choices are part of the challenge.
class JobSummaryItem(BaseModel):
    job_id: str
    pad_name: str
    status_name: str
    region_name: str
    plan_start_date: str
    days_planned: int
    percent_complete: int
