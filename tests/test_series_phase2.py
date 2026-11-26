"""Isolated schema/API/ingestion regressions; never uses configured production DB."""

import copy
from contextlib import contextmanager
import importlib.util
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.series_account import router as account_router
from app.api.v1.series_public import router as series_router
from app.config.settings import settings
from app.core.user_auth import USER_COOKIE, create_user_session, require_user
from app.database.base import Base
from app.database.connection import get_db
from app.models.community_rating import User
from app.models.movie import Movie
from app.models.ott_platform import OttPlatform
from app.models.genre import Genre
from app.models.tv_show import TVShow
from app.models.series import *
from app.services.series_availability import observe
from app.services.series_ingestion import apply_bundle, fetch_bundle


def test_engine():
    url = os.environ.get("SERIES_TEST_DATABASE_URL")
    if url:
        from sqlalchemy.engine import make_url

        target = make_url(url)
        assert os.environ.get("SERIES_TEST_DISPOSABLE") == "yes"
        assert target.host == "127.0.0.1" and target.port not in (5432, 5433)
        assert target.database == "ott_series_phase2"
        return create_engine(url)
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    from conftest import register_sqlite_trigram_similarity

    register_sqlite_trigram_similarity(engine)

    @event.listens_for(engine, "connect")
    def enable_fk(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine


test_engine.__test__ = False


@pytest.fixture
def series_db():
    engine = test_engine()
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    yield db
    db.close()
    if engine.dialect.name == "sqlite":
        # SQLite cannot DROP a populated self-referencing RESTRICT table.
        # Enforcement stays ON during every application operation/test.
        with engine.connect() as connection:
            connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def seeded(series_db):
    db = series_db
    genre = Genre(name="Series Mystery", slug="series-mystery")
    show = TVShow(
        tmdb_id=90001,
        name="River Stories",
        original_name="Nadi",
        original_language="ml",
        first_air_date=date(2025, 1, 2),
        genres=[genre],
        adult=False,
    )
    hidden = TVShow(tmdb_id=90002, name="Hidden Series", adult=False)
    other = TVShow(tmdb_id=90003, name="River After", adult=False)
    user = User(
        email="series@example.invalid", password_hash="not-a-real-hash", is_active=True
    )
    second = User(
        email="other@example.invalid", password_hash="not-a-real-hash", is_active=True
    )
    provider = OttPlatform(name="Fixture Provider", slug="fixture")
    movie = Movie(
        tmdb_id=90001,
        title="Unchanged Movie",
        adult=False,
        release_date=date.today(),
        original_language="ml",
    )
    db.add_all([show, hidden, other, user, second, provider, movie])
    db.flush()
    db.add_all(
        [
            SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"),
            SeriesContentPolicy(tv_show_id=hidden.id, visibility="DRAFT"),
            SeriesContentPolicy(tv_show_id=other.id, visibility="PUBLIC"),
        ]
    )
    season = SeriesSeason(
        tv_show_id=show.id,
        season_number=0,
        name="Specials",
        visibility="PUBLIC",
        episode_count=2,
    )
    db.add(season)
    db.flush()
    episode = SeriesEpisode(
        season_id=season.id,
        episode_number=1,
        name="Opening",
        overview="Spoiler",
        visibility="PUBLIC",
        air_date=date(2026, 10, 23),
    )
    second_episode = SeriesEpisode(
        season_id=season.id, episode_number=2, name="Next", visibility="PUBLIC"
    )
    db.add_all([episode, second_episode])
    db.flush()
    subjects = [
        SeriesSubject(tv_show_id=show.id),
        SeriesSubject(season_id=season.id),
        SeriesSubject(episode_id=episode.id),
    ]
    db.add_all(subjects)
    db.flush()
    assertion = SeriesSourceAssertion(
        subject_id=subjects[0].id,
        source="fixture",
        source_url="https://example.invalid/source",
        external_key="fixture",
        field_name="metadata",
        value={},
        observed_at=datetime.now(timezone.utc),
        payload_digest="0" * 64,
    )
    episode_assertion = SeriesSourceAssertion(
        subject_id=subjects[2].id,
        source="fixture",
        source_url="https://example.invalid/episode",
        external_key="episode",
        field_name="metadata",
        value={},
        observed_at=datetime.now(timezone.utc),
        payload_digest="0" * 64,
    )
    db.add_all([assertion, episode_assertion])
    db.flush()
    db.add_all(
        [
            SeriesAlias(
                subject_id=subjects[0].id,
                title="Water Tales",
                normalized_title="water tales",
                source_assertion_id=assertion.id,
            ),
            SeriesClassification(
                tv_show_id=show.id,
                scheme="anime",
                value="anime",
                review_state="CONFIRMED",
                source_assertion_id=assertion.id,
            ),
        ]
    )
    db.commit()
    return dict(
        db=db,
        show=show,
        hidden=hidden,
        other=other,
        user=user,
        second=second,
        season=season,
        episode=episode,
        second_episode=second_episode,
        subject=subjects[0],
        episode_subject=subjects[2],
        assertion=assertion,
        episode_assertion=episode_assertion,
        provider=provider,
        movie=movie,
    )


@pytest.fixture
def client(seeded, monkeypatch):
    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    monkeypatch.setattr(settings, "SERIES_ACCOUNT_ENABLED", True)
    # Only the external trusted-checkpoint boundary is mocked. Signing, expiry,
    # persistent session lookup, revocation fence and account checks remain real.
    from app.core import recovery_admission

    monkeypatch.setattr(recovery_admission, "allowed", lambda: True)
    monkeypatch.setattr(
        recovery_admission, "transition", lambda operation, *args, **kwargs: operation()
    )
    # Existing production fence intentionally caches per-thread SQLite handles.
    # Close only test-owned handles in the same thread so Windows can remove fixtures.
    from app.core import revocation_fence

    original_connection = revocation_fence.connection

    @contextmanager
    def uncached_test_connection():
        try:
            with original_connection() as connection:
                yield connection
        finally:
            cached = getattr(revocation_fence._local, "connection", None)
            if cached:
                cached[1].close()
                revocation_fence._local.connection = None

    monkeypatch.setattr(revocation_fence, "connection", uncached_test_connection)
    app = FastAPI()
    app.include_router(series_router)
    app.include_router(account_router)
    app.dependency_overrides[get_db] = lambda: seeded["db"]
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize("q", ["River Stories", "Nadi", "Water Tales"])
def test_search_all_title_types(client, seeded, q):
    response = client.get("/api/v1/series", params={"q": q})
    assert response.status_code == 200
    assert response.json()["items"][0]["id"] == seeded["show"].id


def test_search_filters_and_anime(client):
    assert (
        len(
            client.get(
                "/api/v1/series?language=ml&genre=series-mystery&year=2025&classification=anime"
            ).json()["items"]
        )
        == 1
    )
    assert client.get("/api/v1/series?language=ja").json()["items"] == []
    assert len(client.get("/api/v1/anime").json()["items"]) == 1
    assert client.get("/api/v1/series?q=%25").json()["items"] == []


def test_pagination_filter_bound_no_duplicates(client):
    first = client.get("/api/v1/series?limit=1").json()
    second = client.get(
        "/api/v1/series", params={"limit": 1, "cursor": first["next_cursor"]}
    ).json()
    assert first["items"][0]["id"] != second["items"][0]["id"]
    assert second["next_cursor"] is None
    assert (
        client.get(
            "/api/v1/series", params={"q": "changed", "cursor": first["next_cursor"]}
        ).status_code
        == 422
    )


@pytest.mark.parametrize(
    "query",
    [
        "limit=0",
        "limit=51",
        "year=0",
        "country=india",
        "cursor=invalid",
        "classification=animation",
        "sort=sql",
    ],
)
def test_invalid_catalogue_input(client, query):
    assert client.get("/api/v1/series?" + query).status_code == 422


def test_default_off_no_query(client, monkeypatch):
    monkeypatch.setattr(settings, "SERIES_ENABLED", False)
    assert client.get("/api/v1/series").status_code == 404
    assert client.get("/api/v1/me/series/watchlist").status_code == 404


def test_detail_scope_and_spoiler_safety(client, seeded):
    base = f'/api/v1/series/{seeded["show"].id}'
    assert client.get(f'/api/v1/series/{seeded["hidden"].id}').status_code == 404
    detail = client.get(base).json()
    assert detail["kind"] == "series"
    assert detail["seasons"]["items"][0]["season_number"] == 0
    assert detail["availability"]["state"] == "UNKNOWN"
    page = client.get(base + "/seasons/0/episodes?limit=1").json()
    assert page["items"][0]["overview"] is None
    assert page["next_cursor"]
    assert client.get(base + "/seasons/0").status_code == 200
    assert (
        client.get(base + "/seasons/0/episodes/1?spoilers=true").json()["overview"]
        == "Spoiler"
    )
    assert client.get(base + "/seasons/1/episodes/1").status_code == 404
    assert client.get(base + "/availability?episode_number=1").status_code == 422


def test_real_session_required_and_private_cache(client, seeded):
    assert client.get("/api/v1/me/series/watchlist").status_code == 401
    assert (
        "no-store" in client.get("/api/v1/me/series/watchlist").headers["cache-control"]
    )
    client.cookies.set(USER_COOKIE, "invalid-cookie")
    assert client.get("/api/v1/me/series/watchlist").status_code == 401
    client.cookies.set(
        USER_COOKIE,
        create_user_session(seeded["user"].id, seeded["user"].auth_session_version),
    )
    assert client.get("/api/v1/me/series/watchlist").status_code == 200
    seeded["user"].is_active = False
    seeded["db"].commit()
    assert client.get("/api/v1/me/series/watchlist").status_code == 401


def authenticate(client, user):
    client.cookies.set(
        USER_COOKIE, create_user_session(user.id, user.auth_session_version)
    )


def test_watchlist_revision_isolation_and_csrf(client, seeded):
    authenticate(client, seeded["user"])
    path = f'/api/v1/me/series/{seeded["show"].id}/watchlist'
    value = {"watchlist_status": "WATCHING", "revision": 0}
    assert (
        client.put(
            path, json=value, headers={"Origin": "https://untrusted.invalid"}
        ).status_code
        == 403
    )
    response = client.put(path, json=value)
    assert response.status_code == 200
    assert response.json()["revision"] == 1
    assert "no-store" in response.headers["cache-control"]
    assert (
        client.put(path, json={**value, "watchlist_status": "DROPPED"}).status_code
        == 412
    )
    assert len(client.get("/api/v1/me/series/watchlist").json()["items"]) == 1
    authenticate(client, seeded["second"])
    assert client.get("/api/v1/me/series/watchlist").json()["items"] == []
    authenticate(client, seeded["user"])
    assert client.delete(path + "?revision=1").json() == {"removed": True}


def test_progress_and_watchlist_independent(client, seeded):
    authenticate(client, seeded["user"])
    path = f'/api/v1/me/series/episodes/{seeded["episode"].id}/progress'
    response = client.put(path, json={"watched": True, "revision": 0})
    assert response.status_code == 200, response.text
    assert response.json()["completed_at"] is not None
    assert client.put(path, json={"watched": False, "revision": 0}).status_code == 412
    page = client.get(f'/api/v1/me/series/{seeded["show"].id}/progress').json()
    assert [x["watched"] for x in page["items"]] == [True, False]
    assert client.get("/api/v1/me/series/watchlist").json()["items"] == []
    authenticate(client, seeded["second"])
    assert not any(
        x["watched"]
        for x in client.get(f'/api/v1/me/series/{seeded["show"].id}/progress').json()[
            "items"
        ]
    )


def test_quarantine_and_revoked_cookie_denied(client, seeded, monkeypatch):
    from app.core import recovery_admission, durable_sessions

    authenticate(client, seeded["user"])
    token = client.cookies.get(USER_COOKIE)
    assert client.get("/api/v1/me/series/watchlist").status_code == 200
    monkeypatch.setattr(recovery_admission, "allowed", lambda: False)
    assert client.get("/api/v1/me/series/watchlist").status_code == 401
    monkeypatch.setattr(recovery_admission, "allowed", lambda: True)
    from app.core.user_auth import _signer

    sid = _signer().loads(token)["sid"]
    durable_sessions._revoke("user", sid)
    assert client.get("/api/v1/me/series/watchlist").status_code == 401


def test_expired_session_denied(client, seeded, monkeypatch):
    from app.core import user_auth

    authenticate(client, seeded["user"])
    monkeypatch.setattr(user_auth, "USER_SESSION_TTL_SECONDS", -1)
    assert client.get("/api/v1/me/series/watchlist").status_code == 401


def test_postgres_concurrent_watchlist_revision(seeded):
    from concurrent.futures import ThreadPoolExecutor
    from types import SimpleNamespace
    from app.api.v1.series_account import save_watchlist
    from app.schemas.series import WatchlistWrite

    db = seeded["db"]
    if db.bind.dialect.name != "postgresql":
        pytest.skip("Row-lock contention requires disposable PostgreSQL")
    uid = seeded["user"].id
    sid = seeded["show"].id
    db.add(
        SeriesUserState(
            user_id=uid, tv_show_id=sid, watchlist_status="WATCHING", revision=1
        )
    )
    db.commit()
    factory = sessionmaker(bind=db.bind)

    def update(value):
        from fastapi import HTTPException

        with factory() as session:
            try:
                save_watchlist(
                    WatchlistWrite(watchlist_status=value, revision=1),
                    sid,
                    session,
                    SimpleNamespace(id=uid),
                )
                return 200
            except HTTPException as error:
                session.rollback()
                return error.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(update, ["DROPPED", "COMPLETED"]))
    assert sorted(outcomes) == [200, 412]


def test_private_input_and_pagination(client, seeded):
    authenticate(client, seeded["user"])
    for show in [seeded["show"], seeded["other"]]:
        assert (
            client.put(
                f"/api/v1/me/series/{show.id}/watchlist",
                json={"watchlist_status": "PLAN_TO_WATCH", "revision": 0},
            ).status_code
            == 200
        )
    first = client.get("/api/v1/me/series/watchlist?limit=1").json()
    second = client.get(
        "/api/v1/me/series/watchlist",
        params={"limit": 1, "cursor": first["next_cursor"]},
    ).json()
    assert first["items"][0]["series"]["id"] != second["items"][0]["series"]["id"]
    assert (
        client.put(
            f'/api/v1/me/series/{seeded["show"].id}/watchlist',
            json={"watchlist_status": "INVALID", "revision": 1},
        ).status_code
        == 422
    )
    assert (
        client.put(
            f'/api/v1/me/series/episodes/{seeded["episode"].id}/progress',
            json={"watched": True, "revision": 0, "user_id": seeded["second"].id},
        ).status_code
        == 422
    )


def test_movie_public_contract_unchanged_with_series_router(seeded):
    from app.api.v1.public import router as movie_public

    db = seeded["db"]
    first = FastAPI()
    first.include_router(movie_public)
    second = FastAPI()
    second.include_router(movie_public)
    second.include_router(series_router)
    first.dependency_overrides[get_db] = lambda: db
    second.dependency_overrides[get_db] = lambda: db
    paths = [
        "/api/v1/search?q=Unchanged",
        f'/api/v1/movies/{seeded["movie"].id}/detail',
        "/api/v1/discover",
        "/api/v1/calendar/this-week",
    ]
    with TestClient(first) as old, TestClient(second) as new:
        for path in paths:
            before = old.get(path)
            after = new.get(path)
            assert before.status_code == 200, (path, before.text)
            assert after.status_code == before.status_code
            assert after.json() == before.json(), path
    assert db.query(Movie).one().title == "Unchanged Movie"


def test_model_hierarchy_and_subject_constraint(seeded):
    db = seeded["db"]
    assert seeded["episode"].season.tv_show.id == seeded["show"].id
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(
                SeriesSubject(
                    tv_show_id=seeded["show"].id, season_id=seeded["season"].id
                )
            )
            db.flush()
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(
                SeriesEpisode(
                    season_id=seeded["season"].id, episode_number=1, name="Duplicate"
                )
            )
            db.flush()


@pytest.mark.parametrize(
    "parts",
    [
        dict(year=2025, month=2, day=29),
        dict(year=2026, month=None, day=1),
        dict(year=2026, month=4, day=31),
    ],
)
def test_release_date_database_checks(seeded, parts):
    db = seeded["db"]
    with pytest.raises(IntegrityError):
        with db.begin_nested():
            db.add(
                SeriesReleaseEvent(
                    subject_id=seeded["episode_subject"].id,
                    event_key="bad",
                    kind="EPISODE_AIR",
                    precision="DAY",
                    accepted_assertion_id=seeded["episode_assertion"].id,
                    **parts,
                )
            )
            db.flush()


def test_upcoming_only_confirmed_exact_scope(client, seeded):
    db = seeded["db"]
    base = dict(
        subject_id=seeded["episode_subject"].id,
        kind="EPISODE_AIR",
        country="ZZ",
        accepted_assertion_id=seeded["episode_assertion"].id,
        year=2026,
        month=10,
        day=23,
        precision="DAY",
    )
    db.add(SeriesReleaseEvent(**base, event_key="exact", state="CONFIRMED"))
    db.add(
        SeriesReleaseEvent(
            **{**base, "day": None, "precision": "MONTH"},
            event_key="partial",
            state="CONFIRMED",
        )
    )
    db.add(SeriesReleaseEvent(**base, event_key="unreviewed", state="ANNOUNCED"))
    db.commit()
    response = client.get("/api/v1/series/calendar?from=2026-10-22&to=2026-10-24")
    assert response.status_code == 200, response.text
    assert len(response.json()["items"]) == 1
    assert (
        client.get("/api/v1/series/calendar?from=2026-01-01&to=2026-12-31").status_code
        == 422
    )
    assert (
        client.get("/api/v1/series/calendar?timezone=Invalid/Zone").status_code == 422
    )


def observation_args(s):
    return dict(
        subject_id=s["subject"].id,
        provider_id=s["provider"].id,
        country="IN",
        offer_type="SUBSCRIPTION",
        state="PRESENT",
        observed_at=datetime.now(timezone.utc),
        assertion_id=s["assertion"].id,
        complete=True,
        idempotency_key="one",
        accept=True,
    )


def test_calendar_timezone_and_chronological_cursor(client, seeded):
    db = seeded["db"]
    fields = dict(
        subject_id=seeded["episode_subject"].id,
        kind="EPISODE_AIR",
        country="ZZ",
        accepted_assertion_id=seeded["episode_assertion"].id,
        state="CONFIRMED",
        year=2026,
        month=10,
    )
    db.add(SeriesReleaseEvent(**fields, event_key="later", day=24, precision="DAY"))
    db.add(
        SeriesReleaseEvent(
            **fields,
            event_key="time",
            day=22,
            precision="TIME",
            source_timezone="UTC",
            scheduled_at=datetime(2026, 10, 22, 20, tzinfo=timezone.utc),
        )
    )
    db.commit()
    params = {
        "from": "2026-10-23",
        "to": "2026-10-24",
        "timezone": "Asia/Kolkata",
        "limit": 1,
    }
    first = client.get("/api/v1/series/calendar", params=params).json()
    assert first["items"][0]["date"] == "2026-10-23"
    second = client.get(
        "/api/v1/series/calendar", params={**params, "cursor": first["next_cursor"]}
    ).json()
    assert second["items"][0]["date"] == "2026-10-24"
    assert second["next_cursor"] is None
    assert (
        client.get("/api/v1/series/calendar?from=9999-12-31&to=9999-12-31").status_code
        == 422
    )


def test_availability_history_country_scope_and_outage(client, seeded):
    db = seeded["db"]
    args = observation_args(seeded)
    # Ordered observations must all be historical, even on a fast test run.
    # Future evidence is intentionally excluded by the current read projection.
    args["observed_at"] -= timedelta(minutes=1)
    observe(db, **args)
    db.commit()
    base = f'/api/v1/series/{seeded["show"].id}/availability'
    assert client.get(base).json()["state"] == "PRESENT"
    assert client.get(base + "?country=US").json()["state"] == "UNKNOWN"
    assert client.get(base + "?season_number=0").json()["offers"] == []
    observe(
        db,
        **{
            **args,
            "idempotency_key": "outage",
            "state": "UNKNOWN",
            "complete": False,
            "observed_at": args["observed_at"] + timedelta(seconds=1),
        },
    )
    db.commit()
    assert client.get(base).json()["state"] == "PRESENT"
    history = client.get(base + "/history").json()["items"]
    assert len(history) == 1 and "source_url" not in history[0]
    observe(
        db,
        **{
            **args,
            "idempotency_key": "absent1",
            "state": "ABSENT",
            "observed_at": args["observed_at"] + timedelta(seconds=2),
        },
    )
    db.commit()
    assert client.get(base).json()["state"] == "PRESENT"
    observe(
        db,
        **{
            **args,
            "idempotency_key": "absent2",
            "state": "ABSENT",
            "observed_at": args["observed_at"] + timedelta(seconds=3),
        },
    )
    db.commit()
    assert client.get(base).json()["offers"][0]["state"] == "ABSENT"
    assert len(client.get(base + "/history").json()["items"]) == 2
    observe(
        db,
        **{
            **args,
            "idempotency_key": "stale-present",
            "observed_at": args["observed_at"] - timedelta(days=1),
        },
    )
    db.commit()
    assert client.get(base).json()["offers"][0]["state"] == "ABSENT"


def test_availability_scope_url_and_idempotency_validation(seeded):
    db = seeded["db"]
    args = observation_args(seeded)
    with pytest.raises(ValueError, match="scope"):
        observe(db, **{**args, "assertion_id": seeded["episode_assertion"].id})
    with pytest.raises(ValueError, match="links"):
        observe(db, **args, watch_url="https://untrusted.invalid/watch")
    first = observe(db, **args)
    db.commit()
    assert observe(db, **args).id == first.id
    with pytest.raises(ValueError, match="conflict"):
        observe(db, **{**args, "state": "ABSENT"})


def bundle():
    return {
        "rights_reference": "fixture-only-no-commercial-claim",
        "show": {
            "id": 90020,
            "name": "Fixture TV",
            "original_name": "Original",
            "first_air_date": "",
            "poster_path": "/poster.jpg",
            "credits": {
                "cast": [{"id": 999, "name": "Fixture Actor", "credit_id": "cast999"}]
            },
        },
        "seasons": [
            {
                "id": 1000,
                "season_number": 0,
                "name": "Specials",
                "air_date": "2026-01-01",
                "episodes": [
                    {
                        "id": 1001,
                        "episode_number": 1,
                        "name": "Pilot",
                        "air_date": None,
                        "runtime": 20,
                    }
                ],
            }
        ],
    }


def test_ingestion_idempotence_provenance_no_guesses(series_db, monkeypatch):
    monkeypatch.setattr(settings, "SERIES_INGESTION_ENABLED", True)
    db = series_db
    b = bundle()
    first = apply_bundle(db, b, idempotency_key="fixture")
    db.commit()
    assert apply_bundle(db, b, idempotency_key="fixture").id == first.id
    assert db.query(TVShow).count() == 1 and db.query(SeriesEpisode).count() == 1
    assert db.query(SeriesSourceAssertion).filter_by(field_name="metadata").count() == 3
    assert db.query(SeriesOffer).count() == 0
    assert db.query(SeriesContentPolicy).one().visibility == "DRAFT"
    assert db.query(SeriesEpisode).one().air_date is None
    assert db.query(SeriesCredit).count() == 1 and db.query(SeriesImage).count() == 1
    assert db.query(SeriesReleaseEvent).one().state == "ANNOUNCED"
    b["show"]["name"] = "changed"
    with pytest.raises(ValueError, match="Idempotency"):
        apply_bundle(db, b, idempotency_key="fixture")


def test_ingestion_disabled_and_quota_budget(monkeypatch):
    class Fake:
        def get(self, *args, **kwargs):
            return {"id": 1, "name": "Fixture", "season_number": 0}

    monkeypatch.setattr(settings, "SERIES_INGESTION_ENABLED", False)
    with pytest.raises(ValueError):
        fetch_bundle(Fake(), 1, rights_reference="fixture", reserve_quota=lambda: None)
    monkeypatch.setattr(settings, "SERIES_INGESTION_ENABLED", True)
    with pytest.raises(ValueError):
        fetch_bundle(
            Fake(),
            1,
            rights_reference="fixture",
            reserve_quota=lambda: None,
            season_numbers=range(9),
        )
    calls = []
    fetch_bundle(
        Fake(),
        1,
        rights_reference="fixture",
        reserve_quota=lambda: calls.append(1),
        season_numbers=[0],
    )
    assert len(calls) == 2


def test_migration_empty_reverse_and_existing_movie_preserved():
    engine = test_engine()
    existing = [
        t for t in Base.metadata.sorted_tables if not t.name.startswith("series_")
    ]
    Base.metadata.create_all(engine, tables=existing)
    spec = importlib.util.spec_from_file_location(
        "series_migration", Path("alembic/versions/s01a2026series_add_series_domain.py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "INSERT INTO movies (tmdb_id,title,adult,safety_classification,safety_risk_score,safety_public_visibility,safety_manual_override) VALUES (777777,'Migration sentinel',false,'UNKNOWN',0,'FULL',false)"
                )
            )
            before = connection.execute(text("SELECT id,title FROM movies")).all()
            columns = [
                {**c, "type": str(c["type"])}
                for c in inspect(connection).get_columns("movies")
            ]
            with Operations.context(MigrationContext.configure(connection)):
                module.upgrade()
                assert (
                    connection.execute(text("SELECT id,title FROM movies")).all()
                    == before
                )
                assert [
                    {**c, "type": str(c["type"])}
                    for c in inspect(connection).get_columns("movies")
                ] == columns
                assert (
                    len(
                        [
                            t
                            for t in inspect(connection).get_table_names()
                            if t.startswith("series_")
                        ]
                    )
                    == 25
                )
                module.downgrade()
                assert not any(
                    t.startswith("series_")
                    for t in inspect(connection).get_table_names()
                )
                module.upgrade()
                connection.execute(
                    text(
                        "INSERT INTO series_ingest_runs (source,job_kind,idempotency_key,status,created_at,updated_at) VALUES ('fixture','test','guard','PENDING',CURRENT_TIMESTAMP,CURRENT_TIMESTAMP)"
                    )
                )
                with pytest.raises(RuntimeError, match="Nonempty"):
                    module.downgrade()
                connection.execute(text("DELETE FROM series_ingest_runs"))
                module.downgrade()
    finally:
        Base.metadata.drop_all(engine, tables=existing)
        engine.dispose()
