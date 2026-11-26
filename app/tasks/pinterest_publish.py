import logging
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from app.workers.celery_app import celery_app
from app.database.connection import SessionLocal
from app.services.pinterest.publishing import create_pin_candidate, publish_pin
from app.models.pinterest import PinterestPin
from app.config.settings import settings

logger = logging.getLogger(__name__)

# Helper to get current time in Singapore (Asia/Singapore) timezone

def _now_sgt() -> datetime:
    return datetime.now(timezone.utc).astimezone(ZoneInfo(settings.SITE_TIMEZONE))

# Advisory lock IDs (arbitrary but consistent)
GENERATION_LOCK_ID = 1234567890
PUBLISHING_LOCK_ID = 1234567891

def _acquire_advisory_lock(db, lock_id: int) -> bool:
    """Attempt to acquire a session-level advisory lock. Returns True on success."""
    result = db.execute("SELECT pg_try_advisory_lock(:id)", {"id": lock_id})
    return result.scalar()

def _release_advisory_lock(db, lock_id: int) -> None:
    db.execute("SELECT pg_advisory_unlock(:id)", {"id": lock_id})

# Daily limit of pins per SGT day
DAILY_PIN_LIMIT = 15

@celery_app.task(name="pinterest.generate_daily_candidates", bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def generate_daily_pin_candidates(self):
    """Generate Pinterest pin candidates for movies added today.
    This respects the daily publishing limit and avoids duplicates.
    """
    db = SessionLocal()
    try:
        # Acquire advisory lock to prevent concurrent generation
        if not _acquire_advisory_lock(db, GENERATION_LOCK_ID):
            logger.info("Another worker holds generation lock; skipping this run.")
            return {"status": "lock_skipped"}
        # Count pins already published today (SGT) across movies and series
        from app.services.series_social import (
            get_shared_daily_social_allowance,
            create_series_pin_candidate,
            select_series_social_candidates,
        )
        allowance = get_shared_daily_social_allowance(db, platform="pinterest", daily_cap=DAILY_PIN_LIMIT)
        published_today = allowance["total_published_today"]
        remaining = allowance["remaining_allowance"]
        if remaining <= 0:
            logger.info("Daily Pinterest pin limit reached (%s). Skipping generation.", DAILY_PIN_LIMIT)
            return {"status": "limit_reached", "published_today": published_today}
        # Find movies added today (using created_at in UTC)
        utc_today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        from app.models.movie import Movie
        movies = (
            db.query(Movie)
            .filter(Movie.created_at >= utc_today_start)
            .all()
        )
        generated = 0
        for movie in movies:
            if published_today + generated >= DAILY_PIN_LIMIT:
                break
            pin = create_pin_candidate(movie, db)
            if pin:
                generated += 1

        # If remaining budget exists, generate series pin candidates
        remaining_budget = DAILY_PIN_LIMIT - (published_today + generated)
        if remaining_budget > 0:
            series_candidates = select_series_social_candidates(
                db, platform="pinterest", limit=remaining_budget, enforce_daily_cap=True
            )
            from app.models.tv_show import TVShow
            for sc in series_candidates:
                show = db.query(TVShow).filter_by(id=sc["show_id"]).first()
                if show:
                    s_pin = create_series_pin_candidate(show, db)
                    if s_pin:
                        generated += 1
                        if published_today + generated >= DAILY_PIN_LIMIT:
                            break

        db.commit()
        logger.info("Generated %s Pinterest pin candidates today (movies + series).", generated)
        return {"status": "generated", "created": generated}
    finally:
        _release_advisory_lock(db, GENERATION_LOCK_ID)
        db.close()

@celery_app.task(name="pinterest.publish_pending", bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def publish_pending_pins(self):
    """Publish pending Pinterest pins up to the daily limit.
    Pins with status READY_FOR_REVIEW are eligible.
    """
    db = SessionLocal()
    try:
        # Acquire advisory lock to prevent concurrent publishing
        if not _acquire_advisory_lock(db, PUBLISHING_LOCK_ID):
            logger.info("Another worker holds publishing lock; skipping this run.")
            return {"status": "lock_skipped"}
        from app.services.series_social import get_shared_daily_social_allowance
        allowance = get_shared_daily_social_allowance(db, platform="pinterest", daily_cap=DAILY_PIN_LIMIT)
        remaining = allowance["remaining_allowance"]
        if remaining <= 0:
            logger.info("Daily Pinterest pin limit already reached. No pins will be published.")
            return {"status": "limit_reached"}
        pins_to_publish = (
            db.query(PinterestPin)
            .filter(PinterestPin.status == "READY_FOR_REVIEW")
            .order_by(PinterestPin.created_at)
            .limit(remaining)
            .all()
        )
        published = 0
        for pin in pins_to_publish:
            success = publish_pin(pin, db)
            if success:
                published += 1
        db.commit()
        logger.info("Published %s Pinterest pins.", published)
        return {"status": "published", "count": published}
    finally:
        _release_advisory_lock(db, PUBLISHING_LOCK_ID)
        db.close()

# Register periodic tasks (Celery beat)
@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    # Run generation once every hour
    sender.add_periodic_task(
        3600.0,
        generate_daily_pin_candidates.s(),
        name="Generate daily Pinterest pin candidates",
    )
    # Run publishing every 15 minutes
    sender.add_periodic_task(
        900.0,
        publish_pending_pins.s(),
        name="Publish pending Pinterest pins",
    )

