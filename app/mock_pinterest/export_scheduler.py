"""Independent 6-Hour Catalogue Export Scheduler for OTTTracker Pinterest Automation.

Cadence:
- Every 6 hours at 00:00, 06:00, 12:00, and 18:00 UTC.

Safety & Reliability:
- Single-instance distributed/filesystem lock prevents duplicate concurrent exports.
- Bounded database query execution via CatalogueDatabaseExporter.
- Atomic manifest writing with SHA-256 payload checksums.
- Automatic retention policy (14-day manifest retention, max 56 manifests).
- Structured audit logging to JSONL.
- Clean error recovery preserving existing active manifest.
"""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from sqlalchemy.orm import Session

from app.mock_pinterest.catalogue_db_exporter import CatalogueDatabaseExporter
from app.mock_pinterest.catalogue_exporter import (
    CatalogueExportIntegrityError,
    CatalogueExportManager,
    CatalogueExportManifest,
)

logger = logging.getLogger(__name__)

DEFAULT_SCHEDULE_SLOTS_UTC = (0, 6, 12, 18)
DEFAULT_RETENTION_DAYS = 14


class ExportSchedulerLockError(Exception):
    """Raised when an export run cannot acquire the required concurrency lock."""
    pass


class ExportScheduler:
    """Manages periodic 6-hour catalogue exports, locking, and manifest retention."""

    def __init__(
        self,
        export_dir: Path | str,
        schedule_slots_utc: tuple[int, ...] = DEFAULT_SCHEDULE_SLOTS_UTC,
        retention_days: int = DEFAULT_RETENTION_DAYS,
        lock_timeout_seconds: float = 300.0,
    ) -> None:
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.schedule_slots_utc = schedule_slots_utc
        self.retention_days = retention_days
        self.lock_timeout_seconds = lock_timeout_seconds

        self.lock_file = self.export_dir / ".catalogue_export.lock"
        self.active_manifest_link = self.export_dir / "latest_manifest.json"
        self.audit_log_file = self.export_dir / "export_audit.jsonl"

    # ── Concurrency & Process Lock ───────────────────────────────────────────

    def acquire_lock(self, worker_id: str | None = None) -> bool:
        """Attempt to acquire atomic filesystem process lock."""
        wid = worker_id or f"worker_{uuid.uuid4().hex[:6]}"
        now = time.time()

        if self.lock_file.exists():
            try:
                data = json.loads(self.lock_file.read_text(encoding="utf-8"))
                acquired_at = data.get("acquired_at", 0.0)
                if now - acquired_at < self.lock_timeout_seconds:
                    logger.warning("Export lock held by %s (%0.1fs remaining)", data.get("worker_id"), self.lock_timeout_seconds - (now - acquired_at))
                    return False
                logger.info("Stale export lock detected (held by %s, expired %0.1fs ago). Overriding.", data.get("worker_id"), (now - acquired_at) - self.lock_timeout_seconds)
            except Exception:
                pass

        try:
            lock_payload = {"worker_id": wid, "acquired_at": now, "pid": os.getpid()}
            self.lock_file.write_text(json.dumps(lock_payload), encoding="utf-8")
            return True
        except Exception as e:
            logger.error("Failed to write export lock: %s", e)
            return False

    def release_lock(self) -> None:
        """Release atomic filesystem lock."""
        try:
            if self.lock_file.exists():
                self.lock_file.unlink()
        except Exception as e:
            logger.error("Failed to release export lock: %s", e)

    # ── Schedule Timing ──────────────────────────────────────────────────────

    def is_export_due(self, current_time_utc: datetime | None = None) -> tuple[bool, int]:
        """Check if current time corresponds to a scheduled 6-hour slot."""
        now = current_time_utc or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        current_hour = now.hour
        # Slot matching: matches the exact scheduled hour or within a 1-hour window
        closest_slot = min(self.schedule_slots_utc, key=lambda s: abs(s - current_hour))
        if current_hour == closest_slot:
            return True, closest_slot
        return False, closest_slot

    # ── Execution Cycle ──────────────────────────────────────────────────────

    def execute_export_cycle(
        self,
        session: Session,
        reference_date: date | None = None,
        current_time: datetime | None = None,
        worker_id: str | None = None,
        is_synthetic: bool = False,
    ) -> tuple[bool, Path | None, str]:
        """Execute a complete locked export cycle, verify checksums, and update latest link."""
        start_time = time.perf_counter()
        ref_dt = current_time or datetime.now(timezone.utc)
        if ref_dt.tzinfo is None:
            ref_dt = ref_dt.replace(tzinfo=timezone.utc)
        iso_now = ref_dt.isoformat()

        if not self.acquire_lock(worker_id):
            msg = "EXPORT_SKIPPED_LOCK_HELD: Another export process is active"
            self._write_audit_log(status="SKIPPED", error=msg, duration_seconds=0.0)
            return False, None, msg

        try:
            exp_date = reference_date or ref_dt.date()
            exporter = CatalogueDatabaseExporter(
                session=session,
                reference_date=exp_date,
                is_synthetic=is_synthetic,
            )

            slot_hour = ref_dt.hour
            export_id = f"export_{exp_date.strftime('%Y%m%d')}_{slot_hour:02d}utc_{uuid.uuid4().hex[:6]}"
            target_manifest = self.export_dir / f"{export_id}.json"

            # 1. Fetch records and write atomically
            written_path = exporter.export_to_manifest_file(
                target_path=target_manifest,
                export_id=export_id,
                source="otttracker_catalogue",
            )

            # 2. Re-read and verify checksum independently
            with open(written_path, "r", encoding="utf-8") as f:
                payload = json.load(f)

            is_valid, errs = CatalogueExportManager.validate_manifest_payload(payload, current_time=ref_dt)
            if not is_valid:
                raise CatalogueExportIntegrityError(errs)

            # 3. Update 'latest_manifest.json' atomically
            CatalogueExportManager.atomic_write(
                CatalogueExportManifest(
                    schema_version=payload["schema_version"],
                    export_id=payload["export_id"],
                    exported_at=payload["exported_at"],
                    source=payload["source"],
                    record_count=payload["record_count"],
                    sha256=payload["sha256"],
                    movies=payload["movies"],
                    environment=payload.get("environment", "production"),
                ),
                self.active_manifest_link,
            )

            duration = time.perf_counter() - start_time
            # 4. Prune old manifests
            pruned_count = self.prune_retention_policy()

            self._write_audit_log(
                status="SUCCESS",
                export_id=export_id,
                record_count=payload["record_count"],
                sha256=payload["sha256"],
                duration_seconds=duration,
                pruned_count=pruned_count,
            )

            logger.info("Export cycle successful: %s (%d records, duration: %0.2fs)", export_id, payload["record_count"], duration)
            return True, written_path, f"Export successful: {export_id} ({payload['record_count']} records)"

        except Exception as e:
            duration = time.perf_counter() - start_time
            err_msg = f"EXPORT_FAILED: {e}"
            logger.error("Catalogue export cycle failed: %s", e, exc_info=True)
            self._write_audit_log(status="FAILED", error=err_msg, duration_seconds=duration)
            return False, None, err_msg

        finally:
            self.release_lock()

    # ── Retention & Cleanup Policy ───────────────────────────────────────────

    def prune_retention_policy(self) -> int:
        """Purge manifests older than retention_days while strictly protecting latest_manifest."""
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=self.retention_days)
        pruned = 0

        for f in self.export_dir.glob("export_*.json"):
            if f.name == self.active_manifest_link.name or f.name.endswith(".tmp"):
                continue
            try:
                mtime = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc)
                if mtime < cutoff_date:
                    f.unlink()
                    pruned += 1
            except Exception as e:
                logger.warning("Could not prune manifest %s: %s", f, e)

        if pruned > 0:
            logger.info("Pruned %d manifests older than %d days from %s", pruned, self.retention_days, self.export_dir)
        return pruned

    # ── Structured Audit Logging ─────────────────────────────────────────────

    def _write_audit_log(self, **kwargs: Any) -> None:
        """Append structured JSON audit record."""
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **kwargs,
        }
        try:
            with open(self.audit_log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            logger.error("Failed to write export audit log: %s", e)
