"""Bounded series jobs, separate queue/checkpoints; no work on module import.

One advisory lease per batch on an autocommit connection (not a transaction
held around network I/O). Each entity plus durable checkpoint commits atomically.
No raw exception/payload is persisted on failure. Retrying resumes committed work.
"""

import hashlib
import json
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import or_, text
from app.config.settings import settings
from app.models.series import SeriesEpisode, SeriesIngestRun, SeriesSeason
from app.models.tv_show import TVShow
from app.services.series_ingestion import apply_bundle, fetch_bundle
from app.services.tmdb.client import TMDbClient, TMDbRequestError

KINDS = {
    "announcements",
    "season_premieres",
    "upcoming_episodes",
    "recent_episodes",
    "metadata",
    "availability",
    "artwork",
    "status",
}


class SeriesDeferred(RuntimeError):
    pass


def refresh_candidates(db, kind, after_id, limit):
    """Bounded reason-specific scans; returning shows cover unknown/new episodes."""
    query = db.query(TVShow.tmdb_id, TVShow.id).filter(TVShow.id > after_id)
    today = datetime.now(timezone.utc).date()
    returning = TVShow.status.in_(["Returning Series", "In Production", "Planned"])
    if kind == "artwork":
        query = query.filter(
            or_(TVShow.poster_path.is_(None), TVShow.backdrop_path.is_(None))
        )
    elif kind in {"upcoming_episodes", "recent_episodes"}:
        lo, hi = (
            (today, today + timedelta(days=14))
            if kind == "upcoming_episodes"
            else (today - timedelta(days=14), today)
        )
        nearby = (
            db.query(SeriesEpisode.id)
            .join(SeriesSeason)
            .filter(
                SeriesSeason.tv_show_id == TVShow.id,
                SeriesEpisode.air_date.between(lo, hi),
            )
            .exists()
        )
        query = query.filter(or_(returning, nearby))
    elif kind in {"season_premieres", "status"}:
        query = query.filter(or_(returning, TVShow.status.is_(None)))
    return query.order_by(TVShow.id).limit(limit).all()


def enabled():
    return settings.SERIES_INGESTION_ENABLED and bool(
        settings.SERIES_SOURCE_RIGHTS_REFERENCE.strip()
    )


@contextmanager
def lease(engine, key):
    if engine.dialect.name != "postgresql":
        raise SeriesDeferred("PostgreSQL coordination required")
    lock_id = int.from_bytes(
        hashlib.sha256(key.encode()).digest()[:8], "big", signed=True
    )
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        acquired = connection.execute(
            text("SELECT pg_try_advisory_lock(:key)"), {"key": lock_id}
        ).scalar()
        if not acquired:
            raise SeriesDeferred("Series job already running")
        try:
            yield
        finally:
            connection.execute(
                text("SELECT pg_advisory_unlock(:key)"), {"key": lock_id}
            )


def quota(session_factory):
    """Shared across all series processes; strict UTC day allowance + spacing.

    Every physical attempt reserves quota (transport retry disabled). Movie
    transports remain unchanged; combined account allowance is a release gate.
    """

    def reserve():
        now = datetime.now(timezone.utc)
        key = "series:quota:" + now.date().isoformat()
        with session_factory() as db, db.begin():
            db.execute(text("SELECT pg_advisory_xact_lock(73420402)"))
            row = db.query(SeriesIngestRun).filter_by(idempotency_key=key).one_or_none()
            if row is None:
                row = SeriesIngestRun(
                    source="tmdb_tv",
                    job_kind="quota",
                    idempotency_key=key,
                    status="ACTIVE",
                    counters={"requests": 0},
                    checkpoint={},
                )
                db.add(row)
                db.flush()
            count = row.counters["requests"]
            previous = (row.checkpoint or {}).get("last_request")
            if count >= settings.SERIES_SOURCE_DAILY_REQUESTS:
                raise SeriesDeferred("Series source budget exhausted")
            if (
                previous
                and (now - datetime.fromisoformat(previous)).total_seconds() < 0.20
            ):
                raise SeriesDeferred("Series shared rate admission deferred")
            row.counters = {"requests": count + 1}
            row.checkpoint = {"last_request": now.isoformat()}

    return reserve


def discover(client, reserve, *, page=1, origin=None, language=None):
    if not enabled() or type(page) is not int or not 1 <= page <= 500:
        raise ValueError("Disabled or invalid bounded series discovery")
    import re

    if origin is not None and not re.fullmatch("[A-Z]{2}", origin):
        raise ValueError("Invalid discovery country")
    if language is not None and not re.fullmatch("[a-z]{2,3}", language):
        raise ValueError("Invalid discovery language")
    reserve()
    params = {
        "page": page,
        "include_adult": "false",
        "include_null_first_air_dates": "true",
        "sort_by": "popularity.desc",
    }
    if origin:
        params["with_origin_country"] = origin
    if language:
        params["with_original_language"] = language
    data = client.get("/discover/tv", **params)
    results = data.get("results")
    if not isinstance(results, list) or len(results) > 20:
        raise ValueError("Invalid discovery response")
    ids = list(
        dict.fromkeys(
            x["id"] for x in results if type(x.get("id")) is int and x["id"] > 0
        )
    )
    return ids, min(int(data.get("total_pages", 1)), 500)


def run_batch(
    session_factory, client, reserve, *, ids, job_key, kind="metadata", season_offset=0
):
    if not enabled():
        return {"status": "DISABLED"}
    if (
        kind not in KINDS
        or not isinstance(job_key, str)
        or not 1 <= len(job_key) <= 96
        or not isinstance(ids, list)
        or not 1 <= len(ids) <= settings.SERIES_IMPORT_BATCH_SIZE
        or any(type(x) is not int or x <= 0 for x in ids)
        or len(set(ids)) != len(ids)
        or type(season_offset) is not int
        or season_offset < 0
    ):
        raise ValueError("Invalid bounded series batch")
    if kind == "availability" and not (
        settings.SERIES_AVAILABILITY_ENABLED
        and settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
    ):
        return {"status": "DISABLED"}
    spec = {
        "ids": ids,
        "kind": kind,
        "season_offset": season_offset,
        "max_seasons": settings.SERIES_IMPORT_SEASONS,
        "rights": settings.SERIES_SOURCE_RIGHTS_REFERENCE,
        "availability_rights": (
            settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
            if kind == "availability"
            else None
        ),
    }
    with session_factory() as db:
        engine = db.get_bind()
    with lease(engine, "series:batch:" + job_key):
        with session_factory() as db, db.begin():
            job = (
                db.query(SeriesIngestRun)
                .filter_by(idempotency_key=job_key)
                .one_or_none()
            )
            if job is None:
                job = SeriesIngestRun(
                    source="tmdb_tv",
                    job_kind="batch:" + kind,
                    idempotency_key=job_key,
                    status="RUNNING",
                    checkpoint={"spec": spec, "completed": 0, "windows": {}},
                    counters={},
                )
                db.add(job)
                db.flush()
            if (job.checkpoint or {}).get("spec") != spec:
                raise ValueError("Batch idempotency conflict")
            if job.status == "COMPLETE":
                return {"status": "COMPLETE", "completed": len(ids)}
            job_id, done = job.id, job.checkpoint["completed"]
        try:
            for index in range(done, len(ids)):
                bundle = fetch_bundle(
                    client,
                    ids[index],
                    rights_reference=settings.SERIES_SOURCE_RIGHTS_REFERENCE,
                    reserve_quota=reserve,
                    discover_seasons=True,
                    season_offset=season_offset,
                    max_seasons=settings.SERIES_IMPORT_SEASONS,
                    max_requests=16,
                    availability=kind == "availability",
                )
                # Checkpoint and complete entity write have a single commit boundary.
                with session_factory() as db, db.begin():
                    run = apply_bundle(db, bundle, idempotency_key=f"{job_key}:{index}")
                    job = db.get(SeriesIngestRun, job_id)
                    windows = dict(job.checkpoint["windows"])
                    windows[str(ids[index])] = {
                        "next_offset": bundle["next_season_offset"],
                        "complete": bundle["season_scan_complete"],
                    }
                    job.checkpoint = {
                        **job.checkpoint,
                        "completed": index + 1,
                        "windows": windows,
                    }
                    job.counters = {
                        "completed": index + 1,
                        "last_series_id": run.counters["series_id"],
                    }
                    job.status, job.failure_code = "RUNNING", None
            with session_factory() as db, db.begin():
                job = db.get(SeriesIngestRun, job_id)
                job.status = "COMPLETE"
            return {"status": "COMPLETE", "completed": len(ids)}
        except Exception as exc:
            code = (
                ("SOURCE_TRANSIENT" if exc.retryable else "SOURCE_PERMANENT")
                if isinstance(exc, TMDbRequestError)
                else (
                    "DEFERRED"
                    if isinstance(exc, SeriesDeferred)
                    else "VALIDATION_OR_STORAGE"
                )
            )
            with session_factory() as db, db.begin():
                job = db.get(SeriesIngestRun, job_id)
                job.status, job.failure_code = (
                    "DEFERRED" if code in {"SOURCE_TRANSIENT", "DEFERRED"} else "FAILED"
                ), code
            # No raw exception, response URL or credentials cross the worker boundary.
            return {
                "status": (
                    "DEFERRED" if code in {"SOURCE_TRANSIENT", "DEFERRED"} else "FAILED"
                ),
                "failure_code": code,
            }


def scheduled_refresh(session_factory, *, kind, tick_key, client=None):
    """One page or one local batch per tick. No recursive task fan-out."""
    if not settings.SERIES_SCHEDULES_ENABLED or not enabled():
        return {"status": "DISABLED"}
    if kind not in KINDS or not tick_key or len(tick_key) > 40:
        raise ValueError("Invalid series tick")
    if kind == "availability" and not (
        settings.SERIES_AVAILABILITY_ENABLED
        and settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
    ):
        return {"status": "DISABLED"}
    with session_factory() as db:
        engine = db.get_bind()
    with lease(engine, "series:scheduled"):
        reserve = quota(session_factory)
        own_client = client is None
        client = client or TMDbClient(request_delay=0.25, max_retries=1)
        try:
            with session_factory() as db, db.begin():
                cursor = (
                    db.query(SeriesIngestRun)
                    .filter_by(idempotency_key="series:cursor:" + kind)
                    .one_or_none()
                )
                if cursor is None:
                    cursor = SeriesIngestRun(
                        source="tmdb_tv",
                        job_kind="cursor",
                        idempotency_key="series:cursor:" + kind,
                        status="ACTIVE",
                        checkpoint={"after_id": 0, "page": 1, "season_offset": 0},
                    )
                    db.add(cursor)
                    db.flush()
                state, cursor_id = dict(cursor.checkpoint), cursor.id
                if state.get("tick") == tick_key:
                    return {"status": "ALREADY_COMPLETE"}
                # Retry the exact pending set even if catalogue grew meanwhile.
                ids = state.get("pending_ids")
                if ids is None and kind != "announcements":
                    rows = refresh_candidates(
                        db, kind, state["after_id"], settings.SERIES_IMPORT_BATCH_SIZE
                    )
                    if not rows:
                        state["after_id"], state["season_offset"] = 0, 0
                    ids = [r.tmdb_id for r in rows]
                    state["next_id"] = rows[-1].id if rows else 0
            if ids is None:
                page_ids = state.get("page_ids")
                if page_ids is None:
                    page_ids, pages = discover(client, reserve, page=state["page"])
                    state["page_ids"] = page_ids
                    state["page_index"] = 0
                    state["next_page"] = (
                        state["page"] + 1 if state["page"] < pages else 1
                    )
                start = state.get("page_index", 0)
                ids = page_ids[start : start + settings.SERIES_IMPORT_BATCH_SIZE]
                if not ids:
                    state["page"] = state.get("next_page", 1)
                    state.pop("page_ids", None)
                    state["page_index"] = 0
            if not ids:
                with session_factory() as db, db.begin():
                    db.get(SeriesIngestRun, cursor_id).checkpoint = state
                return {"status": "EMPTY"}
            # Persist intent before any entity request. Cursor advances only on success.
            state["pending_ids"] = ids
            state.setdefault("pending_tick", tick_key)
            with session_factory() as db, db.begin():
                db.get(SeriesIngestRun, cursor_id).checkpoint = state
            result = run_batch(
                session_factory,
                client,
                reserve,
                ids=ids,
                kind=kind,
                job_key=f"series:{kind}:{state['pending_tick']}",
                season_offset=state["season_offset"],
            )
            if result["status"] == "COMPLETE":
                with session_factory() as db, db.begin():
                    job = (
                        db.query(SeriesIngestRun)
                        .filter_by(
                            idempotency_key=f"series:{kind}:{state['pending_tick']}"
                        )
                        .one()
                    )
                    windows = list(job.checkpoint["windows"].values())
                    more = any(not w["complete"] for w in windows)
                    # Keep this bounded set until all seasons are scanned; future
                    # ticks revisit metadata and discover newly announced seasons.
                    if more:
                        state["season_offset"] += settings.SERIES_IMPORT_SEASONS
                    else:
                        state["after_id"] = state.get("next_id", 0)
                        if kind == "announcements":
                            state["page_index"] = state.get("page_index", 0) + len(ids)
                            if state["page_index"] >= len(state.get("page_ids", [])):
                                state["page"] = state.get("next_page", 1)
                                state.pop("page_ids", None)
                                state["page_index"] = 0
                        state["season_offset"] = 0
                        state.pop("pending_ids", None)
                    state.pop("pending_tick", None)
                    state["tick"] = tick_key
                    cursor = db.get(SeriesIngestRun, cursor_id)
                    cursor.checkpoint = state
                    cursor.failure_code = None
            return result
        except (TMDbRequestError, SeriesDeferred, ValueError) as exc:
            code = (
                ("SOURCE_TRANSIENT" if exc.retryable else "SOURCE_PERMANENT")
                if isinstance(exc, TMDbRequestError)
                else (
                    "DEFERRED"
                    if isinstance(exc, SeriesDeferred)
                    else "SOURCE_VALIDATION"
                )
            )
            with session_factory() as db, db.begin():
                cursor = (
                    db.query(SeriesIngestRun)
                    .filter_by(idempotency_key="series:cursor:" + kind)
                    .one_or_none()
                )
                if cursor:
                    cursor.failure_code = code
            return {
                "status": (
                    "DEFERRED" if code in {"SOURCE_TRANSIENT", "DEFERRED"} else "FAILED"
                ),
                "failure_code": code,
            }
        finally:
            if own_client:
                client.client.close()
