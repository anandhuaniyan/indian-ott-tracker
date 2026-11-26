"""SQLite durable local queue and state storage for mock Pinterest automation."""

from __future__ import annotations

import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Generator

from app.mock_pinterest.config import SINGAPORE_TZ
from app.mock_pinterest.models import (
    MockPin,
    PinStatus,
    PinType,
    PublicationRecord,
)

logger = logging.getLogger(__name__)


def _dt_to_iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


def _iso_to_dt(iso_str: str | None) -> datetime | None:
    if not iso_str:
        return None
    try:
        return datetime.fromisoformat(iso_str)
    except Exception:
        return None


class MockPinterestStorage:
    """SQLite durable local queue, state, and concurrency protection storage."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Create a connection with WAL mode and row factory."""
        conn = sqlite3.connect(
            str(self.db_path),
            timeout=15.0,
            isolation_level=None,  # Autocommit mode: explicit transactions
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @contextmanager
    def transaction(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager executing inside an IMMEDIATE transaction."""
        conn = self.get_connection()
        try:
            conn.execute("BEGIN IMMEDIATE;")
            yield conn
            conn.execute("COMMIT;")
        except Exception:
            try:
                conn.execute("ROLLBACK;")
            except Exception:
                pass
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        """Initialize tables and indexes."""
        with self.transaction() as conn:
            # 1. Pins Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS pins (
                    pin_id TEXT PRIMARY KEY,
                    movie_id INTEGER NOT NULL,
                    movie_title TEXT NOT NULL,
                    pin_type TEXT NOT NULL,
                    template TEXT NOT NULL,
                    platform TEXT,
                    pin_title TEXT NOT NULL,
                    pin_description TEXT NOT NULL,
                    destination_url TEXT NOT NULL,
                    image_path TEXT,
                    image_width INTEGER NOT NULL DEFAULT 1000,
                    image_height INTEGER NOT NULL DEFAULT 1500,
                    status TEXT NOT NULL DEFAULT 'PENDING',
                    board_id TEXT NOT NULL,
                    pinterest_pin_id TEXT,
                    pinterest_pin_url TEXT,
                    created_at TEXT NOT NULL,
                    generated_at TEXT,
                    published_at TEXT,
                    retry_count INTEGER NOT NULL DEFAULT 0,
                    last_error TEXT,
                    lease_id TEXT,
                    lease_expires_at TEXT,
                    is_uncertain INTEGER NOT NULL DEFAULT 0,
                    idempotency_key TEXT UNIQUE NOT NULL
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_pins_status ON pins(status);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_pins_created_at ON pins(created_at);")

            # 2. Duplicate Keys Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS duplicate_keys (
                    idempotency_key TEXT PRIMARY KEY,
                    pin_id TEXT NOT NULL,
                    destination_url TEXT UNIQUE,
                    created_at TEXT NOT NULL
                );
            """)

            # 3. Publication History Table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS publication_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pin_id TEXT NOT NULL,
                    movie_id INTEGER NOT NULL,
                    movie_title TEXT NOT NULL,
                    published_at_utc TEXT NOT NULL,
                    published_at_sgt TEXT NOT NULL,
                    sgt_date TEXT NOT NULL,
                    sgt_hour INTEGER NOT NULL,
                    slot_hour INTEGER NOT NULL,
                    pinterest_pin_id TEXT NOT NULL,
                    UNIQUE(sgt_date, slot_hour)
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_pub_history_date ON publication_history(sgt_date);")

            # 4. Distributed Locks Table (e.g. Single active generation batch)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS locks (
                    lock_name TEXT PRIMARY KEY,
                    holder_id TEXT NOT NULL,
                    acquired_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                );
            """)

            # 5. Metadata/Scheduler State
            conn.execute("""
                CREATE TABLE IF NOT EXISTS state (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
            """)

    # ── Duplicate Prevention ──────────────────────────────────────────────────

    def make_idempotency_key(self, movie_id: int, pin_type: Any, platform: str | None) -> str:
        """Generate normalized compound key."""
        type_val = pin_type.value if hasattr(pin_type, "value") else str(pin_type)
        norm_type = str(type_val).replace("PinType.", "").strip().upper()
        norm_plat = platform.strip().lower() if platform else "none"
        return f"{movie_id}:{norm_type}:{norm_plat}"

    def is_duplicate(
        self,
        movie_id: int,
        pin_type: Any,
        platform: str | None,
        destination_url: str | None = None,
    ) -> bool:
        """Check whether a pin candidate is already recorded in SQLite."""
        key = self.make_idempotency_key(movie_id, pin_type, platform)
        conn = self.get_connection()
        try:
            cur = conn.execute("SELECT 1 FROM duplicate_keys WHERE idempotency_key = ?;", (key,))
            if cur.fetchone():
                return True
            if destination_url:
                cur = conn.execute("SELECT 1 FROM duplicate_keys WHERE destination_url = ?;", (destination_url,))
                if cur.fetchone():
                    return True
            return False
        finally:
            conn.close()

    def register_duplicate(self, pin: MockPin) -> bool:
        """Register duplicate key for a pin inside SQLite."""
        key = self.make_idempotency_key(pin.movie_id, pin.pin_type, pin.platform)
        with self.transaction() as conn:
            cur = conn.execute("SELECT 1 FROM duplicate_keys WHERE idempotency_key = ?;", (key,))
            if cur.fetchone():
                return False
            now_iso = _dt_to_iso(datetime.now(timezone.utc))
            conn.execute(
                "INSERT INTO duplicate_keys (idempotency_key, pin_id, destination_url, created_at) VALUES (?, ?, ?, ?);",
                (key, pin.pin_id, pin.destination_url, now_iso),
            )
            return True

    # ── Pin Management & Queue Operations ────────────────────────────────────

    def _row_to_pin(self, row: sqlite3.Row) -> MockPin:
        """Convert SQLite row to MockPin object."""
        return MockPin(
            pin_id=row["pin_id"],
            movie_id=row["movie_id"],
            movie_title=row["movie_title"],
            pin_type=PinType(row["pin_type"]) if row["pin_type"] in PinType._value2member_map_ else row["pin_type"],
            template=row["template"],
            platform=row["platform"],
            pin_title=row["pin_title"],
            pin_description=row["pin_description"],
            destination_url=row["destination_url"],
            image_path=row["image_path"],
            image_width=row["image_width"],
            image_height=row["image_height"],
            status=PinStatus(row["status"]) if row["status"] in PinStatus._value2member_map_ else row["status"],
            board_id=row["board_id"],
            pinterest_pin_id=row["pinterest_pin_id"],
            pinterest_pin_url=row["pinterest_pin_url"],
            created_at=_iso_to_dt(row["created_at"]) or datetime.now(timezone.utc),
            generated_at=_iso_to_dt(row["generated_at"]),
            published_at=_iso_to_dt(row["published_at"]),
            retry_count=row["retry_count"],
            last_error=row["last_error"],
            lease_id=row["lease_id"],
            lease_expires_at=_iso_to_dt(row["lease_expires_at"]),
            is_uncertain=bool(row["is_uncertain"]),
        )

    def save_pin(self, pin: MockPin) -> None:
        """Insert or replace a pin record in SQLite."""
        key = self.make_idempotency_key(pin.movie_id, pin.pin_type, pin.platform)
        pin_type_str = pin.pin_type.value if hasattr(pin.pin_type, "value") else str(pin.pin_type)
        status_str = pin.status.value if hasattr(pin.status, "value") else str(pin.status)

        with self.transaction() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO pins (
                    pin_id, movie_id, movie_title, pin_type, template, platform,
                    pin_title, pin_description, destination_url, image_path,
                    image_width, image_height, status, board_id, pinterest_pin_id,
                    pinterest_pin_url, created_at, generated_at, published_at,
                    retry_count, last_error, lease_id, lease_expires_at, is_uncertain,
                    idempotency_key
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                pin.pin_id, pin.movie_id, pin.movie_title, pin_type_str, pin.template, pin.platform,
                pin.pin_title, pin.pin_description, pin.destination_url, pin.image_path,
                pin.image_width, pin.image_height, status_str, pin.board_id, pin.pinterest_pin_id,
                pin.pinterest_pin_url, _dt_to_iso(pin.created_at), _dt_to_iso(pin.generated_at),
                _dt_to_iso(pin.published_at), pin.retry_count, pin.last_error, pin.lease_id,
                _dt_to_iso(pin.lease_expires_at), int(pin.is_uncertain), key
            ))
            # Also register duplicate key
            now_iso = _dt_to_iso(datetime.now(timezone.utc))
            conn.execute("""
                INSERT OR IGNORE INTO duplicate_keys (idempotency_key, pin_id, destination_url, created_at)
                VALUES (?, ?, ?, ?);
            """, (key, pin.pin_id, pin.destination_url, now_iso))

    def save_pins_batch(self, pins: list[MockPin]) -> int:
        """Insert a batch of pins within a single transaction."""
        saved = 0
        with self.transaction() as conn:
            for pin in pins:
                key = self.make_idempotency_key(pin.movie_id, pin.pin_type, pin.platform)
                pin_type_str = pin.pin_type.value if hasattr(pin.pin_type, "value") else str(pin.pin_type)
                status_str = pin.status.value if hasattr(pin.status, "value") else str(pin.status)
                conn.execute("""
                    INSERT OR REPLACE INTO pins (
                        pin_id, movie_id, movie_title, pin_type, template, platform,
                        pin_title, pin_description, destination_url, image_path,
                        image_width, image_height, status, board_id, pinterest_pin_id,
                        pinterest_pin_url, created_at, generated_at, published_at,
                        retry_count, last_error, lease_id, lease_expires_at, is_uncertain,
                        idempotency_key
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """, (
                    pin.pin_id, pin.movie_id, pin.movie_title, pin_type_str, pin.template, pin.platform,
                    pin.pin_title, pin.pin_description, pin.destination_url, pin.image_path,
                    pin.image_width, pin.image_height, status_str, pin.board_id, pin.pinterest_pin_id,
                    pin.pinterest_pin_url, _dt_to_iso(pin.created_at), _dt_to_iso(pin.generated_at),
                    _dt_to_iso(pin.published_at), pin.retry_count, pin.last_error, pin.lease_id,
                    _dt_to_iso(pin.lease_expires_at), int(pin.is_uncertain), key
                ))
                now_iso = _dt_to_iso(datetime.now(timezone.utc))
                conn.execute("""
                    INSERT OR IGNORE INTO duplicate_keys (idempotency_key, pin_id, destination_url, created_at)
                    VALUES (?, ?, ?, ?);
                """, (key, pin.pin_id, pin.destination_url, now_iso))
                saved += 1
        return saved

    def get_pin(self, pin_id: str) -> MockPin | None:
        """Fetch a single pin by its ID."""
        conn = self.get_connection()
        try:
            cur = conn.execute("SELECT * FROM pins WHERE pin_id = ?;", (pin_id,))
            row = cur.fetchone()
            return self._row_to_pin(row) if row else None
        finally:
            conn.close()

    def count_by_status(self, status: PinStatus | str) -> int:
        """Count pins matching a status."""
        status_str = status.value if hasattr(status, "value") else str(status)
        conn = self.get_connection()
        try:
            cur = conn.execute("SELECT COUNT(*) FROM pins WHERE status = ?;", (status_str,))
            return cur.fetchone()[0]
        finally:
            conn.close()

    def get_pins_by_status(self, status: PinStatus | str, limit: int = 100) -> list[MockPin]:
        """Fetch pins by status ordered by created_at."""
        status_str = status.value if hasattr(status, "value") else str(status)
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT * FROM pins WHERE status = ? ORDER BY created_at ASC LIMIT ?;",
                (status_str, limit),
            )
            return [self._row_to_pin(r) for r in cur.fetchall()]
        finally:
            conn.close()

    # ── Concurrency: Atomic Pin Claiming with Leases ─────────────────────────

    def claim_next_ready_pin(
        self,
        worker_id: str,
        lease_duration_seconds: float = 30.0,
    ) -> MockPin | None:
        """Atomically claim the next READY pin with an exclusive worker lease.
        
        Uses an IMMEDIATE transaction to prevent any race condition or duplicate claiming.
        """
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(seconds=lease_duration_seconds)
        now_iso = _dt_to_iso(now)
        expires_iso = _dt_to_iso(expires_at)

        with self.transaction() as conn:
            # Find the oldest READY pin
            cur = conn.execute("""
                SELECT * FROM pins
                WHERE status = 'READY'
                ORDER BY created_at ASC
                LIMIT 1;
            """)
            row = cur.fetchone()
            if not row:
                return None

            pin_id = row["pin_id"]

            # Atomically update to PUBLISHING with worker lease
            conn.execute("""
                UPDATE pins
                SET status = 'PUBLISHING',
                    lease_id = ?,
                    lease_expires_at = ?
                WHERE pin_id = ? AND status = 'READY';
            """, (worker_id, expires_iso, pin_id))

            # Fetch updated row
            cur = conn.execute("SELECT * FROM pins WHERE pin_id = ?;", (pin_id,))
            updated_row = cur.fetchone()
            return self._row_to_pin(updated_row) if updated_row else None

    def finalize_publication_success(
        self,
        pin_id: str,
        worker_id: str,
        pinterest_pin_id: str,
        pinterest_pin_url: str,
        pub_utc: datetime,
        pub_sgt: datetime,
        sgt_date: str,
        sgt_hour: int,
        slot_hour: int,
    ) -> bool:
        """Atomically finalize successful publication and record audit entry."""
        with self.transaction() as conn:
            cur = conn.execute("""
                UPDATE pins
                SET status = 'PUBLISHED',
                    pinterest_pin_id = ?,
                    pinterest_pin_url = ?,
                    published_at = ?,
                    lease_id = NULL,
                    lease_expires_at = NULL,
                    last_error = NULL
                WHERE pin_id = ? AND status = 'PUBLISHING';
            """, (pinterest_pin_id, pinterest_pin_url, _dt_to_iso(pub_utc), pin_id))

            if cur.rowcount == 0:
                logger.error("Failed to finalize publication: pin %s was not in PUBLISHING", pin_id)
                return False

            # Fetch movie details for audit log
            cur = conn.execute("SELECT movie_id, movie_title FROM pins WHERE pin_id = ?;", (pin_id,))
            p_row = cur.fetchone()
            m_id = p_row["movie_id"] if p_row else 0
            m_title = p_row["movie_title"] if p_row else ""

            # Record in publication_history
            conn.execute("""
                INSERT OR REPLACE INTO publication_history (
                    pin_id, movie_id, movie_title, published_at_utc, published_at_sgt,
                    sgt_date, sgt_hour, slot_hour, pinterest_pin_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                pin_id, m_id, m_title, _dt_to_iso(pub_utc), _dt_to_iso(pub_sgt),
                sgt_date, sgt_hour, slot_hour, pinterest_pin_id
            ))
            return True

    def finalize_publication_failure(
        self,
        pin_id: str,
        worker_id: str,
        error_message: str,
        is_uncertain: bool = False,
    ) -> bool:
        """Finalize publication failure.
        
        If is_uncertain is True (e.g. timeout during API call, mid-flight crash):
        Transitions to UNCERTAIN state to PREVENT DUPLICATE REPUBLISHING.
        """
        new_status = "UNCERTAIN" if is_uncertain else "FAILED"
        with self.transaction() as conn:
            conn.execute("""
                UPDATE pins
                SET status = ?,
                    retry_count = retry_count + 1,
                    last_error = ?,
                    is_uncertain = ?,
                    lease_id = NULL,
                    lease_expires_at = NULL
                WHERE pin_id = ?;
            """, (new_status, error_message, int(is_uncertain), pin_id))
            return True

    # ── Crash Recovery: Worker Lease Recovery ────────────────────────────────

    def recover_expired_leases(self, now_utc: datetime | None = None) -> list[str]:
        """Recover pins stuck in PUBLISHING after process crash / timeout.
        
        CRITICAL CONSTRAINT: Do not automatically retry an uncertain publication
        if doing so could create a duplicate.
        Pins with expired publishing leases are marked UNCERTAIN and NOT retried!
        """
        now = now_utc or datetime.now(timezone.utc)
        now_iso = _dt_to_iso(now)
        recovered_pin_ids: list[str] = []

        with self.transaction() as conn:
            cur = conn.execute("""
                SELECT pin_id FROM pins
                WHERE status = 'PUBLISHING' AND lease_expires_at <= ?;
            """, (now_iso,))
            rows = cur.fetchall()

            for r in rows:
                p_id = r["pin_id"]
                conn.execute("""
                    UPDATE pins
                    SET status = 'UNCERTAIN',
                        is_uncertain = 1,
                        lease_id = NULL,
                        lease_expires_at = NULL,
                        last_error = 'Worker lease expired; publication state uncertain after crash. Not retried to prevent duplicate pins.'
                    WHERE pin_id = ?;
                """, (p_id,))
                recovered_pin_ids.append(p_id)
                logger.warning("Recovered crashed publishing pin %s -> UNCERTAIN (duplicate protection)", p_id)

        return recovered_pin_ids

    # ── Concurrency: Distributed Locks (Single Active Image Generation Batch) ─

    def acquire_lock(self, lock_name: str, holder_id: str, timeout_seconds: float = 60.0) -> bool:
        """Acquire a named lock. Returns True if successfully acquired."""
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(seconds=timeout_seconds)
        now_iso = _dt_to_iso(now)
        expires_iso = _dt_to_iso(expires_at)

        with self.transaction() as conn:
            # Purge expired lock if exists
            conn.execute("DELETE FROM locks WHERE lock_name = ? AND expires_at <= ?;", (lock_name, now_iso))

            # Attempt insert
            try:
                conn.execute("""
                    INSERT INTO locks (lock_name, holder_id, acquired_at, expires_at)
                    VALUES (?, ?, ?, ?);
                """, (lock_name, holder_id, now_iso, expires_iso))
                return True
            except sqlite3.IntegrityError:
                return False

    def release_lock(self, lock_name: str, holder_id: str) -> bool:
        """Release a named lock held by holder_id."""
        with self.transaction() as conn:
            cur = conn.execute("DELETE FROM locks WHERE lock_name = ? AND holder_id = ?;", (lock_name, holder_id))
            return cur.rowcount > 0

    # ── Persistent Scheduling State & History ────────────────────────────────

    def get_daily_publication_count(self, sgt_date_str: str) -> int:
        """Get count of successful publications for a given Singapore date from SQLite."""
        conn = self.get_connection()
        try:
            cur = conn.execute("SELECT COUNT(*) FROM publication_history WHERE sgt_date = ?;", (sgt_date_str,))
            return cur.fetchone()[0]
        finally:
            conn.close()

    def get_slot_publication_count(self, sgt_date_str: str, slot_hour: int) -> int:
        """Get the count of successful publications in a 2-hour slot for an SGT date."""
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "SELECT COUNT(*) FROM publication_history WHERE sgt_date = ? AND slot_hour = ?;",
                (sgt_date_str, slot_hour),
            )
            return cur.fetchone()[0]
        finally:
            conn.close()

    def is_slot_published(self, sgt_date_str: str, slot_hour: int, max_per_slot: int = 20) -> bool:
        """Check if a 2-hour slot has reached its maximum publication capacity for an SGT date."""
        return self.get_slot_publication_count(sgt_date_str, slot_hour) >= max_per_slot

    def get_last_publication_sgt(self) -> datetime | None:
        """Fetch the most recent successful publication timestamp in SGT."""
        conn = self.get_connection()
        try:
            cur = conn.execute("""
                SELECT published_at_sgt FROM publication_history
                ORDER BY published_at_utc DESC
                LIMIT 1;
            """)
            row = cur.fetchone()
            if row and row["published_at_sgt"]:
                return _iso_to_dt(row["published_at_sgt"])
            return None
        finally:
            conn.close()

    def get_all_publication_records(self) -> list[PublicationRecord]:
        """Fetch all historical publication records."""
        conn = self.get_connection()
        try:
            cur = conn.execute("SELECT * FROM publication_history ORDER BY published_at_utc ASC;")
            records = []
            for r in cur.fetchall():
                records.append(PublicationRecord(
                    pin_id=r["pin_id"],
                    movie_id=r["movie_id"],
                    movie_title=r["movie_title"],
                    published_at_utc=_iso_to_dt(r["published_at_utc"]) or datetime.now(timezone.utc),
                    published_at_sgt=_iso_to_dt(r["published_at_sgt"]) or datetime.now(SINGAPORE_TZ),
                    sgt_date=r["sgt_date"],
                    sgt_hour=r["sgt_hour"],
                    slot_hour=r["slot_hour"],
                    pinterest_pin_id=r["pinterest_pin_id"],
                ))
            return records
        finally:
            conn.close()

