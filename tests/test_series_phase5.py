"""Bounded synthetic integration/performance qualification; never production."""

import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from time import perf_counter
from statistics import median

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import event, text

from test_series_phase2 import series_db, seeded, client
from app.api.v1.series_public import router
from app.config.settings import settings
from app.database.connection import get_db
from app.models.tv_show import TVShow
from app.models.series import (
    SeriesContentPolicy,
    SeriesSeason,
    SeriesEpisode,
    SeriesSubject,
    SeriesSourceAssertion,
    SeriesReleaseEvent,
)

O = Path(
    os.environ.get(
        "SERIES_QA_EVIDENCE_DIR",
        Path(__file__).resolve().parents[1] / "ops/tv-series-phase5-20261024",
    )
)


def test_off_does_not_require_series_schema_or_database(monkeypatch):
    monkeypatch.setattr(settings, "SERIES_ENABLED", False)
    app = FastAPI()
    app.include_router(router)

    def forbidden():
        raise AssertionError("OFF must not access schema")

    app.dependency_overrides[get_db] = forbidden
    with TestClient(app) as c:
        for path in ("/series", "/anime", "/series/1", "/series/calendar"):
            assert c.get("/api/v1" + path).status_code == 404


@pytest.mark.parametrize(
    "kind", ["SERIES_PREMIERE", "SEASON_PREMIERE", "EPISODE_AIR", "STREAMING_RELEASE"]
)
def test_calendar_event_kinds_country_and_no_broadcast_to_ott_inference(
    client, seeded, kind
):
    db = seeded["db"]
    when = date(2026, 11, 1)
    for country in ("ZZ", "IN", "US"):
        db.add(
            SeriesReleaseEvent(
                subject_id=seeded["subject"].id,
                event_key=f"fixture:{kind}:{country}",
                kind=kind,
                country=country,
                year=when.year,
                month=when.month,
                day=when.day,
                precision="DAY",
                state="CONFIRMED",
                accepted_assertion_id=seeded["assertion"].id,
            )
        )
    db.commit()
    data = client.get(
        "/api/v1/series/calendar",
        params={
            "from": str(when),
            "to": str(when),
            "event_type": kind,
            "country": "IN",
        },
    ).json()
    assert {e["country"] for e in data["items"]} == (
        {"IN"} if kind == "STREAMING_RELEASE" else {"IN", "ZZ"}
    )
    assert all(e["kind"] == kind and e["date"] == str(when) for e in data["items"])


def test_large_catalogue_episode_pagination_queries_and_latency(series_db, monkeypatch):
    """1000 titles + 1200 episodes, finite requests; not concurrent capacity."""
    db = series_db
    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    n = 1000
    db.bulk_insert_mappings(
        TVShow,
        [
            {
                "id": i,
                "tmdb_id": 700000 + i,
                "name": f"Synthetic Catalogue {i:04}",
                "adult": False,
                "original_language": "en",
            }
            for i in range(1, n + 1)
        ],
    )
    db.bulk_insert_mappings(
        SeriesContentPolicy,
        [{"tv_show_id": i, "visibility": "PUBLIC"} for i in range(1, n + 1)],
    )
    db.bulk_insert_mappings(
        SeriesSeason,
        [
            {
                "id": i,
                "tv_show_id": 1,
                "season_number": i,
                "name": f"Synthetic Season {i}",
                "visibility": "PUBLIC",
                "episode_count": 50,
            }
            for i in range(1, 25)
        ],
    )
    db.bulk_insert_mappings(
        SeriesEpisode,
        [
            {
                "id": (s - 1) * 50 + e,
                "season_id": s,
                "episode_number": e,
                "name": f"Synthetic Episode {e}",
                "visibility": "PUBLIC",
                "runtime_minutes": 24,
            }
            for s in range(1, 25)
            for e in range(1, 51)
        ],
    )
    db.commit()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db
    sql = []

    def capture(_conn, _cursor, statement, parameters, _context, _many):
        sql.append(statement)

    event.listen(db.bind, "before_cursor_execute", capture)
    results = []
    try:
        with TestClient(app) as c:
            paths = [
                "/series?limit=24&sort=name",
                "/series?q=Synthetic%20Catalogue%200500",
                "/series/1",
                "/series/1/seasons/1",
                "/series/1/seasons/1/episodes?limit=24",
            ]
            for path in paths:
                times = []
                queries = []
                sizes = []
                for _ in range(9):
                    sql.clear()
                    start = perf_counter()
                    response = c.get("/api/v1" + path)
                    times.append((perf_counter() - start) * 1000)
                    queries.append(len(sql))
                    sizes.append(len(response.content))
                    assert response.status_code == 200
                ordered = sorted(times)
                results.append(
                    {
                        "path": path,
                        "samples": len(times),
                        "p50_ms": round(median(times), 3),
                        "p95_ms": round(ordered[-1], 3),
                        "p99_ms": round(ordered[-1], 3),
                        "sql_statements_max": max(queries),
                        "response_bytes_max": max(sizes),
                        "errors": 0,
                    }
                )
                assert (
                    max(queries) <= 12
                ), "Bounded projection must not introduce per-row N+1 SQL"
            # Walk the entire bounded catalogue and one heavy season; no omissions.
            for path, total, key in (
                ("/series?limit=50&sort=name", 1000, "id"),
                ("/series/1/seasons/1/episodes?limit=24", 50, "id"),
            ):
                seen = []
                cursor = None
                while True:
                    data = c.get(
                        "/api/v1" + path + ("&cursor=" + cursor if cursor else "")
                    ).json()
                    assert len(data["items"]) <= 50
                    seen.extend(x[key] for x in data["items"])
                    cursor = data["next_cursor"]
                    if not cursor:
                        break
                    assert len(seen) <= total
                assert len(seen) == len(set(seen)) == total
    finally:
        event.remove(db.bind, "before_cursor_execute", capture)
    if db.bind.dialect.name == "postgresql":
        plan = db.execute(
            text(
                "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) SELECT id FROM series_episodes WHERE season_id=1 AND visibility='PUBLIC' AND episode_number>24 ORDER BY episode_number,id LIMIT 25"
            )
        ).scalar()
        payload = {
            "dataset": {"series": n, "seasons": 24, "episodes": 1200},
            "database": "disposable PostgreSQL 17, 2 CPU / 768MiB container cap",
            "method": "serial TestClient, 9 samples each including cold request; nearest-rank p95/p99 both max with n=9; not capacity/field latency",
            "results": results,
            "episode_query_plan": plan,
        }
        (O / "performance.json").write_text(
            json.dumps(payload, indent=2, default=str), encoding="utf-8"
        )


def test_dense_calendar_continues_without_truncation(series_db, monkeypatch):
    db = series_db
    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    show = TVShow(tmdb_id=700001, name="Synthetic dense calendar", adult=False)
    db.add(show)
    db.flush()
    db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))
    s = SeriesSubject(tv_show_id=show.id)
    db.add(s)
    db.flush()
    a = SeriesSourceAssertion(
        subject_id=s.id,
        source="synthetic",
        source_url="https://example.invalid/fixture",
        external_key="dense",
        field_name="metadata",
        value={},
        observed_at=datetime.now(timezone.utc),
        payload_digest="0" * 64,
    )
    db.add(a)
    db.flush()
    db.bulk_insert_mappings(
        SeriesReleaseEvent,
        [
            {
                "subject_id": s.id,
                "event_key": f"synthetic:{i}",
                "kind": "EPISODE_AIR",
                "country": "ZZ",
                "year": 2026,
                "month": 11,
                "day": 1,
                "precision": "DAY",
                "state": "CONFIRMED",
                "accepted_assertion_id": a.id,
            }
            for i in range(1001)
        ],
    )
    db.commit()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as c:
        response = c.get("/api/v1/series/calendar?from=2026-11-01&to=2026-11-01")
        assert response.status_code == 200
        first = response.json()
        assert len(first["items"]) == 24 and first["next_cursor"]
        second = c.get(
            "/api/v1/series/calendar?from=2026-11-01&to=2026-11-01",
            params={
                "from": "2026-11-01",
                "to": "2026-11-01",
                "cursor": first["next_cursor"],
            },
        ).json()
        assert len(second["items"]) == 24
        assert not {x["id"] for x in first["items"]} & {
            x["id"] for x in second["items"]
        }
