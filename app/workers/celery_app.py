from celery import Celery
from celery.schedules import crontab
from celery.signals import task_failure, task_success
import logging
from app.config.settings import settings
from app.core.secrets import sanitize_error

# httpx's INFO message includes complete request URLs. Provider credentials may
# be query parameters, so only warnings/errors are allowed into worker logs.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
_omdb_missing = [
    name for name, present in (
        ("IMDB_RATING_PROVIDER", settings.IMDB_RATING_PROVIDER.strip().lower() == "omdb"),
        ("IMDB_RATING_API_URL", bool(settings.IMDB_RATING_API_URL)),
        ("OMDB_API_KEYS", bool((settings.OMDB_API_KEYS or settings.IMDB_RATING_API_KEY).strip())),
    ) if not present
]
_startup_log = logging.getLogger(__name__)
if _omdb_missing:
    _startup_log.warning(
        "OMDb worker configuration: NOT_CONFIGURED; missing=%s",
        ",".join(_omdb_missing),
    )
else:
    _startup_log.info("OMDb worker configuration: READY")

celery_app = Celery("indian_ott_tracker", broker=settings.REDIS_URL, backend=settings.REDIS_URL, include=["app.workers.tasks", "app.workers.series_tasks", "app.tasks"])
# The scheduled OMDb IMDb-rating refresh is disabled until the AI/web research
# system can safely reconcile results; keep the task registered for on-demand use.
_imdb_rating_refresh_entry = (
    {"imdb-rating-refresh": {"task": "ratings.imdb_refresh", "schedule": 21600}}
    if settings.IMDB_RATING_REFRESH_ENABLED
    else {}
)
celery_app.conf.update(
    task_acks_late=True, task_default_retry_delay=60, task_serializer="json",
    result_serializer="json", timezone=settings.SITE_TIMEZONE, enable_utc=True,
    beat_schedule={
        "movie-discovery-morning-evening": {
            "task": "movies.discovery",
            "schedule": crontab(minute=0, hour="8,20"),
        },
        "movie-discovery-weekly-reconciliation": {
            "task": "movies.discovery_weekly",
            "schedule": crontab(minute=30, hour=3, day_of_week="sun"),
        },
        **({"missing-movie-reconciliation": {
            "task": "movies.missing_reconciliation",
            "schedule": max(3600, settings.MOVIE_RECONCILIATION_INTERVAL_SECONDS),
            "kwargs": {"dry_run": False},
        }} if settings.MOVIE_RECONCILIATION_ENABLED else {}),
        "tmdb-catalogue-weekly-reconciliation": {
            "task": "tmdb.catalogue_reconciliation",
            "schedule": 21600,
        },
        "metadata-enrichment": {"task": "tmdb.metadata_enrichment", "schedule": 900},
        "trailer-backfill": {
            "task": "tmdb.trailer_backfill",
            "schedule": crontab(minute=15, hour=16),
            "kwargs": {"batch_size": 90, "continuous": True},
        },
        "imdb-id-recovery": {"task": "ratings.imdb_id_backfill", "schedule": 18000},
        "data-health": {"task": "operations.data_health", "schedule": 900},
        "content-safety": {
            "task": "content_safety.scan",
            "schedule": crontab(minute=15, hour=4),
            "kwargs": {"batch_size": 500, "continuous": True},
        },
        "image-health": {"task": "operations.image_health", "schedule": 21600},
        "image-recovery": {"task": "operations.image_recovery", "schedule": 3600},
        "release-status": {"task": "operations.release_status", "schedule": 86400},
        "ott-queue": {"task": "operations.ott_queue", "schedule": 21600},
        "ott-research": {"task": "operations.ott_research", "schedule": 1800},
        "ott-research-daily": {
            "task": "operations.ott_research_scheduled",
            "schedule": crontab(minute=0, hour=3),
            "kwargs": {"limit": 10, "run_key": "scheduled:ott_research_daily"},
        },
        "ott-research-weekly": {
            "task": "operations.ott_research_scheduled",
            "schedule": crontab(minute=0, hour=4, day_of_week="sun"),
            "kwargs": {"limit": 25, "run_key": "scheduled:ott_research_weekly"},
        },
        "ott-verification": {"task": "operations.ott_verification", "schedule": 86400},
        "ott-intelligence-daily": {"task": "operations.ott_intelligence_daily", "schedule": 86400},
        "ott-catalogue-audit": {
            "task": "operations.ott_catalogue_audit",
            "schedule": 3600,
            "kwargs": {"batch_size": 100},
        },
        "ott-intelligence-weekly": {"task": "operations.ott_intelligence_weekly", "schedule": 604800},
        "ott-web-research": {"task": "operations.ott_web_research", "schedule": 86400},
        "ott-gold-set-evaluation": {"task": "operations.ott_gold_set_evaluate", "schedule": 604800},
        "ottplay-source-sync": {"task": "sources.ottplay_sync", "schedule": 86400},
        "justwatch-source-refresh": {"task": "sources.justwatch_refresh", "schedule": 86400},
        "movie-request-maintenance": {"task": "operations.movie_requests", "schedule": 1800},
        "request-discord-recovery": {"task": "notifications.request_discord_recovery", "schedule": 300},
        "request-email-recovery": {"task": "notifications.request_email_recovery", "schedule": 300},
        "notifications": {"task": "operations.notifications", "schedule": 86400},
        "cleanup": {"task": "operations.cleanup", "schedule": 604800},
        **_imdb_rating_refresh_entry,
    },
)


@task_failure.connect
def notify_task_failure(sender=None, exception=None, **_):
    """Persist and fan out important worker failures without affecting task handling."""
    if getattr(sender, "name", "").startswith("series."):
        return  # Series failures/checkpoints are isolated, no movie notifications.
    if getattr(sender, "name", "") == "movies.missing_reconciliation" and _.get("kwargs", {}).get("dry_run", True):
        return
    from app.database.connection import SessionLocal
    from app.models.operations import OperationState
    from app.models.research import ResearchRun
    from app.services.notification_service import NotificationService
    from datetime import datetime, timezone
    db = SessionLocal()
    try:
        name = getattr(sender, "name", "unknown-task")
        state = db.query(OperationState).filter_by(name=name).first()
        if not state: state = OperationState(name=name); db.add(state)
        safe_error = sanitize_error(exception)
        state.last_failure_at = datetime.now(timezone.utc); state.last_error = safe_error
        task_args = _.get("args") or ()
        task_kwargs = _.get("kwargs") or {}
        run_id = (
            task_args[0]
            if name in {"research.movie", "research.eligible_queue"} and task_args
            else task_kwargs.get("research_run_id")
            if name == "movies.discovery_manual"
            else None
        )
        if run_id:
            run = db.query(ResearchRun).filter_by(run_id=str(run_id)).first()
            if run and run.status not in {"COMPLETE", "FAILED"}:
                run.status, run.result, run.active_key = "FAILED", "FAILED", None
                run.completed_at = datetime.now(timezone.utc)
                run.errors = [
                    *(run.errors or []),
                    {"step": "worker", "error": safe_error},
                ]
        db.commit()
        NotificationService(db).notify(f"Background job failed: {name}: {safe_error[:500]}", "high", f"task-failure:{name}", 60)
    finally:
        db.close()


@task_success.connect
def record_task_success(sender=None, **_):
    # Reconciliation records success only after its own failure/budget checks;
    # dry runs and lock/disabled returns must not masquerade as successful work.
    if getattr(sender, "name", "").startswith("series."):
        return
    if getattr(sender, "name", "") == "movies.missing_reconciliation":
        return
    from datetime import datetime, timezone
    from app.database.connection import SessionLocal
    from app.models.operations import OperationState
    db = SessionLocal()
    try:
        name = getattr(sender, "name", "unknown-task")
        state = db.query(OperationState).filter_by(name=name).first()
        if not state: state = OperationState(name=name); db.add(state)
        state.last_success_at = datetime.now(timezone.utc); state.last_error = None
        db.commit()
    finally:
        db.close()


# Registration is side-effect free; all series beat entries are absent by default.
from app.workers.series_tasks import series_schedule
celery_app.conf.beat_schedule.update(series_schedule())
celery_app.conf.task_routes = {**(celery_app.conf.task_routes or {}),
                              "series.refresh": {"queue": "series_ingestion"}}
