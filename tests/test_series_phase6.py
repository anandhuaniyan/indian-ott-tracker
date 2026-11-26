"""Synthetic calendar capacity and transactional migration safety; no live services."""

import importlib.util
import json
import os
import tracemalloc
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from time import perf_counter
from zoneinfo import ZoneInfo

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import event, inspect, select
from sqlalchemy.orm import Session

from test_series_phase2 import series_db, seeded, client, test_engine
from app.api.v1.series_public import router
from app.config.settings import settings
from app.database.base import Base
from app.database.connection import get_db
from app.models.movie import Movie
from app.models.tv_show import TVShow
from app.models.community_rating import User
from app.models.series import (
    SeriesReleaseEvent,
    SeriesEpisode,
    SeriesSubject,
    SeriesSeason,
    SeriesUserState,
    SeriesEpisodeProgress,
)

O = Path(os.environ.get("SERIES_QA_EVIDENCE_DIR", "ops/tv-series-phase6-20261024"))


@pytest.mark.parametrize(
    "count,same_day",
    [(100, False), (500, False), (1000, False), (5000, False), (5000, True)],
)
def test_dense_calendar_capacity(seeded, monkeypatch, count, same_day):
    db = seeded["db"]
    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    # Real episode/subject hierarchy, not thousands of duplicate events on one title.
    db.bulk_insert_mappings(
        SeriesEpisode,
        [
            dict(
                id=10000 + i,
                season_id=seeded["season"].id,
                episode_number=10000 + i,
                name=f"Synthetic dense episode {i}",
                visibility="PUBLIC",
            )
            for i in range(count)
        ],
    )
    db.bulk_insert_mappings(
        SeriesSubject, [dict(id=10000 + i, episode_id=10000 + i) for i in range(count)]
    )
    expected = []
    rows = []
    for i in range(count):
        day = date(2026, 11, 1) + timedelta(
            days=0 if same_day else (count - i - 1) % 30
        )
        row = dict(
            id=10000 + i,
            subject_id=10000 + i,
            event_key=f"dense:{i}",
            kind="EPISODE_AIR",
            country="ZZ",
            precision="DAY",
            year=day.year,
            month=day.month,
            day=day.day,
            state="CONFIRMED",
            accepted_assertion_id=seeded["assertion"].id,
        )
        if i % 2:
            row.update(
                precision="TIME",
                scheduled_at=datetime(
                    day.year, day.month, day.day, 12, tzinfo=timezone.utc
                ),
                source_timezone="UTC",
            )
        rows.append(row)
        expected.append((day.isoformat(), row["id"]))
    db.bulk_insert_mappings(SeriesReleaseEvent, rows)
    db.commit()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db
    params = {
        "from": "2026-11-01",
        "to": "2026-11-30",
        "timezone": "America/New_York",
        "limit": 50,
    }
    statements = []

    def capture(conn, cur, sql, args, context, many):
        statements.append((sql, args, cur.rowcount))

    event.listen(db.bind, "after_cursor_execute", capture)
    samples = []
    sizes = []
    query_counts = []
    plan = None
    try:
        with TestClient(app) as c:
            # Reproduce the pre-fix refusal against the captured router, on QA only.
            if count == 5000 and same_day:
                old_path = O / "before/app/api/v1/series_public.py"
                if old_path.exists():
                    spec = importlib.util.spec_from_file_location(
                        "old_series_calendar", old_path
                    )
                    old = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(old)
                    before = FastAPI()
                    before.include_router(old.router)
                    before.dependency_overrides[get_db] = lambda: db
                    with TestClient(before) as old_c:
                        r = old_c.get("/api/v1/series/calendar", params=params)
                        assert r.status_code == 503 and "budget" in r.json()["detail"]
                        (O / "calendar-before.json").write_text(
                            json.dumps(
                                {
                                    "status": r.status_code,
                                    "detail": r.json()["detail"],
                                    "events": count,
                                }
                            )
                        )
            for _ in range(9):
                db.expire_all()
                statements.clear()
                start = perf_counter()
                r = c.get("/api/v1/series/calendar", params=params)
                samples.append((perf_counter() - start) * 1000)
                sizes.append(len(r.content))
                query_counts.append(len(statements))
                assert r.status_code == 200 and len(r.json()["items"]) == 50
                main = next(
                    s for s in statements if "FROM series_release_events JOIN" in s[0]
                )
                if db.bind.dialect.name == "postgresql":
                    assert main[2] <= 51
                    if plan is None:
                        plan = (
                            db.connection()
                            .exec_driver_sql(
                                "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + main[0],
                                main[1],
                            )
                            .scalar()
                        )
            tracemalloc.start()
            c.get("/api/v1/series/calendar", params=params)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            got = []
            cursor = None
            pages = 0
            while True:
                statements.clear()
                r = c.get(
                    "/api/v1/series/calendar",
                    params={**params, **({"cursor": cursor} if cursor else {})},
                )
                assert r.status_code == 200, r.text
                body = r.json()
                assert 0 < len(body["items"]) <= 50
                got.extend((x["date"], x["id"]) for x in body["items"])
                pages += 1
                cursor = body["next_cursor"]
                if not cursor:
                    break
                assert pages <= count // 50 + 1
            assert got == sorted(expected)
            assert len({i for _, i in got}) == count
    finally:
        event.remove(db.bind, "after_cursor_execute", capture)
    assert max(query_counts) <= 4, "No per-event N+1 reads"
    evidence = {
        "episodes": count,
        "same_day": same_day,
        "complete_pages": pages,
        "unique_events": len(got),
        "samples": 9,
        "p50_ms": round(median(samples), 3),
        "p95_ms": round(max(samples), 3),
        "p99_ms": round(max(samples), 3),
        "max_sql_statements": max(query_counts),
        "max_materialized_events": 51,
        "payload_bytes": max(sizes),
        "python_request_peak_bytes": peak,
        "errors": 0,
        "query_plan": plan,
        "method": "serial TestClient, n=9 nearest-rank tails=max; tracemalloc separate request; not concurrent capacity",
    }
    if db.bind.dialect.name == "postgresql":
        (O / f"calendar-{count}-{'same' if same_day else 'spread'}.json").write_text(
            json.dumps(evidence, indent=2, default=str)
        )


@pytest.mark.parametrize(
    "zone,instants",
    [
        (
            "America/New_York",
            [
                "2026-11-01T05:30:00+00:00",
                "2026-11-01T06:30:00+00:00",
                "2026-11-02T04:59:59+00:00",
                "2026-11-02T05:00:00+00:00",
            ],
        ),
        ("Asia/Kathmandu", ["2026-11-01T18:14:59+00:00", "2026-11-01T18:15:00+00:00"]),
    ],
)
def test_calendar_dst_fractional_offset_and_ties(client, seeded, zone, instants):
    db = seeded["db"]
    expected = []
    for i, stamp in enumerate(reversed(instants)):
        when = datetime.fromisoformat(stamp)
        row = SeriesReleaseEvent(
            subject_id=seeded["subject"].id,
            event_key=f"tz:{i}",
            kind="EPISODE_AIR",
            country="ZZ",
            precision="TIME",
            year=when.year,
            month=when.month,
            day=when.day,
            scheduled_at=when,
            source_timezone="UTC",
            state="CONFIRMED",
            accepted_assertion_id=seeded["assertion"].id,
        )
        db.add(row)
        db.flush()
        expected.append((when.astimezone(ZoneInfo(zone)).date().isoformat(), row.id))
    day = SeriesReleaseEvent(
        subject_id=seeded["subject"].id,
        event_key="date-tie",
        kind="EPISODE_AIR",
        country="ZZ",
        precision="DAY",
        year=2026,
        month=11,
        day=1,
        state="CONFIRMED",
        accepted_assertion_id=seeded["assertion"].id,
    )
    db.add(day)
    db.commit()
    expected.append(("2026-11-01", day.id))
    params = {"from": "2026-11-01", "to": "2026-11-02", "timezone": zone, "limit": 1}
    got = []
    while True:
        r = client.get("/api/v1/series/calendar", params=params)
        assert r.status_code == 200
        data = r.json()
        got.extend((x["date"], x["id"]) for x in data["items"])
        if not data["next_cursor"]:
            break
        params["cursor"] = data["next_cursor"]
    assert got == sorted(expected)
    assert (
        client.get(
            "/api/v1/series/calendar", params={**params, "country": "US"}
        ).status_code
        == 422
    )


def test_postgres_migration_transactions_and_preserved_records():
    engine = test_engine()
    if engine.dialect.name != "postgresql":
        pytest.skip("PostgreSQL transactional DDL proof")
    existing = [
        t for t in Base.metadata.sorted_tables if not t.name.startswith("series_")
    ]
    Base.metadata.create_all(engine, tables=existing)
    spec = importlib.util.spec_from_file_location(
        "migration_phase6", Path("alembic/versions/s01a2026series_add_series_domain.py")
    )
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    try:
        with Session(engine) as db, db.begin():
            db.add(Movie(tmdb_id=988888, title="Protected movie", adult=False))
            db.add(TVShow(tmdb_id=988888, name="Existing legacy TV", adult=False))
            db.add(
                User(
                    email="migration@example.invalid",
                    password_hash="synthetic-unusable",
                    is_active=True,
                )
            )

        def snapshot(connection):
            return {
                t.name: [
                    tuple(str(v) for v in row)
                    for row in connection.execute(
                        select(t).order_by(*t.primary_key.columns)
                    )
                ]
                for t in existing
            }

        with engine.connect() as conn:
            before = snapshot(conn)
        with pytest.raises(RuntimeError, match="interrupted"):
            with engine.begin() as conn, Operations.context(
                MigrationContext.configure(conn)
            ):
                m.upgrade()
                raise RuntimeError("synthetic interrupted migration")
        with engine.connect() as conn:
            assert not any(
                t.startswith("series_") for t in inspect(conn).get_table_names()
            )
            assert snapshot(conn) == before
        with engine.begin() as conn, Operations.context(
            MigrationContext.configure(conn)
        ):
            m.upgrade()
            m.downgrade()
            m.upgrade()
            assert snapshot(conn) == before
            schema = {
                t: {
                    "indexes": len(inspect(conn).get_indexes(t)),
                    "foreign_keys": len(inspect(conn).get_foreign_keys(t)),
                    "checks": len(inspect(conn).get_check_constraints(t)),
                }
                for t in inspect(conn).get_table_names()
                if t.startswith("series_")
            }
            assert len(schema) == 25
        with Session(engine) as db, db.begin():
            show = db.query(TVShow).one()
            user = db.query(User).one()
            season = SeriesSeason(
                tv_show_id=show.id, season_number=1, name="Synthetic migration season"
            )
            db.add(season)
            db.flush()
            episode = SeriesEpisode(
                season_id=season.id,
                episode_number=1,
                name="Synthetic migration episode",
            )
            db.add(episode)
            db.flush()
            db.add(
                SeriesUserState(
                    user_id=user.id, tv_show_id=show.id, watchlist_status="WATCHING"
                )
            )
            db.add(
                SeriesEpisodeProgress(
                    user_id=user.id, episode_id=episode.id, watched=True
                )
            )
        with pytest.raises(RuntimeError, match="Nonempty"):
            with engine.begin() as conn, Operations.context(
                MigrationContext.configure(conn)
            ):
                m.downgrade()
        with engine.connect() as conn:
            assert snapshot(conn) == before
            assert len(conn.execute(select(SeriesUserState)).all()) == 1
            assert len(conn.execute(select(SeriesEpisodeProgress)).all()) == 1
        (O / "migration.json").write_text(
            json.dumps(
                {
                    "transaction_abort_restored_prior_schema": True,
                    "empty_upgrade_downgrade_reupgrade": True,
                    "nonempty_downgrade_refused": True,
                    "watchlist_and_progress_retained": True,
                    "all_existing_table_rows_equal": True,
                    "existing_tables": len(existing),
                    "schema": schema,
                    "full_historical_chain_or_production_restore": "UNQUALIFIED",
                },
                indent=2,
            )
        )
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()
