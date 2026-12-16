from datetime import date

from sqlalchemy import CheckConstraint, Enum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.models import JobStatus


class Base(DeclarativeBase):
    pass


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        CheckConstraint("days_planned >= 1", name="ck_jobs_days_planned"),
        CheckConstraint("percent_complete BETWEEN 0 AND 100", name="ck_jobs_percent_range"),
        # Same rule as progress_error(). It also catches two requests that
        # each pass the Python check but conflict when saved.
        CheckConstraint(
            "(status_name != 'Complete' OR percent_complete = 100) AND "
            "(status_name != 'Planned' OR percent_complete = 0)",
            name="ck_jobs_status_progress",
        ),
    )

    job_id: Mapped[str] = mapped_column(primary_key=True)
    pad_name: Mapped[str]
    status_name: Mapped[JobStatus] = mapped_column(
        Enum(
            JobStatus,
            name="ck_jobs_status_name",
            native_enum=False,
            create_constraint=True,
            # Store "On Hold", not the member name "ON_HOLD".
            values_callable=lambda statuses: [status.value for status in statuses],
        )
    )
    region_name: Mapped[str] = mapped_column(index=True)
    plan_start_date: Mapped[date]
    days_planned: Mapped[int]
    percent_complete: Mapped[int]
