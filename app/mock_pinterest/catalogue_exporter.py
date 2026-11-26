"""Catalogue export adapter and export manifest integrity verification for OTTTracker Pinterest automation.

This module provides an isolated, read-only export pipeline that safely serializes verified
movie catalogue records into an immutable, versioned JSON export manifest.

Zero production database connections, zero endpoint modification, zero credentials required.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import uuid
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from app.mock_pinterest.metadata_adapter import (
    CANONICAL_DOMAIN,
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    ValidationAction,
    ValidationResult,
    VerifiedMovieMetadata,
    canonicalize_provider,
    validate_canonical_url,
)

logger = logging.getLogger(__name__)

EXPORT_SCHEMA_VERSION = "1.0.0"
MAX_EXPORT_AGE_DAYS = 7  # Maximum age before an export is considered stale
AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS = 24  # Strict fail-closed freshness ceiling (4 x 6-hour export cycles)
ALLOWED_EXPORT_SOURCES = {
    "otttracker_catalogue",
    "otttracker_export",
    "mock_dev_catalogue",
    "local_snapshot",
}


class CatalogueExportError(Exception):
    """Base exception for catalogue export errors."""
    pass


class CatalogueExportIntegrityError(CatalogueExportError):
    """Raised when an export manifest fails integrity, checksum, or schema validation."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__(f"Export integrity validation failed: {'; '.join(errors)}")


@dataclass
class ExportMovieRecord:
    """Individual serialized movie item within catalogue export manifest."""
    movie_id: int
    title: str
    original_language: str
    release_year: int
    genres: list[str]
    ott_platform: str
    streaming_territory: str
    release_status: str
    destination_url: str
    verified_at: str
    ott_release_date: str | None = None
    theatrical_release_date: str | None = None
    vote_average: float | None = None  # None if unrated; NEVER invented
    vote_count: int | None = None
    tmdb_id: int | None = None
    verification_status: str = "VERIFIED"
    confidence: float = 100.0
    overview: str = ""
    is_synthetic: bool = False
    record_fingerprint: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Convert record to clean dictionary representation."""
        return asdict(self)


@dataclass
class CatalogueExportManifest:
    """Versioned read-only catalogue export container."""
    schema_version: str
    export_id: str
    exported_at: str
    source: str
    record_count: int
    sha256: str
    movies: list[dict[str, Any]]
    environment: str = "production"

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "export_id": self.export_id,
            "exported_at": self.exported_at,
            "source": self.source,
            "record_count": self.record_count,
            "sha256": self.sha256,
            "movies": self.movies,
            "environment": self.environment,
        }


class CatalogueExportManager:
    """Manages the creation, atomic file serialization, and integrity verification of export manifests."""

    @staticmethod
    def compute_sha256(data: Any) -> str:
        """Compute authoritative SHA-256 checksum of canonical JSON bytes."""
        canonical_json = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(canonical_json).hexdigest()

    @classmethod
    def create_manifest(
        cls,
        records: list[dict[str, Any] | ExportMovieRecord],
        source: str = "otttracker_catalogue",
        export_id: str | None = None,
        exported_at: datetime | None = None,
        is_synthetic: bool = False,
    ) -> CatalogueExportManifest:
        """Create a versioned, checksummed catalogue export manifest."""
        now_dt = exported_at or datetime.now(timezone.utc)
        if now_dt.tzinfo is None:
            now_dt = now_dt.replace(tzinfo=timezone.utc)
        iso_timestamp = now_dt.isoformat()

        exp_id = export_id or f"exp_{now_dt.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        if is_synthetic and source == "production_verified":
            raise CatalogueExportIntegrityError(
                ["SYNTHETIC_FIXTURE_IS_NOT_PRODUCTION_VERIFIED: Synthetic fixture records cannot claim production_verified source"]
            )

        serialized_movies: list[dict[str, Any]] = []
        for r in records:
            if isinstance(r, ExportMovieRecord):
                serialized_movies.append(r.to_dict())
            elif isinstance(r, dict):
                m_id = r.get("movie_id") or r.get("id")
                dest_url = r.get("destination_url") or f"https://{CANONICAL_DOMAIN}/movies/{m_id}"
                rec = dict(r)
                if "movie_id" not in rec and m_id:
                    rec["movie_id"] = m_id
                rec["destination_url"] = dest_url
                if is_synthetic and "is_synthetic" not in rec:
                    rec["is_synthetic"] = True
                serialized_movies.append(rec)
            else:
                raise TypeError(f"Invalid record type: {type(r)}")

        checksum = cls.compute_sha256(serialized_movies)

        return CatalogueExportManifest(
            schema_version=EXPORT_SCHEMA_VERSION,
            export_id=exp_id,
            exported_at=iso_timestamp,
            source=source,
            record_count=len(serialized_movies),
            sha256=checksum,
            movies=serialized_movies,
            environment="synthetic_fixture" if is_synthetic else "production",
        )

    @classmethod
    def validate_manifest_payload(
        cls,
        payload: dict[str, Any],
        max_age_days: int = MAX_EXPORT_AGE_DAYS,
        current_time: datetime | None = None,
    ) -> tuple[bool, list[str]]:
        """Perform comprehensive integrity checks against raw export payload."""
        errors: list[str] = []

        if not isinstance(payload, dict):
            return False, ["INVALID_PAYLOAD: Manifest root must be a JSON object"]

        # 1. Schema version
        version = payload.get("schema_version")
        if not version or version != EXPORT_SCHEMA_VERSION:
            errors.append(f"UNSUPPORTED_SCHEMA_VERSION: Expected '{EXPORT_SCHEMA_VERSION}', got '{version}'")

        # 2. Source validation
        source = payload.get("source")
        if not source or source not in ALLOWED_EXPORT_SOURCES:
            errors.append(f"INVALID_EXPORT_SOURCE: Source '{source}' not in allowed sources {sorted(ALLOWED_EXPORT_SOURCES)}")

        # 3. Export ID check
        export_id = payload.get("export_id")
        if not export_id or not isinstance(export_id, str):
            errors.append("MISSING_EXPORT_ID: Manifest export_id is missing or invalid")

        # 4. Timestamp freshness and future-skew verification
        ts_str = payload.get("exported_at")
        if not ts_str:
            errors.append("MISSING_EXPORT_TIMESTAMP: 'exported_at' field is required")
        else:
            try:
                exp_dt = datetime.fromisoformat(str(ts_str))
                if exp_dt.tzinfo is None:
                    exp_dt = exp_dt.replace(tzinfo=timezone.utc)

                ref_time = current_time or datetime.now(timezone.utc)
                if ref_time.tzinfo is None:
                    ref_time = ref_time.replace(tzinfo=timezone.utc)

                # Future timestamp check (allow max 10 min clock drift)
                if exp_dt > ref_time + timedelta(minutes=10):
                    errors.append(f"FUTURE_EXPORT_TIMESTAMP: 'exported_at' ({exp_dt}) is in the future")

                # Stale export check
                if exp_dt < ref_time - timedelta(days=max_age_days):
                    errors.append(
                        f"STALE_EXPORT_MANIFEST: Export timestamp {exp_dt.date()} is older than {max_age_days} days"
                    )
            except Exception as e:
                errors.append(f"INVALID_TIMESTAMP_FORMAT: Failed to parse 'exported_at': {e}")

        # 5. Movies array and record count
        movies = payload.get("movies")
        if not isinstance(movies, list):
            errors.append("INVALID_MOVIES_ARRAY: 'movies' must be a list of movie objects")
            return False, errors

        claimed_count = payload.get("record_count")
        if claimed_count is None or not isinstance(claimed_count, int):
            errors.append("MISSING_RECORD_COUNT: 'record_count' integer is required")
        elif claimed_count != len(movies):
            errors.append(
                f"RECORD_COUNT_MISMATCH: Manifest claimed {claimed_count} records but found {len(movies)}"
            )

        # 6. SHA-256 payload checksum verification
        claimed_sha = payload.get("sha256")
        if not claimed_sha:
            errors.append("MISSING_CHECKSUM: 'sha256' integrity hash is required")
        else:
            computed_sha = cls.compute_sha256(movies)
            if claimed_sha.lower() != computed_sha.lower():
                errors.append(
                    f"CHECKSUM_MISMATCH: Computed SHA-256 ({computed_sha}) does not match manifest ({claimed_sha})"
                )

        # 7. Synthetic fixture and production environment isolation
        is_synthetic_env = (
            payload.get("environment") == "synthetic_fixture"
            or any(m.get("is_synthetic") is True for m in movies if isinstance(m, dict))
        )
        if is_synthetic_env and source == "production_verified":
            errors.append(
                "SYNTHETIC_FIXTURE_IS_NOT_PRODUCTION_VERIFIED: Synthetic fixtures cannot be exported as production_verified"
            )

        # 8. Movie item validation (Duplicates, mandatory fields, canonical URLs, identity cohesion)
        seen_ids: set[int] = set()
        required_movie_fields = (
            "movie_id",
            "title",
            "original_language",
            "genres",
            "release_year",
            "ott_platform",
            "streaming_territory",
            "release_status",
            "destination_url",
            "verified_at",
        )

        ref_time = current_time or datetime.now(timezone.utc)
        if ref_time.tzinfo is None:
            ref_time = ref_time.replace(tzinfo=timezone.utc)

        for idx, m in enumerate(movies):
            if not isinstance(m, dict):
                errors.append(f"INVALID_RECORD_FORMAT: Item #{idx} is not an object")
                continue

            # Canonical movie ID
            m_id = m.get("movie_id") or m.get("id")
            if not m_id or not isinstance(m_id, int) or m_id <= 0:
                errors.append(f"INVALID_MOVIE_ID: Record #{idx} has invalid ID: {m_id}")
            elif m_id in seen_ids:
                errors.append(f"DUPLICATE_MOVIE_ID: Duplicate movie_id {m_id} detected in export")
            else:
                seen_ids.add(m_id)

            # Mandatory fields
            for rf in required_movie_fields:
                val = m.get(rf)
                if val is None or (isinstance(val, (str, list)) and len(val) == 0):
                    if rf == "movie_id" and m.get("id"):
                        continue
                    if rf == "title" and m.get("official_title"):
                        continue
                    if rf == "release_year" and m.get("year"):
                        continue
                    errors.append(f"MISSING_REQUIRED_FIELD: Record ID {m_id} missing '{rf}'")

            # Canonical destination URL validation with strictly numeric ID
            d_url = m.get("destination_url")
            if d_url:
                is_valid_url, url_err = validate_canonical_url(d_url)
                if not is_valid_url:
                    errors.append(f"INVALID_DESTINATION_URL: Record ID {m_id}: {url_err}")
                elif m_id and f"/movies/{m_id}" not in d_url:
                    errors.append(f"URL_ID_MISMATCH: Record ID {m_id} URL does not match ID: '{d_url}'")

            # Movie identity & cross-contamination fingerprint check
            fp = m.get("record_fingerprint")
            title = m.get("title") or m.get("official_title") or ""
            lang = m.get("original_language") or ""
            year = m.get("release_year") or m.get("year") or 0
            if fp and m_id and title:
                expected_fp = hashlib.sha256(f"{m_id}:{title}:{lang}:{year}".encode("utf-8")).hexdigest()[:16]
                if fp != expected_fp:
                    errors.append(
                        f"RECORD_CROSS_CONTAMINATION: Fingerprint mismatch for movie {m_id} ('{title}')"
                    )

            # Expired OTT announcement check
            raw_status = (m.get("release_status") or "").upper()
            ott_date_str = m.get("ott_release_date")
            if raw_status in ("CONFIRMED_UPCOMING", "ANNOUNCED") and ott_date_str:
                try:
                    ott_date = date.fromisoformat(ott_date_str)
                    if ott_date < ref_time.date():
                        errors.append(
                            f"EXPIRED_OTT_ANNOUNCEMENT: Movie ID {m_id} ('{title}') has expired upcoming release date {ott_date}"
                        )
                except Exception:
                    pass

        is_valid = len(errors) == 0
        return is_valid, errors

    @classmethod
    def atomic_write(cls, manifest: CatalogueExportManifest, target_path: Path | str) -> Path:
        """Atomically serialize and write manifest to disk using a safe temporary file."""
        target = Path(target_path)
        target.parent.mkdir(parents=True, exist_ok=True)

        temp_file = target.parent / f"{target.name}.tmp.{uuid.uuid4().hex[:8]}"
        payload = manifest.to_dict()

        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())

            # Atomic rename replaces target cleanly on OS filesystem
            os.replace(temp_file, target)
            logger.info(
                "Export manifest written atomically [export_id=%s, count=%d, path=%s]",
                manifest.export_id,
                manifest.record_count,
                target,
            )
            return target
        except Exception as e:
            logger.error("Failed to write export manifest atomically: %s", e)
            if temp_file.exists():
                try:
                    temp_file.unlink()
                except OSError:
                    pass
            raise


class SafeCatalogueExportAdapter:
    """Read-only adapter consuming verified catalogue exports with strict boundary isolation."""

    def __init__(self, metadata_adapter: ReadOnlyMetadataAdapter | None = None) -> None:
        self.metadata_adapter = metadata_adapter or ReadOnlyMetadataAdapter()

    def load_and_verify_manifest(
        self,
        manifest_path: Path | str,
        max_age_days: int = MAX_EXPORT_AGE_DAYS,
        current_time: datetime | None = None,
    ) -> tuple[CatalogueExportManifest, list[VerifiedMovieMetadata], list[str]]:
        """Load manifest from disk, run integrity checks, and return validated movie records."""
        path = Path(manifest_path)
        if not path.exists():
            raise FileNotFoundError(f"Catalogue manifest not found: {path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
        except json.JSONDecodeError as e:
            raise CatalogueExportIntegrityError([f"CORRUPT_JSON_SYNTAX: Failed to parse manifest JSON: {e}"])

        is_valid, errors = CatalogueExportManager.validate_manifest_payload(
            payload, max_age_days=max_age_days, current_time=current_time
        )
        if not is_valid:
            raise CatalogueExportIntegrityError(errors)

        manifest = CatalogueExportManifest(
            schema_version=payload["schema_version"],
            export_id=payload["export_id"],
            exported_at=payload["exported_at"],
            source=payload["source"],
            record_count=payload["record_count"],
            sha256=payload["sha256"],
            movies=payload["movies"],
            environment=payload.get("environment", "production"),
        )

        accepted, held, rejected = self.metadata_adapter.batch_validate(manifest.movies)
        held_errors = [err for h in held for err in h.reasons]
        return manifest, accepted, held_errors

    @classmethod
    def check_manifest_freshness(
        cls,
        manifest_path: Path | str,
        max_age_hours: int = AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS,
        current_time: datetime | None = None,
    ) -> tuple[bool, str]:
        """Check if manifest exists, has valid JSON, and is within maximum allowed age."""
        path = Path(manifest_path)
        if not path.exists():
            return False, f"MANIFEST_NOT_FOUND: {path}"

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            exp_str = data.get("exported_at")
            if not exp_str:
                return False, "MISSING_TIMESTAMP: 'exported_at' field is missing"

            exp_dt = datetime.fromisoformat(str(exp_str))
            if exp_dt.tzinfo is None:
                exp_dt = exp_dt.replace(tzinfo=timezone.utc)

            ref_dt = current_time or datetime.now(timezone.utc)
            if ref_dt.tzinfo is None:
                ref_dt = ref_dt.replace(tzinfo=timezone.utc)

            age = ref_dt - exp_dt
            if age.total_seconds() < -600:
                return False, f"FUTURE_MANIFEST: Export timestamp {exp_dt} is in the future"

            if age > timedelta(hours=max_age_hours):
                return False, f"MANIFEST_EXPIRED: Manifest is {age.total_seconds() / 3600:.1f} hours old (max allowed: {max_age_hours}h)"

            return True, "FRESH"
        except Exception as e:
            return False, f"CORRUPT_MANIFEST: {e}"

