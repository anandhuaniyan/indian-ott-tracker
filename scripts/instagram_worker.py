r"""Instagram Automation Master Worker & Publisher.

100 Movies/Day (Indian Movies First + Exact Pratap Template 1080x1350).
Guarantees:
- Strictly maximum 100 Instagram posts per SGT day (Asia/Singapore).
- Prioritize unposted Indian-language feature films first (hi, ml, ta, te, kn, mr, bn, pa, gu, or, as — newest first).
- Exact Pratap official-poster template: 1080 x 1350 px (4:5 portrait) via pure Pillow.
- Deduplication against all historical published posts.
- Randomized 60-to-90 second anti-spam pacing.
- Tracks active PID in media/instagram/instagram_worker.pid.
"""

from __future__ import annotations

import argparse
import atexit
import json
import logging
import os
import random
import re
import sys
import time
from datetime import datetime, date, timedelta
from pathlib import Path
import subprocess

try:
    import psycopg
except ImportError:
    psycopg = None

WORKTREE_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker-worktree")
sys.path.insert(0, str(WORKTREE_DIR))

from app.instagram.config import (
    DAILY_POST_CAP,
    DB_PATH,
    EXCLUDED_TITLES,
    INDIAN_LANGUAGES,
    MAX_DELAY_SECONDS,
    MEDIA_INSTAGRAM_DIR,
    MIN_DELAY_SECONDS,
    PID_FILE_PATH,
    SINGAPORE_TZ,
)
from app.instagram.poster import (
    LANGUAGE_DISPLAY_NAMES,
    build_instagram_caption,
    copy_poster_to_container,
    render_pratap_instagram_poster,
    sanitize_filename,
)
from app.instagram.publisher import InstagramPublisher
from app.instagram.queue_manager import InstagramQueueManager
from app.mock_pinterest.official_poster import download_official_poster

PG_CONN_STR = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@127.0.0.1:5433/ott_tracker"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(WORKTREE_DIR / "media" / "instagram" / "logs" / "worker.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("instagram_worker")


def acquire_pid_lock() -> bool:
    """Acquire single-instance PID lock."""
    PID_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if PID_FILE_PATH.exists():
        try:
            pid_data = json.loads(PID_FILE_PATH.read_text(encoding="utf-8"))
            old_pid = pid_data.get("pid")
            import psutil
            if old_pid and psutil.pid_exists(old_pid):
                try:
                    proc = psutil.Process(old_pid)
                    cmdline = " ".join(proc.cmdline())
                    if "instagram_worker" in cmdline:
                        logger.error("Another instance of instagram_worker is already running (PID: %d)", old_pid)
                        return False
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
        except Exception:
            pass

    payload = {
        "pid": os.getpid(),
        "acquired_at": datetime.now(SINGAPORE_TZ).isoformat(),
        "script": "instagram_worker.py",
    }
    PID_FILE_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    atexit.register(release_pid_lock)
    return True


def release_pid_lock():
    """Remove PID file on clean exit."""
    try:
        if PID_FILE_PATH.exists():
            PID_FILE_PATH.unlink()
    except Exception:
        pass


def is_feature_film(title: str) -> bool:
    """Filter out TV series and blacklisted titles."""
    t_lower = (title or "").lower().strip()
    for excl in EXCLUDED_TITLES:
        if excl in t_lower:
            return False
    # Common series indicators
    series_indicators = ["season ", "s01", "s02", "episode ", "series", "part 1 & 2"]
    for ind in series_indicators:
        if ind in t_lower:
            return False
    return True


def stage_candidates(qm: InstagramQueueManager, target_count: int = 120) -> int:
    """Fetch unposted Indian-language movies (newest first) and stage 1080x1350 posters."""
    logger.info("=" * 80)
    logger.info("STAGE CANDIDATES: Fetching unposted Indian feature films from PostgreSQL...")
    logger.info("=" * 80)

    # Load all already published and queued movie IDs
    queued_ids = qm.get_all_queued_movie_ids()
    logger.info("Already queued/published movie count: %d", len(queued_ids))

    candidates_raw = []
    with psycopg.connect(PG_CONN_STR) as pg_conn:
        with pg_conn.cursor() as cur:
            # 1. Fetch Indian-language movies newest first
            query = """
                SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
                       m.poster_path, m.created_at
                FROM movies m
                WHERE m.original_language = ANY(%s)
                  AND m.poster_path IS NOT NULL
                  AND m.adult = false
                ORDER BY COALESCE(m.theatrical_release_date, m.release_date, m.created_at::date) DESC, m.id DESC
                LIMIT 500
            """
            cur.execute(query, (INDIAN_LANGUAGES,))
            candidates_raw.extend(cur.fetchall())

            # 2. If needed, backfill with international languages
            if len(candidates_raw) < target_count:
                logger.info("Backfilling with international movies...")
                intl_query = """
                    SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
                           m.poster_path, m.created_at
                    FROM movies m
                    WHERE NOT (m.original_language = ANY(%s))
                      AND m.poster_path IS NOT NULL
                      AND m.adult = false
                    ORDER BY COALESCE(m.theatrical_release_date, m.release_date, m.created_at::date) DESC, m.id DESC
                    LIMIT 300
                """
                cur.execute(intl_query, (INDIAN_LANGUAGES,))
                candidates_raw.extend(cur.fetchall())

            # Load genres and OTT availability
            staged_count = 0
            for row in candidates_raw:
                if staged_count >= target_count:
                    break

                mid, title, lang_code, rel_date, theat_date, poster_path, created_at = row
                if mid in queued_ids:
                    continue

                if not is_feature_film(title):
                    logger.debug("Skipping non-feature film: %s (ID: %d)", title, mid)
                    continue

                # Fetch genres
                cur.execute("""
                    SELECT g.name FROM movie_genres mg
                    JOIN genres g ON mg.genre_id = g.id
                    WHERE mg.movie_id = %s
                """, (mid,))
                genres = [r[0] for r in cur.fetchall()]

                # Fetch platform if any
                cur.execute("""
                    SELECT provider FROM ott_availability
                    WHERE movie_id = %s
                    ORDER BY ott_release_date DESC NULLS LAST
                    LIMIT 1
                """, (mid,))
                ott_row = cur.fetchone()
                platform = ott_row[0] if ott_row else None

                # Release year
                date_val = theat_date or rel_date or (created_at.date() if created_at else date.today())
                year = date_val.year if hasattr(date_val, "year") else str(date_val)[:4]
                lang_display = LANGUAGE_DISPLAY_NAMES.get(lang_code, lang_code.upper())

                # Download official poster
                logger.info("[%d] Processing '%s' (ID %d, %s %s)...", staged_count + 1, title, mid, lang_display, year)
                source_img, source_info = download_official_poster(poster_path, mid)
                if not source_img:
                    logger.warning("No official poster found for ID %d ('%s'). Marking REVIEW.", mid, title)
                    qm.stage_post(
                        movie_id=mid,
                        title=title,
                        language=lang_display,
                        release_year=str(year),
                        genres=genres,
                        platform=platform,
                        image_path="",
                        public_image_url="",
                        caption="",
                        status="REVIEW",
                        error=source_info,
                    )
                    queued_ids.add(mid)
                    continue

                # Render 1080x1350 Pratap poster
                slug = sanitize_filename(title)
                filename = f"{mid}_{slug}_instagram.jpg"
                local_path = MEDIA_INSTAGRAM_DIR / filename
                render_pratap_instagram_poster(
                    source_img=source_img,
                    output_path=local_path,
                    language=lang_display,
                    year=year,
                    genres=genres,
                    platform=platform,
                    target_w=1080,
                    target_h=1350,
                )

                # Copy to container volume
                copy_poster_to_container(local_path)
                public_url = f"https://otttracker.in/media/instagram/{filename}"

                # Build caption
                caption = build_instagram_caption(
                    movie_id=mid,
                    title=title,
                    year=year,
                    language=lang_display,
                    genres=genres,
                    platform=platform,
                    theatrical_date=str(theat_date or rel_date or ""),
                )

                # Stage in queue
                qm.stage_post(
                    movie_id=mid,
                    title=title,
                    language=lang_display,
                    release_year=str(year),
                    genres=genres,
                    platform=platform,
                    image_path=str(local_path),
                    public_image_url=public_url,
                    caption=caption,
                    status="READY",
                )
                queued_ids.add(mid)
                staged_count += 1
                logger.info("  ✓ Staged as READY: %s -> %s", filename, public_url)

    logger.info("Successfully staged %d new READY posts in queue.", staged_count)
    return staged_count


def publish_one_post(qm: InstagramQueueManager, pub: InstagramPublisher, row: Any) -> dict[str, str]:
    """Publish a single READY post to Instagram."""
    mid = row["movie_id"]
    title = row["title"]
    public_url = row["public_image_url"]
    caption = row["caption"]

    logger.info("Publishing '%s' (ID %d) to Instagram...", title, mid)
    result = pub.publish_image(image_url=public_url, caption=caption)

    # Mark published in SQLite queue
    qm.mark_published(
        movie_id=mid,
        media_id=result["instagram_media_id"],
        container_id=result["instagram_container_id"],
        permalink=result["permalink"],
    )

    # Also sync into PostgreSQL instagram_posts table
    try:
        plat = row["platform"] or "Coming Soon"
        m_id = result["instagram_media_id"]
        c_id = result["instagram_container_id"]
        p_link = result["permalink"]
        if psycopg is not None:
            with psycopg.connect(PG_CONN_STR) as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO instagram_posts (
                            movie_id, platform, status, instagram_media_id,
                            instagram_container_id, permalink, published_at, updated_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
                        ON CONFLICT (movie_id, platform, ott_release_date) DO UPDATE
                        SET status = 'PUBLISHED',
                            instagram_media_id = EXCLUDED.instagram_media_id,
                            instagram_container_id = EXCLUDED.instagram_container_id,
                            permalink = EXCLUDED.permalink,
                            published_at = NOW(),
                            updated_at = NOW()
                    """, (mid, plat, "PUBLISHED", m_id, c_id, p_link))
                pg_conn.commit()
        else:
            # Fallback to docker exec psql
            sql = f"""
                INSERT INTO instagram_posts (
                    movie_id, platform, status, instagram_media_id,
                    instagram_container_id, permalink, published_at, updated_at
                ) VALUES ({mid}, '{plat}', 'PUBLISHED', '{m_id}', '{c_id}', '{p_link}', NOW(), NOW())
                ON CONFLICT (movie_id, platform, ott_release_date) DO UPDATE
                SET status = 'PUBLISHED',
                    instagram_media_id = EXCLUDED.instagram_media_id,
                    instagram_container_id = EXCLUDED.instagram_container_id,
                    permalink = EXCLUDED.permalink,
                    published_at = NOW(),
                    updated_at = NOW();
            """
            subprocess.run(
                ["docker", "exec", "indian_ott_postgres", "psql", "-U", "ott_user", "-d", "ott_tracker", "-c", sql],
                capture_output=True, text=True, check=False,
            )
    except Exception as exc:
        logger.warning("Could not sync published post to PostgreSQL (non-fatal): %s", exc)

    return result


def run_worker(daemon: bool = True):
    """Run the master publishing loop with SGT daily cap and safe pacing."""
    if not acquire_pid_lock():
        sys.exit(1)

    logger.info("=" * 80)
    logger.info("STARTING INSTAGRAM AUTOMATION WORKER")
    logger.info("PID: %d | Timezone: SGT (UTC+8)", os.getpid())
    logger.info("Daily Cap: %d posts/day | Pacing: %d-%ds delay", DAILY_POST_CAP, MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
    logger.info("=" * 80)

    qm = InstagramQueueManager()
    pub = InstagramPublisher()

    # Seed historical records from PostgreSQL
    qm.seed_from_postgres(PG_CONN_STR)

    while True:
        now_sgt = datetime.now(SINGAPORE_TZ)
        today_str = now_sgt.strftime("%Y-%m-%d")
        published_today = qm.get_today_published_count(today_str)

        logger.info("[SGT %s] Published today: %d / %d", now_sgt.strftime("%Y-%m-%d %H:%M:%S"), published_today, DAILY_POST_CAP)

        if published_today >= DAILY_POST_CAP:
            if not daemon:
                logger.info("Daily cap of %d reached. Exiting one-shot mode.", DAILY_POST_CAP)
                break
            # Calculate target wake time: next day at 00:05:00 SGT
            tomorrow = now_sgt.date() + timedelta(days=1)
            next_wake = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 5, 0, tzinfo=SINGAPORE_TZ)
            logger.info("Daily cap of %d reached! Sleeping until next SGT day (%s)...", DAILY_POST_CAP, next_wake.strftime("%Y-%m-%d %H:%M:%S"))
            while datetime.now(SINGAPORE_TZ) < next_wake:
                time.sleep(60)
            continue

        # Check ready candidates
        ready_posts = qm.get_ready_posts(limit=20)
        if not ready_posts:
            logger.info("No READY posts in queue. Staging new batch of Indian candidates...")
            try:
                staged = stage_candidates(qm, target_count=max(25, DAILY_POST_CAP - published_today))
            except Exception as exc:
                logger.exception("Error during stage_candidates: %s", exc)
                staged = 0

            if staged == 0:
                logger.warning("No new candidates available to stage. Sleeping 1 hour...")
                time.sleep(3600)
                continue
            ready_posts = qm.get_ready_posts(limit=20)
            if not ready_posts:
                logger.warning("No READY posts available after staging. Sleeping 10 minutes...")
                time.sleep(600)
                continue

        # Publish next post
        next_post = ready_posts[0]
        try:
            res = publish_one_post(qm, pub, next_post)
            published_today += 1
            logger.info("✓ [%d/%d Today] Live URL: %s", published_today, DAILY_POST_CAP, res["permalink"])
        except Exception as exc:
            logger.error("Failed to publish movie ID %d: %s", next_post["movie_id"], exc)
            qm.mark_failed(next_post["movie_id"], str(exc))

        if not daemon and published_today >= DAILY_POST_CAP:
            break

        if published_today < DAILY_POST_CAP:
            # Anti-spam jitter delay between successive posts
            delay = random.randint(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS)
            logger.info("Anti-spam jitter delay: sleeping %d seconds...", delay)
            time.sleep(delay)


def main():
    parser = argparse.ArgumentParser(description="Instagram Automated Posting Service")
    parser.add_argument("--daemon", action="store_true", default=True, help="Run continuously as background daemon")
    parser.add_argument("--oneshot", action="store_true", help="Post available batch and exit")
    parser.add_argument("--stage-only", action="store_true", help="Only discover and stage candidates without posting")
    parser.add_argument("--stage-count", type=int, default=105, help="Number of candidates to stage")
    args = parser.parse_args()

    if args.stage_only:
        qm = InstagramQueueManager()
        qm.seed_from_postgres(PG_CONN_STR)
        stage_candidates(qm, target_count=args.stage_count)
        return

    daemon_mode = not args.oneshot
    run_worker(daemon=daemon_mode)


if __name__ == "__main__":
    main()
