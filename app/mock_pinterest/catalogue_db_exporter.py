"""Production-compatible read-only movie catalogue database exporter.

Extracts verified, publicly visible movie titles and streaming metadata from OTTTracker's
relational database into an immutable, versioned CatalogueExportManifest.

Strict read-only safety guarantees:
- Enforces read-only transactions; write operations (INSERT, UPDATE, DELETE) are rejected.
- Excludes hidden, adult, and unsafe titles.
- Excludes unverified streaming claims and records with expired observation windows.
- Preserves exact canonical numeric movie IDs and official titles.
- Generates canonical public URLs: https://otttracker.in/movies/{movie_id}.
"""

from __future__ import annotations

import hashlib
import logging
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Generator

from sqlalchemy import event, text
from sqlalchemy.orm import Session, selectinload

from app.mock_pinterest.catalogue_exporter import (
    ALLOWED_EXPORT_SOURCES,
    CatalogueExportIntegrityError,
    CatalogueExportManager,
    CatalogueExportManifest,
    ExportMovieRecord,
)
from app.mock_pinterest.metadata_adapter import (
    CANONICAL_DOMAIN,
    RECOGNIZED_LANGUAGES,
    ReleaseStatus,
    canonicalize_provider,
    validate_canonical_url,
)
from app.models.genre import Genre
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability

logger = logging.getLogger(__name__)

WRITE_SQL_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "REPLACE"
}


class ReadOnlyTransactionError(Exception):
    """Raised when any mutation is attempted within a read-only export session."""
    pass


def attach_read_only_listener(session: Session) -> None:
    """Attach ORM and database-level read-only protections to a session.
    
    Protections enforced:
    1. ORM-level before_flush hook intercepting Session new/dirty/deleted collections.
    2. Connection/Cursor-level before_cursor_execute hook intercepting raw SQL DML/DDL.
    3. Database-level read-only transaction/query_only pragma where supported by the dialect.
    """
    # 1. ORM-level before_flush protection
    @event.listens_for(session, "before_flush", once=False)
    def block_flushes(sess: Session, flush_context: Any, instances: Any) -> None:
        if sess.new or sess.dirty or sess.deleted:
            raise ReadOnlyTransactionError(
                "WRITE_OPERATION_BLOCKED: Read-only transaction prohibits ORM database modifications "
                f"(new={len(sess.new)}, dirty={len(sess.dirty)}, deleted={len(sess.deleted)})"
            )

    # 2. Connection/Cursor-level protection against raw SQL writes
    bind = session.get_bind()
    if bind is not None and not getattr(bind, "_read_only_cursor_listener_attached", False):
        @event.listens_for(bind, "before_cursor_execute", once=False)
        def block_raw_sql_writes(
            conn: Any, cursor: Any, statement: str, parameters: Any, context: Any, executemany: bool
        ) -> None:
            stmt_clean = statement.strip().upper()
            first_token = stmt_clean.split()[0] if stmt_clean else ""
            if first_token in WRITE_SQL_KEYWORDS:
                raise ReadOnlyTransactionError(
                    f"RAW_SQL_WRITE_BLOCKED: {first_token} operations strictly forbidden in read-only session."
                )

        setattr(bind, "_read_only_cursor_listener_attached", True)

    # 3. Database-level read-only configuration where supported
    if bind is not None:
        dialect_name = getattr(bind.dialect, "name", "").lower()
        try:
            if dialect_name == "sqlite":
                session.execute(text("PRAGMA query_only = ON;"))
            elif dialect_name == "postgresql":
                session.execute(text("SET TRANSACTION READ ONLY;"))
        except Exception as e:
            logger.debug("Could not configure dialect query_only pragma: %s", e)


@contextmanager
def read_only_export_context(session: Session) -> Generator[Session, None, None]:
    """Context manager wrapping a session with strict read-only enforcement and automatic rollback."""
    attach_read_only_listener(session)
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.rollback()
        session.close()


class CatalogueDatabaseExporter:
    """Extracts exportable movie records from SQLAlchemy database session."""

    def __init__(
        self,
        session: Session,
        reference_date: date | None = None,
        default_territory: str = "IN",
        active_observation_days: int = 60,
        stale_threshold_days: int = 90,
        max_records: int = 500,
        query_timeout_seconds: int = 30,
        is_synthetic: bool = False,
    ) -> None:
        self.session = session
        self.reference_date = reference_date or date.today()
        self.default_territory = default_territory.upper()
        self.active_observation_days = active_observation_days
        self.stale_threshold_days = stale_threshold_days
        self.max_records = max_records
        self.query_timeout_seconds = query_timeout_seconds
        self.is_synthetic = is_synthetic
        attach_read_only_listener(self.session)

    def fetch_exportable_movies(self) -> list[ExportMovieRecord]:
        """Query catalogue database for publicly visible, verified movie streaming records."""
        # Query movies with eager loading, query timeout, and bounded pagination
        query = (
            self.session.query(Movie)
            .options(
                selectinload(Movie.genres),
                selectinload(Movie.languages),
                selectinload(Movie.ott_availabilities),
            )
            .filter(Movie.safety_public_visibility != "HIDDEN")
            .filter(Movie.adult.is_(False))
            .order_by(Movie.id)
            .execution_options(timeout=self.query_timeout_seconds)
            .limit(self.max_records)
        )
        movies = query.all()

        ref_dt = datetime.combine(self.reference_date, datetime.min.time(), tzinfo=timezone.utc)
        active_obs_cutoff = ref_dt - timedelta(days=self.active_observation_days)
        stale_cutoff = ref_dt - timedelta(days=self.stale_threshold_days)

        export_records: list[ExportMovieRecord] = []

        for movie in movies:
            # 1. Official title check
            title = (movie.title or movie.original_title or "").strip()
            if not title:
                logger.warning("Skipping movie ID %s: Missing official title", movie.id)
                continue

            # 2. Language check
            lang = (movie.original_language or "").strip().lower()
            if not lang or lang not in RECOGNIZED_LANGUAGES:
                logger.debug("Skipping movie ID %s (%s): Unrecognized language '%s'", movie.id, title, lang)
                continue

            # 3. Genres check
            genres = [g.name.strip() for g in movie.genres if g.name and g.name.strip()]
            if not genres:
                logger.debug("Skipping movie ID %s (%s): No genre classifications", movie.id, title)
                continue

            # 4. Release year
            rel_date = movie.theatrical_release_date or movie.release_date
            year = rel_date.year if rel_date else None
            if not year or year < 1950 or year > self.reference_date.year + 3:
                logger.debug("Skipping movie ID %s (%s): Invalid release year %s", movie.id, title, year)
                continue

            # 5. Filter valid OTT availability records for territory
            valid_availabilities: list[OttAvailability] = []
            for avail in movie.ott_availabilities:
                if (avail.country or "").upper() != self.default_territory:
                    continue
                if (avail.verification_status or "").upper() != "VERIFIED":
                    continue
                if not avail.verified_at and not avail.last_checked:
                    continue
                valid_availabilities.append(avail)

            if not valid_availabilities:
                continue

            # Check for multiple conflicting distinct platforms
            distinct_providers = {
                canonicalize_provider(a.provider) for a in valid_availabilities if a.provider
            }
            distinct_providers.discard(None)
            if len(distinct_providers) > 1:
                logger.warning(
                    "Skipping movie ID %s (%s): Conflicting providers %s without multi-platform approval",
                    movie.id,
                    title,
                    sorted(distinct_providers),
                )
                continue

            # Select primary availability record
            avail = valid_availabilities[0]
            canonical_platform = canonicalize_provider(avail.provider)
            if not canonical_platform:
                logger.debug("Skipping movie ID %s (%s): Unrecognized provider '%s'", movie.id, title, avail.provider)
                continue

            # 6. Verification timestamp & observation window
            verified_dt = avail.verified_at or avail.last_checked
            if verified_dt.tzinfo is None:
                verified_dt = verified_dt.replace(tzinfo=timezone.utc)

            ott_date = avail.ott_release_date
            raw_status = (avail.status or avail.release_state or "streaming").strip().lower()

            # Rule: If OTT date is in the past, require verified observation within active window
            if ott_date and ott_date <= self.reference_date:
                if verified_dt < active_obs_cutoff:
                    logger.debug(
                        "Skipping movie ID %s (%s): Expired observation window (last verified %s)",
                        movie.id,
                        title,
                        verified_dt.date(),
                    )
                    continue

            # Rule: If claimed upcoming/announced, but OTT date is in past -> skip expired announcement
            if raw_status in ("confirmed_upcoming", "announced", "upcoming") and ott_date and ott_date <= self.reference_date:
                logger.debug(
                    "Skipping movie ID %s (%s): Expired upcoming announcement date %s",
                    movie.id,
                    title,
                    ott_date,
                )
                continue

            # Rule: If confirmed upcoming, but no OTT date -> skip unconfirmed date
            if raw_status in ("confirmed_upcoming", "upcoming") and not ott_date:
                logger.debug(
                    "Skipping movie ID %s (%s): Confirmed upcoming status missing release date",
                    movie.id,
                    title,
                )
                continue

            # Determine accurate release status
            if ott_date:
                if ott_date <= self.reference_date:
                    resolved_status = ReleaseStatus.STREAMING_NOW.value
                else:
                    resolved_status = ReleaseStatus.CONFIRMED_UPCOMING.value
            elif raw_status in ("available", "streaming"):
                resolved_status = ReleaseStatus.STREAMING_NOW.value
            elif raw_status in ("announced", "rumor"):
                resolved_status = ReleaseStatus.ANNOUNCED.value
            else:
                resolved_status = ReleaseStatus.CONFIRMED_UPCOMING.value

            # 7. Destination URL: Strictly canonical numeric ID
            dest_url = f"https://{CANONICAL_DOMAIN}/movies/{movie.id}"
            is_valid_url, url_err = validate_canonical_url(dest_url)
            if not is_valid_url:
                logger.error("Invalid constructed URL for movie ID %s: %s", movie.id, url_err)
                continue

            # 8. Rating handling: Never invent ratings; require >= 50 votes
            vote_avg: float | None = None
            vote_cnt: int | None = None
            if movie.vote_count is not None and movie.vote_count >= 50 and movie.vote_average:
                try:
                    f_val = float(movie.vote_average)
                    if 1.0 <= f_val <= 10.0:
                        vote_avg = round(f_val, 1)
                        vote_cnt = int(movie.vote_count)
                except (ValueError, TypeError):
                    vote_avg = None
                    vote_cnt = None

            # 9. Movie identity fingerprint to eliminate cross-record contamination
            fp = hashlib.sha256(f"{movie.id}:{title}:{lang}:{year}".encode("utf-8")).hexdigest()[:16]

            record = ExportMovieRecord(
                movie_id=movie.id,
                title=title,
                original_language=lang,
                release_year=year,
                genres=genres,
                ott_platform=canonical_platform,
                streaming_territory=self.default_territory,
                release_status=resolved_status,
                destination_url=dest_url,
                verified_at=verified_dt.isoformat(),
                ott_release_date=ott_date.isoformat() if ott_date else None,
                theatrical_release_date=rel_date.isoformat() if rel_date else None,
                vote_average=vote_avg,
                vote_count=vote_cnt,
                tmdb_id=movie.tmdb_id,
                verification_status="VERIFIED",
                confidence=float(avail.confidence or 100.0),
                overview=movie.overview or "",
                is_synthetic=self.is_synthetic,
                record_fingerprint=fp,
            )
            export_records.append(record)

        return export_records

    def export_to_manifest_file(
        self,
        target_path: Path | str,
        export_id: str | None = None,
        source: str = "otttracker_catalogue",
    ) -> Path:
        """Fetch verified records and atomically write manifest to target path."""
        if self.is_synthetic and source == "production_verified":
            raise ValueError(
                "SYNTHETIC_FIXTURE_IS_NOT_PRODUCTION_VERIFIED: Synthetic fixtures cannot be exported as production_verified."
            )

        records = self.fetch_exportable_movies()
        manifest = CatalogueExportManager.create_manifest(
            records=records,
            source=source,
            export_id=export_id,
            exported_at=datetime.combine(self.reference_date, datetime.min.time(), tzinfo=timezone.utc),
            is_synthetic=self.is_synthetic,
        )
        written_path = CatalogueExportManager.atomic_write(manifest, target_path)
        logger.info(
            "Export completed successfully: %d movies exported to %s (SHA-256: %s)",
            len(records),
            written_path,
            manifest.sha256,
        )
        return written_path
