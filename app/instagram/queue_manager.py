"""Queue and State Management for Instagram Automated Posting."""

from __future__ import annotations

import json
import logging
import sqlite3
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    import psycopg
except ImportError:
    psycopg = None

from app.instagram.config import DB_PATH, AUDIT_LOG_PATH, SINGAPORE_TZ

logger = logging.getLogger(__name__)


class InstagramQueueManager:
    """Manages the local SQLite queue and tracks publication state."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Create tables if they don't exist."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS instagram_posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    movie_id INTEGER NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    language TEXT NOT NULL,
                    release_year TEXT,
                    genres TEXT,
                    platform TEXT,
                    status TEXT NOT NULL,
                    image_path TEXT,
                    public_image_url TEXT,
                    caption TEXT,
                    instagram_media_id TEXT,
                    instagram_container_id TEXT,
                    permalink TEXT,
                    error TEXT,
                    published_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS ix_ig_status ON instagram_posts(status);")
            conn.execute("CREATE INDEX IF NOT EXISTS ix_ig_movie_id ON instagram_posts(movie_id);")
            conn.commit()

    def seed_from_postgres(self, pg_conn_str: str) -> int:
        """Seed all historical published posts from PostgreSQL so zero duplicates are ever posted."""
        rows = []
        try:
            if psycopg is not None:
                with psycopg.connect(pg_conn_str) as pg_conn:
                    with pg_conn.cursor() as cur:
                        cur.execute("""
                            SELECT movie_id, platform, status, permalink, published_at, created_at
                            FROM instagram_posts
                            WHERE status = 'PUBLISHED'
                        """)
                        rows = cur.fetchall()
            else:
                # Docker exec fallback
                cmd = ["docker", "exec", "indian_ott_postgres", "psql", "-U", "ott_user", "-d", "ott_tracker",
                       "-t", "-A", "-F", "|", "-c",
                       "SELECT movie_id, COALESCE(platform, 'Coming Soon'), status, COALESCE(permalink, ''), COALESCE(published_at::text, ''), created_at::text FROM instagram_posts WHERE status = 'PUBLISHED'"]
                res = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if res.returncode == 0:
                    for line in res.stdout.splitlines():
                        parts = line.strip().split("|")
                        if len(parts) >= 6 and parts[0].isdigit():
                            rows.append((int(parts[0]), parts[1], parts[2], parts[3], None, None))
        except Exception as exc:
            logger.warning("Error reading from PostgreSQL (non-fatal): %s", exc)

        seeded = 0
        if rows:
            with self._get_connection() as conn:
                for r in rows:
                    mid = r[0]
                    platform = r[1]
                    permalink = r[3]
                    existing = conn.execute("SELECT movie_id FROM instagram_posts WHERE movie_id = ?", (mid,)).fetchone()
                    if not existing:
                        conn.execute("""
                            INSERT INTO instagram_posts (
                                movie_id, title, language, status, platform, permalink, created_at, updated_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            mid, f"Movie {mid}", "unknown", "PUBLISHED",
                            platform, permalink,
                            datetime.now(SINGAPORE_TZ).isoformat(),
                            datetime.now(SINGAPORE_TZ).isoformat(),
                        ))
                        seeded += 1
                conn.commit()
            if seeded > 0:
                logger.info("Seeded %d historical PUBLISHED posts from PostgreSQL into Instagram queue.", seeded)
        return seeded

    def get_published_movie_ids(self) -> set[int]:
        """Return set of all movie IDs that have been published."""
        with self._get_connection() as conn:
            rows = conn.execute("SELECT movie_id FROM instagram_posts WHERE status = 'PUBLISHED'").fetchall()
            return set(r["movie_id"] for r in rows)

    def get_all_queued_movie_ids(self) -> set[int]:
        """Return set of all movie IDs already tracked in queue.db."""
        with self._get_connection() as conn:
            rows = conn.execute("SELECT movie_id FROM instagram_posts").fetchall()
            return set(r["movie_id"] for r in rows)

    def get_today_published_count(self, sgt_date_str: str) -> int:
        """Return number of posts published today in SGT."""
        with self._get_connection() as conn:
            query = """
                SELECT count(*) FROM instagram_posts
                WHERE status = 'PUBLISHED'
                  AND (published_at LIKE ? OR updated_at LIKE ?)
            """
            prefix = f"{sgt_date_str}%"
            row = conn.execute(query, (prefix, prefix)).fetchone()
            return row[0] if row else 0

    def stage_post(
        self,
        movie_id: int,
        title: str,
        language: str,
        release_year: str,
        genres: list[str],
        platform: str | None,
        image_path: str,
        public_image_url: str,
        caption: str,
        status: str = "READY",
        error: str | None = None,
    ) -> None:
        """Stage or update a movie in the queue."""
        now_iso = datetime.now(SINGAPORE_TZ).isoformat()
        genres_json = json.dumps(genres)
        with self._get_connection() as conn:
            existing = conn.execute("SELECT id, status FROM instagram_posts WHERE movie_id = ?", (movie_id,)).fetchone()
            if existing:
                if existing["status"] == "PUBLISHED":
                    return  # Never overwrite published
                conn.execute("""
                    UPDATE instagram_posts
                    SET title = ?, language = ?, release_year = ?, genres = ?, platform = ?,
                        status = ?, image_path = ?, public_image_url = ?, caption = ?,
                        error = ?, updated_at = ?
                    WHERE movie_id = ?
                """, (title, language, str(release_year), genres_json, platform, status, image_path, public_image_url, caption, error, now_iso, movie_id))
            else:
                conn.execute("""
                    INSERT INTO instagram_posts (
                        movie_id, title, language, release_year, genres, platform,
                        status, image_path, public_image_url, caption, error, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (movie_id, title, language, str(release_year), genres_json, platform, status, image_path, public_image_url, caption, error, now_iso, now_iso))
            conn.commit()

    def get_ready_posts(self, limit: int | None = None) -> list[sqlite3.Row]:
        """Fetch staged READY posts in FIFO order."""
        query = "SELECT * FROM instagram_posts WHERE status = 'READY' ORDER BY id ASC"
        if limit:
            query += f" LIMIT {limit}"
        with self._get_connection() as conn:
            return conn.execute(query).fetchall()

    def mark_published(
        self,
        movie_id: int,
        media_id: str,
        container_id: str,
        permalink: str,
    ) -> None:
        """Mark post as PUBLISHED and record telemetry."""
        now_dt = datetime.now(SINGAPORE_TZ)
        now_iso = now_dt.isoformat()
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE instagram_posts
                SET status = 'PUBLISHED',
                    instagram_media_id = ?,
                    instagram_container_id = ?,
                    permalink = ?,
                    published_at = ?,
                    updated_at = ?
                WHERE movie_id = ?
            """, (media_id, container_id, permalink, now_iso, now_iso, movie_id))
            conn.commit()

        # Log audit entry
        try:
            entry = {
                "event": "INSTAGRAM_POST_PUBLISHED",
                "movie_id": movie_id,
                "instagram_media_id": media_id,
                "instagram_container_id": container_id,
                "permalink": permalink,
                "sgt_time": now_iso,
            }
            with open(AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as exc:
            logger.error("Failed to append to audit log: %s", exc)

    def mark_failed(self, movie_id: int, error_msg: str) -> None:
        """Mark post as FAILED."""
        now_iso = datetime.now(SINGAPORE_TZ).isoformat()
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE instagram_posts
                SET status = 'FAILED', error = ?, updated_at = ?
                WHERE movie_id = ?
            """, (error_msg, now_iso, movie_id))
            conn.commit()

    def mark_review(self, movie_id: int, reason: str) -> None:
        """Mark post as REVIEW."""
        now_iso = datetime.now(SINGAPORE_TZ).isoformat()
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE instagram_posts
                SET status = 'REVIEW', error = ?, updated_at = ?
                WHERE movie_id = ?
            """, (reason, now_iso, movie_id))
            conn.commit()
