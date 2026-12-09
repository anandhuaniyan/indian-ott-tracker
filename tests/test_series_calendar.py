"""Tests for the date-grouped Series & Anime OTT period calendar endpoint."""

from datetime import date, datetime, timezone

from fastapi.testclient import TestClient
import pytest

from app.config.settings import settings
from app.database.connection import get_db
from app.main import app
from app.models.ott_platform import OttPlatform
from app.models.series import (
    SeriesClassification,
    SeriesContentPolicy,
    SeriesIngestRun,
    SeriesReleaseEvent,
    SeriesSeason,
    SeriesSourceAssertion,
    SeriesSubject,
)
from app.models.tv_show import TVShow


@pytest.fixture()
def series_calendar_client(database, monkeypatch):
    def override_db():
        yield database

    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)
    try:
        yield client, database
    finally:
        app.dependency_overrides.clear()


def _seed_calendar_data(db):
    ml_show = TVShow(
        tmdb_id=50101,
        name="Kerala Crime Files",
        original_language="ml",
        poster_path="/kcf.jpg",
        vote_average=8.2,
        number_of_seasons=2,
        adult=False,
    )
    en_show = TVShow(
        tmdb_id=50102,
        name="Severance",
        original_language="en",
        poster_path="/sev.jpg",
        vote_average=8.7,
        number_of_seasons=2,
        adult=False,
    )
    anime_show = TVShow(
        tmdb_id=50103,
        name="Solo Leveling",
        original_language="ja",
        poster_path="/solo.jpg",
        vote_average=8.5,
        number_of_seasons=2,
        adult=False,
    )
    db.add_all([ml_show, en_show, anime_show])
    db.flush()

    for show in (ml_show, en_show, anime_show):
        db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))

    s_ml = SeriesSeason(
        tv_show_id=ml_show.id,
        season_number=2,
        name="Season 2",
        episode_count=6,
        poster_path="/kcf-s2.jpg",
        visibility="PUBLIC",
    )
    s_en = SeriesSeason(
        tv_show_id=en_show.id,
        season_number=2,
        name="Season 2",
        episode_count=10,
        visibility="PUBLIC",
    )
    s_anime = SeriesSeason(
        tv_show_id=anime_show.id,
        season_number=2,
        name="Season 2",
        episode_count=13,
        visibility="PUBLIC",
    )
    db.add_all([s_ml, s_en, s_anime])
    db.flush()

    sub_ml = SeriesSubject(season_id=s_ml.id)
    sub_en = SeriesSubject(season_id=s_en.id)
    sub_anime = SeriesSubject(season_id=s_anime.id)
    sub_anime_show = SeriesSubject(tv_show_id=anime_show.id)
    db.add_all([sub_ml, sub_en, sub_anime, sub_anime_show])
    db.flush()

    run = SeriesIngestRun(
        source="tmdb",
        job_kind="sync",
        idempotency_key="cal-test-run",
        status="COMPLETE",
    )
    db.add(run)
    db.flush()

    assertion = SeriesSourceAssertion(
        subject_id=sub_ml.id,
        source="tmdb",
        source_url="https://www.themoviedb.org/tv/50101",
        external_key="kcf-s2",
        field_name="release",
        value={"ok": True},
        observed_at=datetime.now(timezone.utc),
        confidence=95,
        verification_state="VERIFIED",
        ingest_run_id=run.id,
        payload_digest="abc123",
    )
    db.add(assertion)
    db.flush()

    db.add(
        SeriesClassification(
            tv_show_id=anime_show.id,
            scheme="anime",
            value="anime",
            review_state="CONFIRMED",
            source_assertion_id=assertion.id,
        )
    )

    netflix = OttPlatform(name="Netflix", slug="netflix", is_active=True)
    hotstar = OttPlatform(name="JioHotstar", slug="jiohotstar", is_active=True)
    db.add_all([netflix, hotstar])
    db.flush()

    # Streaming releases in Dec 2026
    db.add_all(
        [
            SeriesReleaseEvent(
                subject_id=sub_ml.id,
                event_key="ott-ml-hotstar",
                kind="STREAMING_RELEASE",
                country="IN",
                provider_id=hotstar.id,
                year=2026,
                month=12,
                day=10,
                precision="DAY",
                state="CONFIRMED",
                is_current=True,
                accepted_assertion_id=assertion.id,
            ),
            SeriesReleaseEvent(
                subject_id=sub_ml.id,
                event_key="ott-ml-netflix",
                kind="STREAMING_RELEASE",
                country="IN",
                provider_id=netflix.id,
                year=2026,
                month=12,
                day=10,
                precision="DAY",
                state="CONFIRMED",
                is_current=True,
                accepted_assertion_id=assertion.id,
            ),
            SeriesReleaseEvent(
                subject_id=sub_en.id,
                event_key="ott-en-netflix",
                kind="STREAMING_RELEASE",
                country="IN",
                provider_id=netflix.id,
                year=2026,
                month=12,
                day=11,
                precision="DAY",
                state="CONFIRMED",
                is_current=True,
                accepted_assertion_id=assertion.id,
            ),
            SeriesReleaseEvent(
                subject_id=sub_anime.id,
                event_key="prem-anime",
                kind="SEASON_PREMIERE",
                country="ZZ",
                year=2026,
                month=12,
                day=12,
                precision="DAY",
                state="CONFIRMED",
                is_current=True,
                accepted_assertion_id=assertion.id,
            ),
        ]
    )
    db.commit()
    return {"ml": ml_show, "en": en_show, "anime": anime_show}


def test_series_period_calendar_groups_ott_and_premieres_and_isolates_indian(
    series_calendar_client, monkeypatch
):
    client, db = series_calendar_client
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)
    monkeypatch.setattr("app.services.release_status.site_date", lambda: date(2026, 12, 9))
    seeded = _seed_calendar_data(db)

    res = client.get("/api/v1/series/calendar/this-week")
    assert res.status_code == 200
    body = res.json()
    assert body["period"] == "this-week"
    assert body["start_date"] == "2026-12-07"
    assert body["end_date"] == "2026-12-13"
    assert body["ott"]["total"] == 2
    assert body["premieres"]["total"] == 1

    # Multi-provider OTT release for the same series season/date is combined cleanly
    ml_card = next(item for item in body["ott"]["items"] if item["id"] == seeded["ml"].id)
    assert ml_card["title"] == "Kerala Crime Files"
    assert ml_card["season_number"] == 2
    assert ml_card["season_label"] == "Season 2"
    assert ml_card["episode_count"] == 6
    assert ml_card["poster_path"] == "/kcf-s2.jpg"
    assert ml_card["ott_platforms"] == ["JioHotstar", "Netflix"]
    assert ml_card["url"] == f"/series/{seeded['ml'].id}"

    # Premiere card carries Anime flag
    anime_card = body["premieres"]["items"][0]
    assert anime_card["id"] == seeded["anime"].id
    assert anime_card["is_anime"] is True

    # Strict Indian language isolation: Severance (en) must NEVER appear in language=indian
    indian = client.get("/api/v1/series/calendar/this-week?language=indian")
    assert indian.status_code == 200
    indian_ids = {item["id"] for item in indian.json()["ott"]["items"]}
    assert indian_ids == {seeded["ml"].id}

    # Platform filter
    netflix_only = client.get("/api/v1/series/calendar/this-week?provider=netflix")
    assert netflix_only.status_code == 200
    assert len(netflix_only.json()["ott"]["items"]) == 2

    # Anime vs Series type filter
    anime_only = client.get("/api/v1/series/calendar/this-week?type=anime")
    assert anime_only.status_code == 200
    assert {item["id"] for item in anime_only.json()["premieres"]["items"]} == {
        seeded["anime"].id
    }

    # Month query and unknown period 404
    month_res = client.get("/api/v1/series/calendar/this-month?month=2026-12")
    assert month_res.status_code == 200
    assert month_res.json()["ott"]["total"] == 2

    assert client.get("/api/v1/series/calendar/invalid-period").status_code == 404
