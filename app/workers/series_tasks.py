"""OFF-by-default TV task, never dispatched onto the movie queue."""

from datetime import datetime, timezone
from app.config.settings import settings


def series_schedule():
    if (
        not settings.SERIES_SCHEDULES_ENABLED
        or not settings.SERIES_INGESTION_ENABLED
        or not settings.SERIES_SOURCE_RIGHTS_REFERENCE.strip()
    ):
        return {}
    # Stagger bounded work. Deployment must supply a dedicated series worker
    # with concurrency=1; do not add this queue to existing movie workers.
    return {
        f"series-{kind}": {
            "task": "series.refresh",
            "schedule": interval,
            "kwargs": {"kind": kind},
            "options": {"queue": "series_ingestion", "expires": 600},
        }
        for kind, interval in (
            ("announcements", 21600),
            ("season_premieres", 21600),
            ("upcoming_episodes", 21600),
            ("recent_episodes", 43200),
            ("metadata", 86400),
            ("availability", 86400),
            ("artwork", 86400),
            ("status", 86400),
        )
        if kind != "availability"
        or (
            settings.SERIES_AVAILABILITY_ENABLED
            and settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
        )
    }


from app.workers.celery_app import celery_app


@celery_app.task(
    name="series.refresh",
    queue="series_ingestion",
    soft_time_limit=540,
    time_limit=600,
    acks_late=True,
    max_retries=0,
)
def refresh(kind="metadata", tick_key=None):
    if not settings.SERIES_SCHEDULES_ENABLED:
        return {"status": "DISABLED"}
    from app.database.connection import SessionLocal
    from app.services.series_jobs import scheduled_refresh

    # Explicit persisted tick key allows exact replay in operational tooling.
    return scheduled_refresh(
        SessionLocal,
        kind=kind,
        tick_key=tick_key or datetime.now(timezone.utc).strftime("%Y%m%dT%H"),
    )
