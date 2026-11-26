"""Bounded movie reconciliation. Dry runs never persist decisions or checkpoints.

Date-free Discover is a rotating, popularity-ranked sampling feed (500-page
ceiling), not a complete undated catalogue. The movie-only daily ID export adds
an ascending ID sweep without date, language, country or popularity filters.
Neither TMDB IDs nor popularity are interpreted as announcement dates.
"""

from __future__ import annotations

import gzip
import heapq
import json
import logging
import re
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone

import httpx
from sqlalchemy import text

from app.config.settings import settings
from app.core.secrets import sanitize_error
from app.models.discovery import MovieDiscoveryCandidate, MovieDiscoveryRun
from app.models.movie import Movie
from app.models.movie_metadata import AlternativeTitle, ExternalId, MovieCredit
from app.models.operations import OperationState
from app.services.languages import LANGUAGE_CONFIG, normalize_language_code
from app.services.movie_discovery import (
    MovieDiscoveryService,
    _normalized_title,
    _parse_date,
)
from app.services.notification_service import NotificationService
from app.services.tmdb.client import TMDbClient, TMDbRequestError

log = logging.getLogger(__name__)
OPERATION = "movies.missing_reconciliation"
LOCK_ID = 7241001541720
_test_lock = threading.Lock()


class RequestBudgetExceeded(RuntimeError):
    pass


class BoundedClient(TMDbClient):
    """One HTTP attempt per request; failed IDs are retried by later runs."""

    def __init__(self, maximum=None):
        super().__init__(
            request_delay=settings.MOVIE_RECONCILIATION_REQUEST_DELAY, max_retries=1
        )
        self.maximum = maximum or settings.MOVIE_RECONCILIATION_MAX_REQUESTS
        self.requests = 0

    def get(self, endpoint, **params):
        if self.requests >= self.maximum:
            raise RequestBudgetExceeded("TMDB request budget exhausted")
        self.requests += 1
        return super().get(endpoint, **params)


@contextmanager
def reconciliation_lock(db):
    """Dedicated PG session keeps the lock across ingestion/checkpoint commits.

    A process death releases the lock with the connection. No expiring lease
    permits a slow runner to overlap a successor. SQLite fallback is test-only.
    """
    if db.get_bind().dialect.name == "postgresql":
        with db.get_bind().connect() as connection:
            acquired = connection.execute(
                text("select pg_try_advisory_lock(:key)"), {"key": LOCK_ID}
            ).scalar()
            connection.commit()
            try:
                yield bool(acquired)
            finally:
                if acquired:
                    connection.execute(
                        text("select pg_advisory_unlock(:key)"), {"key": LOCK_ID}
                    )
                    connection.commit()
    else:
        acquired = _test_lock.acquire(blocking=False)
        try:
            yield acquired
        finally:
            if acquired:
                _test_lock.release()


def export_ids(cursor: int, limit: int, export_date: date | None = None):
    """Read a complete, bounded gzip stream; return the next IDs above cursor.

    Streaming uses a temporary compressed file deleted on exit. Selecting the
    smallest IDs above the cursor makes progress independent of export ordering.
    A changed/new ID below the cursor is picked up on the next complete sweep.
    """
    export_date = export_date or (datetime.now(timezone.utc).date() - timedelta(days=1))
    url = f"https://files.tmdb.org/p/exports/movie_ids_{export_date:%m_%d_%Y}.json.gz"
    picked = []
    downloaded = expanded = rows = 0
    with tempfile.TemporaryFile() as compressed, httpx.Client(
        timeout=30, follow_redirects=False
    ) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            for chunk in response.iter_bytes():
                downloaded += len(chunk)
                if downloaded > settings.MOVIE_RECONCILIATION_EXPORT_MAX_BYTES:
                    raise RuntimeError("Movie export exceeds compressed byte budget")
                compressed.write(chunk)
        compressed.seek(0)
        with gzip.GzipFile(fileobj=compressed) as source:
            while line := source.readline(1048577):
                expanded += len(line)
                if (
                    len(line) > 1048576
                    or expanded
                    > settings.MOVIE_RECONCILIATION_EXPORT_MAX_EXPANDED_BYTES
                ):
                    raise RuntimeError("Movie export exceeds expanded byte budget")
                item = json.loads(line)
                rows += 1
                ident = item.get("id")
                if (
                    not isinstance(ident, int)
                    or ident <= cursor
                    or item.get("adult")
                    or item.get("video")
                ):
                    continue
                entry = (-ident, json.dumps(item))
                if len(picked) < limit:
                    heapq.heappush(picked, entry)
                elif ident < -picked[0][0]:
                    heapq.heapreplace(picked, entry)
    items = [json.loads(raw) for _, raw in sorted(picked, reverse=True)]
    return items, {
        "url": url,
        "compressed_bytes": downloaded,
        "expanded_bytes": expanded,
        "rows": rows,
    }


class MovieReconciliationService:
    def __init__(self, db, *, client=None, export_loader=export_ids):
        self.db = db
        self.client = client or BoundedClient()
        self.export_loader = export_loader
        self.languages = tuple(x.code for x in LANGUAGE_CONFIG if x.enabled)

    @staticmethod
    def _recent(candidate, now):
        if not candidate or not candidate.last_seen_at:
            return False
        checked = candidate.last_seen_at
        if checked.tzinfo is None:
            checked = checked.replace(tzinfo=timezone.utc)
        cooldown = (
            timedelta(hours=1)
            if candidate.status == "FAILED"
            else timedelta(days=settings.MOVIE_RECONCILIATION_RECHECK_DAYS)
        )
        return checked > now - cooldown

    def _index(self):
        self.local = {
            m.id: m
            for m in self.db.query(
                Movie.id,
                Movie.tmdb_id,
                Movie.title,
                Movie.original_title,
                Movie.original_language,
                Movie.release_date,
            )
        }
        self.by_tmdb = {m.tmdb_id: m.id for m in self.local.values() if m.tmdb_id}
        self.by_imdb = {
            x.external_id: x.movie_id
            for x in self.db.query(ExternalId).filter(ExternalId.provider == "imdb")
        }
        self.names = {}
        for m in self.local.values():
            for value in (m.title, m.original_title):
                name = _normalized_title(value)
                if name:
                    self.names.setdefault(
                        (normalize_language_code(m.original_language), name), set()
                    ).add(m.id)
        for alt in self.db.query(AlternativeTitle.movie_id, AlternativeTitle.title):
            m = self.local.get(alt.movie_id)
            if m:
                name = _normalized_title(alt.title)
                if name:
                    self.names.setdefault(
                        (normalize_language_code(m.original_language), name), set()
                    ).add(m.id)

    def decide(self, payload):
        ident = payload.get("id")
        if ident in self.by_tmdb:
            return "EXISTING", "TMDB ID", self.by_tmdb[ident]
        imdb = (payload.get("external_ids") or {}).get("imdb_id") or payload.get(
            "imdb_id"
        )
        if imdb and imdb in self.by_imdb:
            return (
                "NEEDS_REVIEW",
                "IMDb identity belongs to a different TMDB record",
                self.by_imdb[imdb],
            )
        language = normalize_language_code(payload.get("original_language"))
        if language not in self.languages:
            return "FILTERED", "Unsupported original language", None
        if not isinstance(ident, int) or not (
            payload.get("title") or payload.get("original_title")
        ):
            return "FILTERED", "Invalid movie identity/title", None
        if (
            payload.get("media_type") not in (None, "movie")
            or "first_air_date" in payload
        ):
            return "TV_SERIES", "TV entry excluded", None
        if payload.get("adult") or payload.get("video"):
            return "FILTERED", "Adult/video entry excluded", None
        if 0 < int(payload.get("runtime") or 0) < 40:
            return (
                "FILTERED",
                "Short runtime excluded by existing feature-film policy",
                None,
            )
        if imdb and not re.fullmatch(r"tt\d{5,12}", str(imdb)):
            return "NEEDS_REVIEW", "Invalid IMDb identifier", None
        release = _parse_date(payload.get("release_date"))
        if payload.get("release_date") and release is None:
            return "NEEDS_REVIEW", "Malformed release date", None
        credits = payload.get("credits") or {}
        # Missing dates/status are permitted only with corroborating metadata.
        evidence = sum(
            [
                bool(payload.get("poster_path")),
                bool(imdb),
                bool(payload.get("production_companies")),
                bool(credits.get("crew")),
                len(credits.get("cast") or []) >= 2,
                len(str(payload.get("overview") or "").strip()) >= 40,
            ]
        )
        if evidence < 3 or not (
            imdb or credits.get("crew") or payload.get("production_companies")
        ):
            return "NEEDS_REVIEW", "Insufficient corroborating movie metadata", None
        names = [payload.get("title"), payload.get("original_title")]
        names += [
            x.get("title")
            for x in (payload.get("alternative_titles") or {}).get("titles", [])
        ]
        conflicts = set().union(
            *(self.names.get((language, _normalized_title(n)), set()) for n in names)
        )
        new_directors = {
            x.get("id") for x in credits.get("crew", []) if x.get("job") == "Director"
        }
        for local_id in sorted(conflicts):
            m = self.local[local_id]
            if release and m.release_date and release.year != m.release_date.year:
                continue
            local_imdb = {i for i, mid in self.by_imdb.items() if mid == local_id}
            from app.models.movie_metadata import Person

            old_directors = {
                row[0]
                for row in self.db.query(Person.tmdb_id)
                .join(MovieCredit, MovieCredit.person_id == Person.id)
                .filter(MovieCredit.movie_id == local_id, MovieCredit.job == "Director")
            } - {None}
            # Distinct provider identities and distinct directors disambiguate
            # the undated Odiyan from the 2018 film. Title alone never merges.
            if (
                imdb
                and local_imdb
                and imdb not in local_imdb
                and new_directors
                and old_directors
                and new_directors.isdisjoint(old_directors)
            ):
                continue
            return (
                "NEEDS_REVIEW",
                "Original/alternate title conflict with uncertain year or identity",
                local_id,
            )
        return (
            "ELIGIBLE",
            "Corroborated movie identity; no local identifier/title conflict",
            None,
        )

    def run(self, *, dry_run=True):
        started = time.monotonic()
        now = datetime.now(timezone.utc)
        report = {
            "dry_run": dry_run,
            "status": "COMPLETE",
            "languages": list(self.languages),
            "decisions": [],
            "counts": {},
            "api_failures": 0,
            "retries": 0,
            "imports": 0,
            "export": {},
            "scope": "bounded sample, not catalogue totals",
        }
        with reconciliation_lock(self.db) as acquired:
            if not acquired:
                return {**report, "status": "ALREADY_RUNNING"}
            self._index()
            state = self.db.query(OperationState).filter_by(name=OPERATION).first()
            checkpoint = dict(state.details or {}) if state else {}
            cursors = dict(checkpoint.get("pages") or {})
            language_start = int(checkpoint.get("language_index") or 0) % len(
                self.languages
            )
            seen = set()
            processed = 0
            run = None
            if not dry_run:
                if not state:
                    state = OperationState(name=OPERATION, status="RUNNING", details={})
                    self.db.add(state)
                run = MovieDiscoveryRun(
                    run_type="RECONCILIATION",
                    slot="AD_HOC",
                    status="RUNNING",
                    started_at=now,
                    window_start=now.date(),
                    window_end=now.date(),
                    languages=list(self.languages),
                    language_stats={},
                    source_stats={},
                    trigger_type="AUTOMATED_SCHEDULE",
                    initiated_by=OPERATION,
                )
                self.db.add(run)
                self.db.commit()

            def save():
                if dry_run:
                    return
                state.details = {**checkpoint, "pages": dict(cursors), "report": report}
                state.status = report["status"]
                self.db.commit()

            def consume(item, source):
                nonlocal processed
                ident = item.get("id")
                if not isinstance(ident, int) or isinstance(ident, bool) or ident <= 0:
                    report["decisions"].append(
                        {
                            "tmdb_id": None,
                            "source": source,
                            "status": "FILTERED",
                            "reason": "Source entry has no valid movie ID",
                        }
                    )
                    report["counts"]["FILTERED"] = (
                        report["counts"].get("FILTERED", 0) + 1
                    )
                    return
                if ident in seen:
                    report["counts"]["DUPLICATE_SOURCE"] = (
                        report["counts"].get("DUPLICATE_SOURCE", 0) + 1
                    )
                    return
                if processed >= settings.MOVIE_RECONCILIATION_BATCH_SIZE:
                    raise RequestBudgetExceeded("Candidate batch exhausted")
                seen.add(ident)
                processed += 1
                decision = {
                    "tmdb_id": ident,
                    "title": item.get("title") or item.get("original_title"),
                    "source": source,
                }
                candidate = (
                    self.db.query(MovieDiscoveryCandidate)
                    .filter_by(source="tmdb", external_key=str(ident))
                    .first()
                )
                payload = None
                retry = False
                if ident in self.by_tmdb:
                    status, reason, local = "EXISTING", "TMDB ID", self.by_tmdb[ident]
                elif candidate and candidate.status in {
                    "IGNORED",
                    "DUPLICATE",
                    "TV_SERIES",
                    "WRONG_LANGUAGE",
                }:
                    status, reason, local = (
                        candidate.status,
                        candidate.match_reason or "Admin disposition preserved",
                        candidate.matched_movie_id,
                    )
                elif self._recent(candidate, now):
                    status, reason, local = (
                        "RECENT",
                        "Recently checked; cooldown",
                        candidate.matched_movie_id,
                    )
                else:
                    retry = bool(candidate and candidate.status == "FAILED")
                    report["retries"] += int(retry)
                    try:
                        payload = self.client.get(
                            f"/movie/{ident}",
                            append_to_response="credits,external_ids,images,keywords,release_dates,alternative_titles,videos",
                        )
                        if payload.get("id") != ident:
                            raise RuntimeError("Provider returned a different movie ID")
                        decision["title"] = payload.get("title") or payload.get(
                            "original_title"
                        )
                        status, reason, local = self.decide(payload)
                    except RequestBudgetExceeded:
                        seen.remove(ident)
                        processed -= 1
                        raise
                    except Exception as exc:
                        status, reason, local = "FAILED", sanitize_error(exc), None
                        if isinstance(exc, TMDbRequestError) and exc.permanent:
                            status = "FILTERED"
                        else:
                            report["api_failures"] += 1
                        if isinstance(exc, TMDbRequestError) and exc.status_code == 429:
                            report["status"] = "RATE_LIMITED"
                if (
                    status == "ELIGIBLE"
                    and not dry_run
                    and report["imports"] < settings.MOVIE_RECONCILIATION_MAX_IMPORTS
                ):
                    status = MovieDiscoveryService(
                        self.db, enqueue_imports=False, cache_artwork=False
                    )._process_tmdb_candidate(
                        run.id,
                        normalize_language_code(payload["original_language"]),
                        payload,
                        verified_payload=payload,
                        catalogue_only=True,
                    )
                    candidate = (
                        self.db.query(MovieDiscoveryCandidate)
                        .filter_by(source="tmdb", external_key=str(ident))
                        .one()
                    )
                    local = candidate.matched_movie_id
                    reason = (
                        candidate.match_reason
                        if status != "FAILED"
                        else candidate.last_error
                    )
                    report["imports"] += int(status == "IMPORTED")
                    if status == "IMPORTED":
                        self._index()
                elif (
                    not dry_run
                    and status != "RECENT"
                    and not (
                        candidate
                        and candidate.status
                        in {"IGNORED", "DUPLICATE", "TV_SERIES", "WRONG_LANGUAGE"}
                    )
                ):
                    service = MovieDiscoveryService(
                        self.db, enqueue_imports=False, cache_artwork=False
                    )
                    p = payload or item
                    candidate = service._candidate(
                        run_id=run.id,
                        source="tmdb",
                        external_key=str(ident),
                        title=str(p.get("title") or p.get("original_title") or ident),
                        original_title=p.get("original_title"),
                        language=normalize_language_code(p.get("original_language")),
                        release_date=_parse_date(p.get("release_date")),
                        tmdb_id=ident,
                        now=now,
                    )
                    candidate.imdb_id = (p.get("external_ids") or {}).get("imdb_id")
                    service._mark(
                        candidate,
                        "DISCOVERED" if status == "ELIGIBLE" else status,
                        local,
                        (
                            100
                            if status == "EXISTING"
                            else 85 if status == "NEEDS_REVIEW" else 0
                        ),
                        str(reason),
                    )
                    if status == "FAILED":
                        candidate.last_error = reason
                        self.db.commit()
                decision.update(
                    status=status, reason=reason, local_movie_id=local, retry=retry
                )
                report["decisions"].append(decision)
                report["counts"][status] = report["counts"].get(status, 0) + 1
                save()
                if report["status"] == "RATE_LIMITED":
                    raise RequestBudgetExceeded("Provider rate limited; defer")

            def load_source(name, loader):
                try:
                    return loader()
                except RequestBudgetExceeded:
                    raise
                except Exception as exc:
                    reason = sanitize_error(exc)
                    report["api_failures"] += 1
                    report["status"] = "PARTIAL"
                    report["error"] = reason
                    report.setdefault("source_errors", []).append(
                        {"source": name, "reason": reason}
                    )
                    status = getattr(exc, "status_code", None) or getattr(
                        getattr(exc, "response", None), "status_code", None
                    )
                    if status == 429:
                        report["status"] = "RATE_LIMITED"
                        raise RequestBudgetExceeded("Source rate limited; defer")
                    return None

            try:
                # Failed/pending IDs receive bounded attention before new sources.
                pending = (
                    self.db.query(MovieDiscoveryCandidate)
                    .filter(
                        MovieDiscoveryCandidate.status.in_(["FAILED", "DISCOVERED"])
                    )
                    .order_by(MovieDiscoveryCandidate.last_seen_at)
                    .limit(max(1, settings.MOVIE_RECONCILIATION_BATCH_SIZE // 8))
                    .all()
                )
                for c in pending:
                    consume({"id": c.tmdb_id, "title": c.title}, "retry")
                # Recent changes are movie-only, not a guaranteed announcement feed.
                lookback = max(1, min(14, settings.MOVIE_RECONCILIATION_LOOKBACK_DAYS))
                changes_page = int(checkpoint.get("changes_page") or 1)
                changes = load_source(
                    "movie_changes",
                    lambda: self.client.get(
                        "/movie/changes",
                        start_date=(now.date() - timedelta(days=lookback)).isoformat(),
                        end_date=now.date().isoformat(),
                        page=changes_page,
                    ),
                )
                changes_start = int(checkpoint.get("changes_offset") or 0)
                for item_index, item in enumerate((changes or {}).get("results") or []):
                    if item_index < changes_start:
                        continue
                    if item_index >= changes_start + max(
                        1, settings.MOVIE_RECONCILIATION_BATCH_SIZE // 4
                    ):
                        break
                    if not item.get("adult"):
                        consume(item, "movie_changes")
                    checkpoint["changes_offset"] = item_index + 1
                    save()
                if changes is not None and int(
                    checkpoint.get("changes_offset") or 0
                ) >= len(changes.get("results") or []):
                    checkpoint["changes_page"] = (
                        changes_page + 1
                        if changes_page < min(500, int(changes.get("total_pages") or 1))
                        else 1
                    )
                    checkpoint["changes_offset"] = 0
                save()
                # Give the all-ID sweep a reserved share so Discover never starves it.
                if settings.MOVIE_RECONCILIATION_EXPORT_ENABLED:
                    cursor = int(checkpoint.get("export_cursor") or 0)
                    exported = load_source(
                        "movie_id_export",
                        lambda: self.export_loader(
                            cursor,
                            max(1, settings.MOVIE_RECONCILIATION_BATCH_SIZE // 4),
                        ),
                    )
                    items, report["export"] = (
                        exported if exported is not None else ([], {})
                    )
                    for item in items:
                        consume(item, "movie_id_export")
                        checkpoint["export_cursor"] = item["id"]
                        save()
                    if exported is not None and not items:
                        checkpoint["export_cursor"] = 0
                        save()
                for offset in range(len(self.languages)):
                    index = (language_start + offset) % len(self.languages)
                    language = self.languages[index]
                    checkpoint["language_index"] = index
                    save()
                    for _ in range(
                        max(1, settings.MOVIE_RECONCILIATION_PAGES_PER_LANGUAGE)
                    ):
                        page = int(cursors.get(language) or 1)
                        feed = load_source(
                            "date_free_discover:" + language,
                            lambda: self.client.get(
                                "/discover/movie",
                                with_original_language=language,
                                include_adult=False,
                                include_video=False,
                                sort_by="popularity.desc",
                                page=page,
                            ),
                        )
                        if feed is None:
                            checkpoint["language_index"] = (index + 1) % len(
                                self.languages
                            )
                            save()
                            break
                        offsets = dict(checkpoint.get("offsets") or {})
                        for item_index, item in enumerate(feed.get("results") or []):
                            if item_index < int(offsets.get(language) or 0):
                                continue
                            consume(item, "date_free_discover:" + language)
                            offsets[language] = item_index + 1
                            checkpoint["offsets"] = dict(offsets)
                            save()
                        offsets[language] = 0
                        checkpoint["offsets"] = dict(offsets)
                        cursors[language] = (
                            page + 1
                            if page < min(500, int(feed.get("total_pages") or 1))
                            else 1
                        )
                        checkpoint["language_index"] = (index + 1) % len(self.languages)
                        save()
            except RequestBudgetExceeded:
                if report["status"] == "COMPLETE":
                    report["status"] = "BOUNDED"
            except Exception as exc:
                self.db.rollback()
                report["status"] = "PARTIAL"
                report["api_failures"] += 1
                report["error"] = sanitize_error(exc)
            report["requests"] = getattr(self.client, "requests", None)
            report["checkpoint"] = {**checkpoint, "pages": dict(cursors)}
            report["duration_seconds"] = round(time.monotonic() - started, 3)
            report["candidates"] = processed
            if not dry_run:
                run.status = (
                    "PARTIAL"
                    if report["api_failures"] or report["counts"].get("FAILED")
                    else "COMPLETE"
                )
                run.completed_at = datetime.now(timezone.utc)
                run.candidates_discovered = processed
                run.already_existing = report["counts"].get("EXISTING", 0)
                run.new_movies_imported = report["imports"]
                run.needs_review = report["counts"].get("NEEDS_REVIEW", 0)
                run.failed = report["counts"].get("FAILED", 0)
                run.language_stats = {"reconciliation": report["counts"]}
                run.source_stats = {"reconciliation": report}
                last_error = report.get("error") or next(
                    (
                        d["reason"]
                        for d in reversed(report["decisions"])
                        if d["status"] == "FAILED"
                    ),
                    None,
                )
                run.last_error = last_error
                state.last_error = last_error
                if run.status == "COMPLETE":
                    state.last_success_at = run.completed_at
                else:
                    state.last_failure_at = run.completed_at
                save()
                if (
                    report["imports"]
                    or run.needs_review
                    or report["api_failures"]
                    or run.failed
                ):
                    NotificationService(self.db).notify(
                        f"Movie reconciliation: {processed} checked, {run.already_existing} local, {report['imports']} imported, {run.needs_review} review, {run.failed} failed, {report['api_failures']} API failures; {report['duration_seconds']}s.",
                        "high" if report["api_failures"] or run.failed else "info",
                        OPERATION,
                        1440,
                        channels=["discord"],
                    )
            log.info(
                "Movie reconciliation summary: %s",
                json.dumps({k: v for k, v in report.items() if k != "decisions"}),
            )
            return report
