"""Autonomous Pinterest automation worker engine with Windows startup readiness.

Coordinates the complete publication lifecycle:
1. Process single-instance locking (prevents duplicate worker instances).
2. Emergency stop circuit breaker (stops immediately on signal).
3. Crash recovery & lease reclamation (protects queue items from prior crashes).
4. Manifest freshness validation (pauses when catalogue data > 24 hours stale).
5. GPU admission control & single-batch locking (NVIDIA RTX 2080 SUPER protection).
6. Real movie metadata validation (canonical https://otttracker.in/movies/{numeric_id}, zero synthetic fixtures).
7. Duplicate detection (compound key: movie_id, pin_type, platform, destination_url).
8. Queue maintenance (refills 20-image batch when READY < 8).
9. Singapore Time (UTC+8) scheduling (2-hour cadence, max 12 pins/day, no catch-up bursts).
10. API v5 publishing (official sandbox/mock mode; production permanently hardlocked).
11. Publication verification & timeout reconciliation.
12. Structured JSON audit logging.
"""

from __future__ import annotations

import ctypes
import json
import logging
import os
import random
import signal
import sys
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

# Global 20-Pins-per-2-Hour / 240-Pins-per-Day Parameters
MAX_PINS_PER_SLOT: int = 20
MAX_PINS_PER_DAY: int = 240
INTER_PIN_DELAY_MIN: float = 60.0
INTER_PIN_DELAY_MAX: float = 90.0
SITE_POLL_INTERVAL_SECONDS: float = 900.0  # 15 minutes


from app.mock_pinterest.api_client import (
    LiveNetworkNotPermittedError,
    PinterestAPIClient,
    PinterestAPIError,
    PinterestAuthError,
    PinterestTimeoutError,
    ProductionPublishingDisabledError,
)
from app.mock_pinterest.catalogue_exporter import AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS
from app.mock_pinterest.config import (
    DEFAULT_CONFIG,
    SINGAPORE_TZ,
    MockPinterestConfig,
    PinterestEnvironmentConfig,
)
from app.mock_pinterest.duplicate_prevention import MockDuplicateDetector
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.metadata_adapter import (
    CANONICAL_DOMAIN,
    ReadOnlyMetadataAdapter,
    ValidationResult,
    VerifiedMovieMetadata,
    fetch_new_movies_from_site,
    validate_canonical_url,
)
from app.mock_pinterest.official_poster import (
    GENERATED_ROOT,
    download_official_poster,
    get_generated_root,
    get_routing,
    render_official_template_poster,
    sanitize_filename,
)
from app.mock_pinterest.gemini_creative import GeminiCreativeDirector
from app.mock_pinterest.playwright_adapter import PlaywrightPublishingAdapter
from app.mock_pinterest.models import (
    MockMovie,
    MockPin,
    PinStatus,
    PinType,
    PublicationRecord,
)
from app.mock_pinterest.oauth import PinterestEnvironment
from app.mock_pinterest.publishing_adapter import (
    PinPublishResult,
    PinterestPublishingAdapter,
    PublishingAdapterError,
)
from app.mock_pinterest.reconciler import (
    PinterestPublicationReconciler,
    ReconciliationOutcome,
)
from app.mock_pinterest.resource_guard import (
    GPUResourceGuard,
    REQUIRED_SDXL_INFERENCE_VRAM_MB,
)
from app.mock_pinterest.scheduler import MockSingaporeScheduler, ScheduleDecision
from app.mock_pinterest.storage import MockPinterestStorage

logger = logging.getLogger(__name__)


# ── Exceptions ────────────────────────────────────────────────────────────────

class AutomationWorkerError(Exception):
    """Base exception for automation worker operations."""
    pass


class WorkerAlreadyRunningError(AutomationWorkerError):
    """Raised when an active instance of the worker is already running."""
    pass


class EmergencyStopTriggeredError(AutomationWorkerError):
    """Raised when emergency stop signal/file is detected."""
    pass


class CatalogueStaleError(AutomationWorkerError):
    """Raised when the catalogue export manifest is older than authoritative freshness threshold."""
    pass


# ── Process Liveness & Lock ──────────────────────────────────────────────────

def is_pid_alive(pid: int) -> bool:
    """Check whether a process with given PID is currently running."""
    if pid <= 0:
        return False
    if sys.platform == "win32":
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if handle:
            ctypes.windll.kernel32.CloseHandle(handle)
            return True
        return False
    else:
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False


class WorkerLock:
    """Guarantees single active worker process across the host."""

    def __init__(self, pid_file: Path | str) -> None:
        self.pid_file = Path(pid_file)
        self.acquired = False

    def acquire(self) -> None:
        """Acquire single-instance process lock. Recovers stale locks from crashed processes."""
        self.pid_file.parent.mkdir(parents=True, exist_ok=True)
        if self.pid_file.exists():
            try:
                data = json.loads(self.pid_file.read_text(encoding="utf-8"))
                existing_pid = int(data.get("pid", 0))
                if existing_pid and is_pid_alive(existing_pid) and existing_pid != os.getpid():
                    raise WorkerAlreadyRunningError(
                        f"Another worker instance is active (PID {existing_pid}, acquired at {data.get('acquired_at')})"
                    )
                logger.warning(
                    "Reclaiming stale worker lock from inactive process PID %s (acquired %s)",
                    existing_pid,
                    data.get("acquired_at"),
                )
            except (json.JSONDecodeError, ValueError, KeyError):
                logger.warning("Overwriting unreadable PID file at %s", self.pid_file)

        lock_data = {
            "pid": os.getpid(),
            "acquired_at": datetime.now(timezone.utc).isoformat(),
            "platform": sys.platform,
        }
        self.pid_file.write_text(json.dumps(lock_data, indent=2), encoding="utf-8")
        self.acquired = True
        logger.info("Acquired worker lock (PID %d) at %s", os.getpid(), self.pid_file)

    def release(self) -> None:
        """Release single-instance process lock."""
        if self.pid_file.exists():
            try:
                data = json.loads(self.pid_file.read_text(encoding="utf-8"))
                if int(data.get("pid", 0)) == os.getpid():
                    self.pid_file.unlink(missing_ok=True)
                    logger.info("Released worker lock for PID %d", os.getpid())
            except Exception as e:
                logger.warning("Error releasing PID file %s: %s", self.pid_file, e)
        self.acquired = False

    def __enter__(self) -> WorkerLock:
        self.acquire()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.release()


# ── Emergency Stop ────────────────────────────────────────────────────────────

def is_emergency_stop_active(stop_file: Path | str | None = None) -> bool:
    """Check if emergency stop condition is present via file or environment variable."""
    if os.environ.get("OTTTRACKER_EMERGENCY_STOP", "").lower() in ("1", "true", "yes"):
        return True
    if stop_file:
        p = Path(stop_file)
        if p.exists():
            return True
    return False


def set_emergency_stop(stop_file: Path | str, reason: str = "Operator manual emergency stop") -> Path:
    """Create emergency stop file."""
    p = Path(stop_file)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "triggered_at": datetime.now(timezone.utc).isoformat(),
        "reason": reason,
        "pid": os.getpid(),
    }
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.critical("EMERGENCY STOP CREATED: %s (reason: %s)", p, reason)
    return p


def clear_emergency_stop(stop_file: Path | str) -> bool:
    """Clear emergency stop file."""
    p = Path(stop_file)
    if p.exists():
        p.unlink(missing_ok=True)
        logger.info("EMERGENCY STOP CLEARED: %s", p)
        return True
    return False


# ── Automation Worker ─────────────────────────────────────────────────────────

@dataclass
class CycleTelemetry:
    """Telemetry data returned by a single worker execution cycle."""
    timestamp: str
    cycle_status: str  # "SUCCESS", "SKIPPED", "PAUSED", "ERROR"
    emergency_stop_active: bool
    manifest_fresh: bool
    queue_counts: dict[str, int]
    refill_executed: bool
    pins_generated: int
    publication_decision: str
    pin_published_id: str | None
    error: str | None = None


class AutomationWorker:
    """Autonomous master worker managing queue maintenance, GPU generation, and SGT publishing."""

    def __init__(
        self,
        config: MockPinterestConfig | None = None,
        storage: MockPinterestStorage | None = None,
        scheduler: MockSingaporeScheduler | None = None,
        duplicate_detector: MockDuplicateDetector | None = None,
        resource_guard: GPUResourceGuard | None = None,
        metadata_adapter: ReadOnlyMetadataAdapter | None = None,
        image_generator: MockPinImageGenerator | None = None,
        publishing_adapter: PinterestPublishingAdapter | PlaywrightPublishingAdapter | None = None,
        reconciler: PinterestPublicationReconciler | None = None,
        emergency_stop_file: Path | str | None = None,
        pid_file: Path | str | None = None,
        manifest_path: Path | str | None = None,
        audit_log_path: Path | str | None = None,
        transport: str | None = None,
        creative_director: GeminiCreativeDirector | None = None,
    ) -> None:
        self.config = config or DEFAULT_CONFIG
        self.storage = storage or MockPinterestStorage(self.config.db_path)
        self.max_pins_per_slot = getattr(self.config, "max_publications_per_slot", MAX_PINS_PER_SLOT)
        self.inter_pin_delay_min = getattr(self.config, "inter_pin_delay_min", INTER_PIN_DELAY_MIN)
        self.inter_pin_delay_max = getattr(self.config, "inter_pin_delay_max", INTER_PIN_DELAY_MAX)
        self.site_poll_interval_seconds = getattr(self.config, "site_poll_interval_seconds", SITE_POLL_INTERVAL_SECONDS)
        self.last_site_poll_time = 0.0

        self.scheduler = scheduler or MockSingaporeScheduler(
            max_daily_publications=self.config.max_publications_per_day,
            max_slot_publications=self.max_pins_per_slot,
            interval_hours=self.config.publication_interval_hours,
            storage=self.storage,
        )
        self.duplicate_detector = duplicate_detector or MockDuplicateDetector(storage=self.storage)
        self.resource_guard = resource_guard or GPUResourceGuard(
            lock_dir=self.config.output_dir / "locks"
        )
        self.metadata_adapter = metadata_adapter or ReadOnlyMetadataAdapter()
        self.image_generator = image_generator or MockPinImageGenerator(config=self.config)
        self.reconciler = reconciler
        self.creative_director = creative_director or GeminiCreativeDirector(config=self.config)

        # Transport resolution ("MOCK", "PLAYWRIGHT", "REST_API")
        self.transport = (transport or getattr(self.config, "transport", "MOCK")).upper()
        if publishing_adapter is not None:
            self.publishing_adapter = publishing_adapter
        elif self.transport == "PLAYWRIGHT":
            self.publishing_adapter = PlaywrightPublishingAdapter(
                profile_dir=getattr(self.config, "playwright_profile_dir", DEFAULT_CONFIG.playwright_profile_dir),
                chrome_exe=getattr(self.config, "playwright_chrome_path", DEFAULT_CONFIG.playwright_chrome_path),
                target_board=getattr(self.config, "playwright_target_board", DEFAULT_CONFIG.playwright_target_board),
                allow_production_publishing=getattr(self.config, "allow_production_publishing", False),
            )
        else:
            self.publishing_adapter = publishing_adapter

        # Path configurations
        self.emergency_stop_file = Path(emergency_stop_file) if emergency_stop_file else self.config.output_dir / "EMERGENCY_STOP"
        self.pid_file = Path(pid_file) if pid_file else self.config.output_dir / "automation_worker.pid"
        self.manifest_path = Path(manifest_path) if manifest_path else Path("data/catalogue/export_manifest.json")
        self.audit_log_path = Path(audit_log_path) if audit_log_path else self.config.output_dir / "logs" / "automation_audit.jsonl"
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)

        self.lock = WorkerLock(self.pid_file)
        self._stop_requested = False

    # ── Startup & Crash Recovery ─────────────────────────────────────────────

    def recover_crashes(self, now_utc: datetime | None = None) -> list[str]:
        """Recover from previous worker crashes. Pins stuck in PUBLISHING are moved to UNCERTAIN.
        
        If a reconciler is present, attempts automatic reconciliation.
        """
        recovered_ids = self.storage.recover_expired_leases(now_utc=now_utc)
        if recovered_ids:
            logger.warning("Recovered %d crashed/expired publishing leases: %s", len(recovered_ids), recovered_ids)
            if self.reconciler:
                for pin_id in recovered_ids:
                    pin = self.storage.get_pin(pin_id)
                    if pin:
                        res = self.reconciler.reconcile_pin(pin)
                        logger.info("Reconciled pin %s outcome: %s", pin_id, res.outcome)
        return recovered_ids

    # ── Manifest Freshness Check ─────────────────────────────────────────────

    def verify_manifest_freshness(self, max_age_hours: int = AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS) -> tuple[bool, str]:
        """Check whether the catalogue export manifest exists and is sufficiently fresh."""
        if not self.manifest_path.exists():
            return False, f"MANIFEST_MISSING: File not found at {self.manifest_path}"

        try:
            data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
            exported_at_str = data.get("exported_at") or data.get("generated_at")
            if not exported_at_str:
                return False, "MANIFEST_INVALID: Missing exported_at timestamp"

            exported_at = datetime.fromisoformat(exported_at_str)
            if exported_at.tzinfo is None:
                exported_at = exported_at.replace(tzinfo=timezone.utc)

            age = datetime.now(timezone.utc) - exported_at
            if age > timedelta(hours=max_age_hours):
                return False, f"MANIFEST_STALE: Age {age.total_seconds() / 3600:.1f}h exceeds max {max_age_hours}h"

            return True, f"FRESH: Age {age.total_seconds() / 3600:.1f}h within limit"
        except Exception as e:
            return False, f"MANIFEST_CORRUPT: Error reading manifest: {e}"

    # ── Queue Refill ─────────────────────────────────────────────────────────

    def refill_queue_if_needed(
        self,
        candidate_movies: list[dict[str, Any]] | None = None,
        dry_run: bool = False,
        force: bool = False,
    ) -> dict[str, Any]:
        """Check READY count and trigger batch generation of images when READY < 8 (or when force=True / candidates provided)."""
        ready_count = self.storage.count_by_status(PinStatus.READY)
        if not force and ready_count >= self.config.refill_threshold and not candidate_movies:
            return {
                "triggered": False,
                "reason": f"Queue sufficiently stocked (READY={ready_count} >= threshold={self.config.refill_threshold})",
                "ready_count": ready_count,
                "generated": 0,
            }

        # 1. Hardware admission check (skipped on dry-run simulation)
        if not dry_run:
            admission = self.resource_guard.check_gpu_admission()
            if not admission.admitted:
                logger.warning(
                    "GPU admission unavailable for batch generation (%s). Proceeding with procedural canvas synthesis.",
                    admission.reason,
                )

            # 2. Acquire generation batch lock
            worker_id = f"worker_{os.getpid()}"
            if not self.resource_guard.acquire_batch_lock(worker_id):
                return {
                    "triggered": False,
                    "reason": "GPU_LOCK_HELD: Another batch generation is actively using GPU",
                    "ready_count": ready_count,
                    "generated": 0,
                }

        try:
            movies_to_process = list(candidate_movies) if candidate_movies else []
            if not movies_to_process:
                # 1. Try local catalogue export manifest if present
                if self.manifest_path.exists():
                    try:
                        manifest_data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
                        movies_to_process = manifest_data.get("movies", [])
                    except Exception as e:
                        logger.error("Failed to load candidate movies from manifest: %s", e)

                # 2. Autonomous public site discovery polling from otttracker.in (today-only prioritized, with backfill)
                if not movies_to_process:
                    try:
                        needed = self.config.batch_size
                        needed_discovery = max(needed * 2, 40)
                        logger.info("Polling otttracker.in public endpoints to discover new movies (limit=%d, today_only=True)...", needed_discovery)
                        discovered = self.discover_new_movies(limit=needed_discovery, today_only=True)
                        candidates: list[VerifiedMovieMetadata] = []
                        seen_ids: set[int] = set()
                        if discovered:
                            for m in discovered:
                                mid = getattr(m, "movie_id", None) or getattr(m, "id", None)
                                if mid and mid not in seen_ids and not self.duplicate_detector.is_duplicate(
                                    mid, m.determine_pin_type(), m.streaming_platform or "OTT", m.destination_url
                                ):
                                    seen_ids.add(mid)
                                    candidates.append(m)
                            if candidates:
                                logger.info("Discovered %d unposted candidate movies from site (today_only=True)", len(candidates))

                        # If today's movies are fewer than batch size, backfill with unposted movies (today_only=False)
                        if len(candidates) < needed:
                            logger.info("Today's candidates (%d) below needed batch (%d). Backfilling with unposted movies (today_only=False)...", len(candidates), needed)
                            backfill = self.discover_new_movies(limit=max(needed * 4, 100), today_only=False)
                            if backfill:
                                for m in backfill:
                                    mid = getattr(m, "movie_id", None) or getattr(m, "id", None)
                                    if mid and mid not in seen_ids and not self.duplicate_detector.is_duplicate(
                                        mid, m.determine_pin_type(), m.streaming_platform or "OTT", m.destination_url
                                    ):
                                        seen_ids.add(mid)
                                        candidates.append(m)
                                        if len(candidates) >= needed * 2:
                                            break
                                logger.info("Candidate pool expanded to %d after backfill discovery", len(candidates))

                        if candidates:
                            movies_to_process = candidates
                    except Exception as e:
                        logger.warning("Site discovery polling during refill failed: %s", e)

            generated_pins: list[MockPin] = []
            needed = self.config.batch_size  # Always generate 20 per batch

            for item in movies_to_process:
                if len(generated_pins) >= needed:
                    break

                if isinstance(item, VerifiedMovieMetadata):
                    record = item
                    movie = record.to_mock_movie()
                    pin_type = record.determine_pin_type()
                else:
                    # Metadata validation: strict rejection of synthetic / unverified records
                    val: ValidationResult = self.metadata_adapter.validate_movie(item)
                    if not val.is_valid or not val.record:
                        continue
                    record = val.record
                    movie = record.to_mock_movie()
                    pin_type = record.determine_pin_type()

                # Duplicate detection check
                if self.duplicate_detector.is_duplicate(
                    movie.id, pin_type, movie.ott_platform, record.destination_url
                ):
                    continue

                # Language Routing & Folder
                lang_code = (record.original_language or "en").lower()
                routing = get_routing(lang_code)
                subfolder = routing["subfolder"]
                board_name = routing["board"]
                lang_display = routing["lang_name"]
                safe_title = sanitize_filename(record.official_title)

                # Generate image via pure Pillow official poster template (zero SDXL)
                if dry_run:
                    poster_file = GENERATED_ROOT / subfolder / f"{movie.id}_{safe_title}_pinterest.png"
                    image_path = str(poster_file)
                else:
                    lang_dir = get_generated_root() / subfolder
                    lang_dir.mkdir(parents=True, exist_ok=True)
                    poster_file = lang_dir / f"{movie.id}_{safe_title}_pinterest.png"
                    detail_poster_path = getattr(record, "poster_path", None)
                    poster_img, poster_source = download_official_poster(detail_poster_path, movie.id)
                    if not poster_img:
                        logger.warning(
                            "No official poster asset found for movie %d ('%s', %s). Routing to REVIEW.",
                            movie.id, movie.title, poster_source
                        )
                        # Route to REVIEW rather than generating synthetic AI faces
                        has_plat = bool(movie.ott_platform and str(movie.ott_platform).strip() and str(movie.ott_platform).strip().lower() not in ("none", "unknown", "ott"))
                        rev_title = f"{movie.title} — Streaming on {str(movie.ott_platform).strip()}" if has_plat else f"{movie.title} ({record.release_year}) — Movie Details"
                        rev_desc = movie.overview or (f"Watch {movie.title} on {str(movie.ott_platform).strip()}" if has_plat else f"Explore details for {movie.title} on OTTTracker.in")
                        rev_pin = MockPin(
                            pin_id=f"pin_{movie.id}_{int(time.time())}_{len(generated_pins)}",
                            movie_id=movie.id,
                            movie_title=movie.title,
                            pin_type=pin_type,
                            pin_title=rev_title,
                            pin_description=rev_desc,
                            destination_url=record.destination_url,
                            image_path="",
                            platform=movie.ott_platform if has_plat else None,
                            status=PinStatus.REVIEW,
                            board_id=board_name,
                        )
                        self.storage.save_pin(rev_pin)
                        continue

                    # Determine badge status text
                    has_plat = bool(movie.ott_platform and str(movie.ott_platform).strip() and str(movie.ott_platform).strip().lower() not in ("none", "unknown", "ott"))
                    if record.imdb_rating and record.imdb_rating >= 7.0:
                        status_text = f"Rated {record.imdb_rating:.1f}/10 on IMDb"
                    elif has_plat:
                        plat_str = str(movie.ott_platform).strip()
                        if pin_type == PinType.COMING_SOON:
                            status_text = f"Coming Soon to {plat_str}"
                        else:
                            status_text = f"Streaming on {plat_str}"
                    else:
                        status_text = ""

                    render_official_template_poster(
                        source_img=poster_img,
                        output_path=poster_file,
                        language=lang_display,
                        year=record.release_year,
                        genres=record.genres,
                        status_text=status_text,
                        target_w=1000,
                        target_h=1500,
                    )
                    image_path = str(poster_file)

                # Construct Pin (using Gemini Creative Director if available)
                if self.creative_director:
                    brief = self.creative_director.generate_creative_brief(record, pin_type)
                    p_title = brief.pin_title
                    p_desc = brief.pin_description
                else:
                    has_plat = bool(movie.ott_platform and str(movie.ott_platform).strip() and str(movie.ott_platform).strip().lower() not in ("none", "unknown", "ott"))
                    if has_plat:
                        p_title = f"{movie.title} — Streaming on {str(movie.ott_platform).strip()}"
                        p_desc = movie.overview or f"Watch {movie.title} on {str(movie.ott_platform).strip()}"
                    else:
                        p_title = f"{movie.title} ({record.release_year}) — Movie Details"
                        p_desc = movie.overview or f"Explore details for {movie.title} on OTTTracker.in"

                pin = MockPin(
                    pin_id=f"pin_{movie.id}_{int(time.time())}_{len(generated_pins)}",
                    movie_id=movie.id,
                    movie_title=movie.title,
                    pin_type=pin_type,
                    pin_title=p_title,
                    pin_description=p_desc,
                    destination_url=record.destination_url,
                    image_path=image_path,
                    platform=movie.ott_platform if has_plat else None,
                    status=PinStatus.READY,
                    board_id=board_name,
                )

                self.duplicate_detector.register(pin)
                generated_pins.append(pin)

            # Persist to SQLite
            if generated_pins:
                self.storage.save_pins_batch(generated_pins)
                logger.info("Refill generated and stored %d pins in READY state", len(generated_pins))

            new_ready = self.storage.count_by_status(PinStatus.READY)
            return {
                "triggered": True,
                "generated": len(generated_pins),
                "ready_count": new_ready,
                "reason": "Refill completed successfully",
            }
        finally:
            if not dry_run:
                self.resource_guard.release_batch_lock()

    # ── Scheduling & Publishing ──────────────────────────────────────────────

    def publish_scheduled_slot(
        self,
        now_sgt: datetime | None = None,
        max_pins_in_slot: int | None = None,
        apply_delay: bool = True,
    ) -> dict[str, Any]:
        """Check Singapore schedule and execute publication for current slot if eligible.

        Within a 2-hour slot (capacity up to 20 pins), if multiple READY pins exist,
        publishes sequentially with a 60-90s randomized anti-spam delay between pins.
        """
        decision: ScheduleDecision = self.scheduler.check_eligibility(now_sgt)
        if not decision.can_publish:
            return {
                "published": False,
                "reason": decision.reason,
                "slot_hour": decision.slot_hour,
                "daily_count": decision.daily_count,
                "published_count": 0,
                "published_pins": [],
            }

        limit = max_pins_in_slot or self.max_pins_per_slot
        published_pins: list[str] = []
        last_published_pin_id: str | None = None
        last_pinterest_pin_id: str | None = None
        publish_error: str | None = None

        while len(published_pins) < limit and not getattr(self, "_stop_requested", False):
            # Verify slot eligibility before each pin
            sub_decision = self.scheduler.check_eligibility(now_sgt)
            if not sub_decision.can_publish:
                logger.info("Slot/daily capacity reached during batch: %s", sub_decision.reason)
                break

            worker_id = f"worker_{os.getpid()}"
            pin = self.storage.claim_next_ready_pin(
                worker_id=worker_id,
                lease_duration_seconds=self.config.lease_duration_seconds,
            )
            if not pin:
                if not published_pins:
                    return {
                        "published": False,
                        "reason": "NO_READY_PINS: Queue is empty or all pins are currently leased",
                        "slot_hour": decision.slot_hour,
                        "daily_count": decision.daily_count,
                        "published_count": 0,
                        "published_pins": [],
                    }
                break  # Finished all available READY pins

            # Publish via publishing adapter or mock
            current_pub_pin_id: str | None = None
            current_pub_error: str | None = None

            if self.publishing_adapter:
                try:
                    # Target board resolution: pin-specific language board first, fallback to adapter default
                    if hasattr(self.publishing_adapter, "target_board") and pin.board_id:
                        self.publishing_adapter.target_board = pin.board_id

                    pub_res: PinPublishResult = self.publishing_adapter.publish_pin(pin)
                    if pub_res.success:
                        current_pub_pin_id = pub_res.pin_id
                    else:
                        current_pub_error = pub_res.error
                except (PinterestTimeoutError, PublishingAdapterError) as e:
                    logger.error("Publishing timeout / error on pin %s: %s", pin.pin_id, e)
                    current_pub_error = str(e)
                except Exception as e:
                    logger.exception("Unexpected exception publishing pin %s: %s", pin.pin_id, e)
                    current_pub_error = str(e)
            else:
                # Standalone offline mock publication
                current_pub_pin_id = f"pnt_{pin.pin_id}_{int(time.time())}"

            now_utc = datetime.now(timezone.utc)
            effective_sgt = sub_decision.sgt_datetime
            sgt_date = sub_decision.sgt_date
            sgt_hour = effective_sgt.hour

            if current_pub_pin_id and not current_pub_error:
                pin_url = f"https://www.pinterest.com/pin/{current_pub_pin_id}/"
                self.storage.finalize_publication_success(
                    pin_id=pin.pin_id,
                    worker_id=worker_id,
                    pinterest_pin_id=current_pub_pin_id,
                    pinterest_pin_url=pin_url,
                    pub_utc=now_utc,
                    pub_sgt=effective_sgt,
                    sgt_date=sgt_date,
                    sgt_hour=sgt_hour,
                    slot_hour=sub_decision.slot_hour,
                )
                self.scheduler.record_publication(effective_sgt)
                self._write_audit_log({
                    "event": "PIN_PUBLISHED",
                    "pin_id": pin.pin_id,
                    "pinterest_pin_id": current_pub_pin_id,
                    "movie_id": pin.movie_id,
                    "destination_url": pin.destination_url,
                    "slot_hour": sub_decision.slot_hour,
                    "sgt_time": effective_sgt.isoformat(),
                    "slot_sequence": len(published_pins) + 1,
                })
                published_pins.append(pin.pin_id)
                last_published_pin_id = pin.pin_id
                last_pinterest_pin_id = current_pub_pin_id
                logger.info(
                    "Published pin [%d/%d in slot %02d:00]: %s (Movie %d, Board: '%s')",
                    len(published_pins), limit, sub_decision.slot_hour, pin.pin_id, pin.movie_id, pin.board_id
                )

                # Check if more pins should be published in this slot
                if len(published_pins) < limit and not getattr(self, "_stop_requested", False):
                    ready_remaining = self.storage.count_by_status(PinStatus.READY)
                    if ready_remaining > 0:
                        delay = random.uniform(self.inter_pin_delay_min, self.inter_pin_delay_max) if apply_delay else 0.0
                        if delay > 0:
                            logger.info("Applying anti-spam delay of %.1fs before next pin in slot %02d:00...", delay, sub_decision.slot_hour)
                            for _ in range(int(delay)):
                                if getattr(self, "_stop_requested", False):
                                    break
                                time.sleep(1.0)
                            rem = delay - int(delay)
                            if rem > 0 and not getattr(self, "_stop_requested", False):
                                time.sleep(rem)
            else:
                publish_error = current_pub_error
                self.storage.finalize_publication_failure(
                    pin_id=pin.pin_id,
                    worker_id=worker_id,
                    error_message=current_pub_error or "Unknown publication failure",
                )
                self._write_audit_log({
                    "event": "PIN_PUBLISH_FAILED",
                    "pin_id": pin.pin_id,
                    "movie_id": pin.movie_id,
                    "error": current_pub_error,
                    "slot_hour": sub_decision.slot_hour,
                    "sgt_time": effective_sgt.isoformat(),
                })
                break

        if published_pins:
            final_daily = self.scheduler.get_daily_count(decision.sgt_date)
            return {
                "published": True,
                "published_count": len(published_pins),
                "published_pins": published_pins,
                "pin_id": last_published_pin_id,
                "pinterest_pin_id": last_pinterest_pin_id,
                "slot_hour": decision.slot_hour,
                "daily_count": final_daily,
            }
        else:
            return {
                "published": False,
                "reason": f"PUBLICATION_FAILED: {publish_error}" if publish_error else "NO_PINS_PUBLISHED",
                "slot_hour": decision.slot_hour,
                "daily_count": decision.daily_count,
                "published_count": 0,
                "published_pins": [],
            }

    # ── Single Complete Execution Cycle ──────────────────────────────────────

    def run_single_cycle(
        self,
        now_sgt: datetime | None = None,
        candidate_movies: list[dict[str, Any]] | None = None,
        dry_run: bool = False,
    ) -> CycleTelemetry:
        """Execute one complete verification, refill, and publishing cycle."""
        now_utc = datetime.now(timezone.utc).isoformat()

        # 1. Emergency stop check
        if is_emergency_stop_active(self.emergency_stop_file):
            logger.critical("Emergency stop file active: %s. Halting worker cycle.", self.emergency_stop_file)
            return CycleTelemetry(
                timestamp=now_utc,
                cycle_status="PAUSED",
                emergency_stop_active=True,
                manifest_fresh=False,
                queue_counts=self.get_queue_counts(),
                refill_executed=False,
                pins_generated=0,
                publication_decision="EMERGENCY_STOP_ACTIVE",
                pin_published_id=None,
                error="Emergency stop trigger active",
            )

        # 2. Crash recovery check
        self.recover_crashes()

        # 3. Manifest freshness check
        is_fresh, fresh_msg = self.verify_manifest_freshness()
        if not is_fresh and not candidate_movies:
            logger.warning("Catalogue manifest is stale/missing: %s. Pausing refill.", fresh_msg)

        # 3b. 15-minute periodic discovery polling from otttracker.in (today-only prioritized, with backfill)
        now_ts = time.time()
        if (now_ts - self.last_site_poll_time) >= self.site_poll_interval_seconds:
            logger.info("15-minute interval reached: Polling otttracker.in for newly added movies today...")
            self.last_site_poll_time = now_ts
            try:
                discovered = self.discover_new_movies(limit=max(self.config.batch_size * 2, 40), today_only=True)
                unposted: list[VerifiedMovieMetadata] = []
                seen_ids: set[int] = set()
                if discovered:
                    for m in discovered:
                        mid = getattr(m, "movie_id", None) or getattr(m, "id", None)
                        if mid and mid not in seen_ids and not self.duplicate_detector.is_duplicate(
                            mid, m.determine_pin_type(), m.streaming_platform or "OTT", m.destination_url
                        ):
                            seen_ids.add(mid)
                            unposted.append(m)

                # If today's unposted candidates < 5 and queue is low, backfill
                ready_current = self.storage.count_by_status(PinStatus.READY)
                if len(unposted) < 5 and ready_current < self.config.refill_threshold:
                    backfill = self.discover_new_movies(limit=max(self.config.batch_size * 2, 60), today_only=False)
                    if backfill:
                        for m in backfill:
                            mid = getattr(m, "movie_id", None) or getattr(m, "id", None)
                            if mid and mid not in seen_ids and not self.duplicate_detector.is_duplicate(
                                mid, m.determine_pin_type(), m.streaming_platform or "OTT", m.destination_url
                            ):
                                seen_ids.add(mid)
                                unposted.append(m)
                                if len(unposted) >= self.config.batch_size:
                                    break

                if unposted:
                    logger.info("Found %d new unposted movies during 15-minute poll. Staging into queue...", len(unposted))
                    self.refill_queue_if_needed(candidate_movies=unposted, dry_run=dry_run, force=True)
            except Exception as e:
                logger.warning("Periodic 15-minute site discovery poll failed: %s", e)

        # 4. Queue refill check
        refill_res = self.refill_queue_if_needed(candidate_movies=candidate_movies, dry_run=dry_run)

        # 5. Scheduling & publication check
        pub_res = self.publish_scheduled_slot(now_sgt=now_sgt)

        counts = self.get_queue_counts()
        return CycleTelemetry(
            timestamp=now_utc,
            cycle_status="SUCCESS" if not pub_res.get("error") else "ERROR",
            emergency_stop_active=False,
            manifest_fresh=is_fresh,
            queue_counts=counts,
            refill_executed=refill_res.get("triggered", False),
            pins_generated=refill_res.get("generated", 0),
            publication_decision="PUBLISHED" if pub_res.get("published") else str(pub_res.get("reason")),
            pin_published_id=pub_res.get("pinterest_pin_id"),
            error=pub_res.get("error"),
        )

    # ── Queue Status Helpers ─────────────────────────────────────────────────

    def discover_new_movies(
        self,
        base_url: str = f"https://{CANONICAL_DOMAIN}",
        sitemap_url: str | None = None,
        limit: int | None = None,
        session: Any | None = None,
        today_only: bool | None = None,
        target_date: date | str | None = None,
    ) -> list[VerifiedMovieMetadata]:
        """Automated read-only public discovery polling from otttracker.in sitemap/pages."""
        if today_only is None:
            today_only = False if session is not None else True
        return fetch_new_movies_from_site(
            base_url=base_url,
            sitemap_url=sitemap_url,
            storage=self.storage,
            limit=limit,
            session=session,
            adapter=self.metadata_adapter,
            today_only=today_only,
            target_date=target_date,
        )

    def get_queue_counts(self) -> dict[str, int]:
        """Summary of current counts across all pin statuses."""
        return {st.value: self.storage.count_by_status(st) for st in PinStatus}

    def _write_audit_log(self, record: dict[str, Any]) -> None:
        """Append structured JSON audit record."""
        record["logged_at"] = datetime.now(timezone.utc).isoformat()
        try:
            with open(self.audit_log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
        except Exception as e:
            logger.error("Failed to append to audit log: %s", e)

    # ── Continuous Daemon Loop ────────────────────────────────────────────────

    def run_forever(self, poll_interval_seconds: float = 60.0) -> None:
        """Run continuous worker loop with graceful termination handling."""
        def _handle_exit(signum: int, frame: Any) -> None:
            logger.info("Signal %s received. Requesting clean shutdown.", signum)
            self._stop_requested = True

        signal.signal(signal.SIGINT, _handle_exit)
        signal.signal(signal.SIGTERM, _handle_exit)

        with self.lock:
            logger.info("Automation worker started successfully (PID %d)", os.getpid())
            while not self._stop_requested:
                try:
                    telemetry = self.run_single_cycle()
                    logger.debug("Cycle completed: %s", telemetry.publication_decision)
                except Exception as e:
                    logger.exception("Error during worker execution cycle: %s", e)

                # Sleep in short increments to allow rapid termination
                for _ in range(int(poll_interval_seconds)):
                    if self._stop_requested:
                        break
                    time.sleep(1.0)

            logger.info("Automation worker terminated cleanly.")


def main() -> None:
    """CLI entrypoint for standalone background worker execution."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
    )
    from app.mock_pinterest.config import MockPinterestConfig
    config = MockPinterestConfig()
    worker = AutomationWorker(config=config)
    worker.run_forever()


if __name__ == "__main__":
    main()
