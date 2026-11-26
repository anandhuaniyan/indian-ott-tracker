"""Fixture-only ingestion; database fixtures require explicit disposable targeting."""

import copy
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest
from sqlalchemy.orm import sessionmaker

from test_series_phase2 import series_db, bundle
from app.config.settings import Settings, settings
from app.models.movie import Movie
from app.models.genre import Genre
from app.models.language import Language
from app.models.tv_show import TVShow
from app.models.series import *
from app.services.series_ingestion import apply_bundle, fetch_bundle
from app.services.series_jobs import (
    discover,
    run_batch,
    scheduled_refresh,
    quota,
    SeriesDeferred,
)
from app.services.tmdb.client import TMDbRequestError


@pytest.fixture(autouse=True)
def flags(monkeypatch):
    monkeypatch.setattr(settings, "SERIES_INGESTION_ENABLED", True)
    monkeypatch.setattr(settings, "SERIES_SOURCE_RIGHTS_REFERENCE", "fixture-only")
    monkeypatch.setattr(settings, "SERIES_SCHEDULES_ENABLED", False)
    monkeypatch.setattr(settings, "SERIES_AVAILABILITY_ENABLED", False)
    monkeypatch.setattr(settings, "SERIES_AVAILABILITY_RIGHTS_REFERENCE", "")


def metadata():
    b = bundle()
    b["show"].update(
        {
            "languages": ["ml", "fr"],
            "spoken_languages": [
                {"iso_639_1": "ml", "english_name": "Malayalam"},
                {"iso_639_1": "fr", "english_name": "French"},
            ],
            "origin_country": ["IN"],
            "status": "Returning Series",
            "genres": [{"id": 16, "name": "Animation"}],
            "production_countries": [{"iso_3166_1": "IN", "name": "India"}],
            "external_ids": {"imdb_id": "tt90020"},
            "images": {
                "posters": [{"file_path": "/extra.jpg", "width": 600, "height": 900}]
            },
        }
    )
    return b


def test_defaults_off():
    clean = Settings(_env_file=None)
    assert not any(
        [
            clean.SERIES_ENABLED,
            clean.SERIES_ACCOUNT_ENABLED,
            clean.SERIES_INGESTION_ENABLED,
            clean.SERIES_SCHEDULES_ENABLED,
            clean.SERIES_AVAILABILITY_ENABLED,
        ]
    )


def test_metadata_repeat_and_movie_protected(series_db):
    db = series_db
    movie = Movie(tmdb_id=90020, title="Movie must stay", adult=False)
    db.add(movie)
    db.commit()
    for key in ("first", "next"):
        apply_bundle(db, metadata(), idempotency_key=key)
        db.commit()
    assert (
        db.query(TVShow).count()
        == db.query(SeriesSeason).count()
        == db.query(SeriesEpisode).count()
        == 1
    )
    assert db.query(SeriesImage).count() == 2
    assert db.query(SeriesCredit).count() == 1
    assert db.query(SeriesExternalId).count() == 4
    assert db.query(Language).count() == 2
    assert db.query(Movie).one().title == "Movie must stay"
    assert db.query(SeriesClassification).one().scheme == "animation"
    assert db.query(SeriesClassification).one().review_state == "CANDIDATE"
    assert db.query(SeriesOffer).count() == 0


def test_draft_refresh_manual_and_public_lock(series_db):
    db = series_db
    b = metadata()
    apply_bundle(db, b, idempotency_key="first")
    db.commit()
    show = db.query(TVShow).one()
    show.overview = "Human reviewed synopsis"
    db.commit()
    b["show"].update(
        name="Changed title", overview="Lower source synopsis", status="Ended"
    )
    b["seasons"][0]["episodes"][0].update(name="Corrected episode", runtime=21)
    apply_bundle(db, b, idempotency_key="second")
    db.commit()
    assert show.name == "Changed title" and show.status == "Ended"
    assert show.overview == "Human reviewed synopsis"
    assert db.query(SeriesEpisode).one().name == "Corrected episode"
    db.query(SeriesContentPolicy).one().visibility = "PUBLIC"
    db.commit()
    b["show"]["name"] = "Do not publish silently"
    b["seasons"][0]["episodes"][0]["name"] = "Do not change episode"
    apply_bundle(db, b, idempotency_key="third")
    db.commit()
    assert (
        show.name == "Changed title"
        and db.query(SeriesEpisode).one().name == "Corrected episode"
    )


def test_existing_unowned_values_and_source_removal_preserved(series_db):
    db = series_db
    show = TVShow(tmdb_id=90020, name="Existing selected", adult=False)
    db.add(show)
    db.commit()
    b = metadata()
    apply_bundle(db, b, idempotency_key="first")
    db.commit()
    assert show.name == "Existing selected"
    b["seasons"] = []
    b["show"]["name"] = "Unsupported correction"
    apply_bundle(db, b, idempotency_key="second")
    db.commit()
    assert show.name == "Existing selected" and db.query(SeriesEpisode).count() == 1


def test_date_corrections_history_and_review_protection(series_db):
    db = series_db
    b = bundle()
    apply_bundle(db, b, idempotency_key="1")
    db.commit()
    b["seasons"][0]["air_date"] = "2026-02-01"
    apply_bundle(db, b, idempotency_key="2")
    db.commit()
    assert db.query(SeriesReleaseEvent).count() == 2
    current = db.query(SeriesReleaseEvent).filter_by(is_current=True).one()
    assert current.month == 2 and current.supersedes_event_id
    current.state = "CONFIRMED"
    db.commit()
    b["seasons"][0]["air_date"] = "2026-03-01"
    apply_bundle(db, b, idempotency_key="3")
    db.commit()
    assert db.query(SeriesReleaseEvent).count() == 2
    assert db.query(SeriesSeason).one().air_date.month == 2


def test_genre_namespace_collision_and_no_auto_anime(series_db):
    db = series_db
    movie_genre = Genre(tmdb_id=16, name="Movie Animation", slug="animation")
    tv_genre = Genre(name="Reviewed TV Animation", slug="tv-animation")
    db.add_all([movie_genre, tv_genre])
    db.flush()
    db.add(
        SeriesGenreSourceMap(
            source="tmdb_tv", source_genre_id="16", genre_id=tv_genre.id
        )
    )
    db.commit()
    b = metadata()
    b["show"]["origin_country"] = ["JP"]
    apply_bundle(db, b, idempotency_key="1")
    db.commit()
    assert db.query(TVShow).one().genres == [tv_genre]
    assert movie_genre.name == "Movie Animation"
    assert {c.scheme for c in db.query(SeriesClassification)} == {"animation", "anime"}
    assert (
        not db.query(SeriesClassification).filter_by(review_state="CONFIRMED").count()
    )


class FakeSource:
    def __init__(self, fail=None):
        self.calls = []
        self.fail = fail

    def get(self, endpoint, **params):
        self.calls.append((endpoint, params))
        ident = int(endpoint.split("/")[2]) if endpoint.startswith("/tv/") else None
        if self.fail is not None and ident == self.fail:
            raise TMDbRequestError(endpoint, 503)
        if endpoint == "/discover/tv":
            return {"results": [{"id": 90020}, {"id": 90021}], "total_pages": 2}
        if "/season/" in endpoint:
            s = copy.deepcopy(bundle()["seasons"][0])
            s["season_number"] = int(endpoint.rsplit("/", 1)[1])
            s["id"] += (ident - 90020) * 100 + s["season_number"] * 10
            s["episodes"][0]["id"] = s["id"] + 1
            return s
        s = copy.deepcopy(metadata()["show"])
        s["id"] = ident
        s["external_ids"] = {}
        s["seasons"] = [{"season_number": x} for x in (0, 1, 2, 3)]
        return s


def test_discovery_worldwide_and_explicit_priority():
    client = FakeSource()
    reserve = Mock()
    assert discover(client, reserve)[0] == [90020, 90021]
    assert "with_origin_country" not in client.calls[0][1]
    discover(client, reserve, origin="IN", language="ml")
    assert client.calls[-1][1]["with_origin_country"] == "IN"
    with pytest.raises(ValueError):
        discover(client, reserve, page=501)


def test_bounded_season_resume_and_quota_before_each_request():
    c = FakeSource()
    reserve = Mock()
    b = fetch_bundle(
        c,
        90020,
        rights_reference="fixture",
        reserve_quota=reserve,
        discover_seasons=True,
        season_offset=2,
        max_seasons=2,
    )
    assert [s["season_number"] for s in b["seasons"]] == [2, 3]
    assert b["season_scan_complete"] and b["next_season_offset"] == 4
    assert reserve.call_count == len(c.calls) == 3


def test_failed_bundle_atomicity(series_db):
    db = series_db
    b = bundle()
    b["seasons"][0]["episodes"][0]["runtime"] = -1
    with pytest.raises(Exception):
        with db.begin():
            apply_bundle(db, b, idempotency_key="bad")
    assert db.query(TVShow).count() == db.query(SeriesIngestRun).count() == 0


def test_availability_staged_scoped_and_locked_preserved(series_db, monkeypatch):
    from app.models.ott_platform import OttPlatform

    db = series_db
    monkeypatch.setattr(settings, "SERIES_AVAILABILITY_ENABLED", True)
    monkeypatch.setattr(
        settings, "SERIES_AVAILABILITY_RIGHTS_REFERENCE", "fixture-provider-rights"
    )
    p = OttPlatform(name="Fixture Provider", slug="fixture-provider")
    db.add(p)
    db.flush()
    db.add(
        SeriesProviderSourceMap(
            source="tmdb_watch", external_provider_id="8", platform_id=p.id
        )
    )
    db.commit()
    b = metadata()
    b["observed_at"] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
    b["providers"] = [
        {
            "season_number": None,
            "payload": {
                "results": {
                    "IN": {
                        "link": "https://www.themoviedb.org/tv/90020/watch",
                        "flatrate": [{"provider_id": 8}],
                    },
                    "FR": {
                        "link": "https://www.themoviedb.org/tv/90020/watch",
                        "rent": [{"provider_id": 8}],
                    },
                }
            },
        }
    ]
    apply_bundle(db, b, idempotency_key="first")
    db.commit()
    assert db.query(SeriesOffer).count() == 0
    assert db.query(SeriesAvailabilityObservation).count() == 2
    assert {o.country for o in db.query(SeriesAvailabilityObservation)} == {"IN", "FR"}
    assert all(
        o.source_scope == "SERIES" for o in db.query(SeriesAvailabilityObservation)
    )
    assert db.query(SeriesOfferDecision).count() == 0
    # Supplied territory links remain exact in evidence; the older UI's stricter
    # query-free link policy does not discard otherwise usable observations.
    b["providers"][0]["payload"]["results"]["IN"]["link"] += "?locale=IN"
    apply_bundle(db, b, idempotency_key="locale-link")
    db.commit()
    assert db.query(SeriesAvailabilityObservation).count() == 4


def test_bad_provider_link_rolls_back(series_db, monkeypatch):
    from app.models.ott_platform import OttPlatform

    monkeypatch.setattr(settings, "SERIES_AVAILABILITY_ENABLED", True)
    monkeypatch.setattr(settings, "SERIES_AVAILABILITY_RIGHTS_REFERENCE", "fixture")
    db = series_db
    p = OttPlatform(name="Fixture", slug="fixture")
    db.add(p)
    db.flush()
    db.add(
        SeriesProviderSourceMap(
            source="tmdb_watch", external_provider_id="8", platform_id=p.id
        )
    )
    db.commit()
    b = bundle()
    b["observed_at"] = datetime.now(timezone.utc).isoformat()
    b["providers"] = [
        {
            "season_number": None,
            "payload": {
                "results": {
                    "IN": {
                        "link": "https://evil.invalid/watch",
                        "flatrate": [{"provider_id": 8}],
                    }
                }
            },
        }
    ]
    with pytest.raises(ValueError):
        with db.begin():
            apply_bundle(db, b, idempotency_key="bad")
    assert db.query(TVShow).count() == 0


def test_worker_default_off_no_connections(monkeypatch):
    from app.workers.series_tasks import refresh, series_schedule

    monkeypatch.setattr(settings, "SERIES_SCHEDULES_ENABLED", False)
    assert refresh.run() == {"status": "DISABLED"} and series_schedule() == {}
    assert (
        scheduled_refresh(
            Mock(side_effect=AssertionError("No DB")), kind="metadata", tick_key="1"
        )["status"]
        == "DISABLED"
    )


@pytest.mark.parametrize("kind", ["metadata", "announcements", "availability"])
def test_postgres_batch_resume(series_db, monkeypatch, kind):
    db = series_db
    if db.bind.dialect.name != "postgresql":
        pytest.skip("Disposable PostgreSQL lease test")
    monkeypatch.setattr(settings, "SERIES_AVAILABILITY_ENABLED", False)
    factory = sessionmaker(bind=db.bind)
    c = FakeSource(fail=90021)
    if kind == "availability":
        assert (
            run_batch(
                factory, c, lambda: None, ids=[90020], job_key="batch", kind=kind
            )["status"]
            == "DISABLED"
        )
        assert not c.calls
        return
    result = run_batch(
        factory, c, lambda: None, ids=[90020, 90021], job_key="batch", kind=kind
    )
    assert result == {"status": "DEFERRED", "failure_code": "SOURCE_TRANSIENT"}
    db.expire_all()
    assert db.query(TVShow).count() == 1
    c = FakeSource()
    assert (
        run_batch(
            factory, c, lambda: None, ids=[90020, 90021], job_key="batch", kind=kind
        )["status"]
        == "COMPLETE"
    )
    assert all("/90020" not in path for path, _ in c.calls)
    calls = len(c.calls)
    assert (
        run_batch(
            factory, c, lambda: None, ids=[90020, 90021], job_key="batch", kind=kind
        )["status"]
        == "COMPLETE"
    )
    assert len(c.calls) == calls
    db.expire_all()
    assert db.query(TVShow).count() == 2


def test_postgres_quota_and_schedule_resume(series_db, monkeypatch):
    db = series_db
    if db.bind.dialect.name != "postgresql":
        pytest.skip("Disposable PostgreSQL coordination test")
    factory = sessionmaker(bind=db.bind)
    reserve = quota(factory)
    reserve()
    with pytest.raises(SeriesDeferred):
        reserve()
    monkeypatch.setattr(settings, "SERIES_SOURCE_DAILY_REQUESTS", 1)
    with pytest.raises(SeriesDeferred):
        reserve()


def test_postgres_scheduler_all_seasons_and_discovery_page_tail(series_db, monkeypatch):
    from app.services import series_jobs

    db = series_db
    if db.bind.dialect.name != "postgresql":
        pytest.skip("Disposable PostgreSQL coordination test")
    monkeypatch.setattr(settings, "SERIES_SCHEDULES_ENABLED", True)
    monkeypatch.setattr(settings, "SERIES_IMPORT_BATCH_SIZE", 1)
    monkeypatch.setattr(series_jobs, "quota", lambda _: lambda: None)
    factory = sessionmaker(bind=db.bind)
    c = FakeSource()
    # Two windows per title; page tail must not be lost to the bounded batch.
    for tick in ("01", "02", "03", "04"):
        assert (
            scheduled_refresh(factory, kind="announcements", tick_key=tick, client=c)[
                "status"
            ]
            == "COMPLETE"
        )
    db.expire_all()
    assert db.query(TVShow).count() == 2
    assert db.query(SeriesSeason).count() == 8
    assert db.query(SeriesEpisode).count() == 8
    assert sum(path == "/discover/tv" for path, _ in c.calls) == 1
    before = len(c.calls)
    assert (
        scheduled_refresh(factory, kind="announcements", tick_key="04", client=c)[
            "status"
        ]
        == "ALREADY_COMPLETE"
    )
    assert len(c.calls) == before


def test_stale_source_cannot_rewind_draft(series_db):
    b = bundle()
    db = series_db
    b["observed_at"] = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    apply_bundle(db, b, idempotency_key="newer")
    db.commit()
    b["show"]["name"] = "Stale source"
    b["observed_at"] = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
    apply_bundle(db, b, idempotency_key="older")
    db.commit()
    assert db.query(TVShow).one().name == "Fixture TV"


def test_episode_guest_cast_and_still_provenance(series_db):
    b = bundle()
    db = series_db
    b["seasons"][0]["episodes"][0].update(
        still_path="/still.jpg",
        guest_stars=[{"id": 555, "name": "Synthetic Guest", "credit_id": "guest555"}],
        crew=[{"id": 556, "name": "Synthetic Director", "job": "Director"}],
    )
    apply_bundle(db, b, idempotency_key="episode-credits")
    db.commit()
    assert (
        db.query(SeriesImage).filter_by(image_type="still").one().rights_reference
        == b["rights_reference"]
    )
    episode_subject = (
        db.query(SeriesSubject).filter(SeriesSubject.episode_id.isnot(None)).one()
    )
    assert db.query(SeriesCredit).filter_by(subject_id=episode_subject.id).count() == 2


def test_worker_schedule_and_signals_isolated(monkeypatch):
    from app.workers.series_tasks import series_schedule
    from app.workers.celery_app import (
        celery_app,
        notify_task_failure,
        record_task_success,
    )

    assert celery_app.conf.task_routes["series.refresh"]["queue"] == "series_ingestion"
    monkeypatch.setattr(settings, "SERIES_SCHEDULES_ENABLED", True)
    entries = series_schedule()
    assert len(entries) == 7
    assert all(x["options"]["queue"] == "series_ingestion" for x in entries.values())
    notify_task_failure(
        sender=Mock(**{"name": "series.refresh"}), exception=RuntimeError("synthetic")
    )
    record_task_success(sender=Mock(**{"name": "series.refresh"}))


def test_verified_assertion_freezes_even_unchanged_values(series_db):
    db = series_db
    b = bundle()
    apply_bundle(db, b, idempotency_key="initial")
    db.commit()
    evidence = db.query(SeriesSourceAssertion).filter_by(field_name="metadata").first()
    evidence.verification_state = "VERIFIED"
    db.commit()
    b["show"]["name"] = "Source correction requires review"
    apply_bundle(db, b, idempotency_key="refresh")
    db.commit()
    assert db.query(TVShow).one().name == "Fixture TV"


def test_missing_importer_artwork_filled_without_erasure(series_db):
    db = series_db
    b = bundle()
    b["show"]["poster_path"] = None
    apply_bundle(db, b, idempotency_key="initial")
    db.commit()
    b["show"]["poster_path"] = "/later.jpg"
    apply_bundle(db, b, idempotency_key="refresh")
    db.commit()
    assert db.query(TVShow).one().poster_path == "/later.jpg"
    b["show"]["poster_path"] = None
    apply_bundle(db, b, idempotency_key="empty")
    db.commit()
    assert db.query(TVShow).one().poster_path == "/later.jpg"


def test_postgres_concurrent_duplicate_import(series_db):
    from concurrent.futures import ThreadPoolExecutor

    db = series_db
    if db.bind.dialect.name != "postgresql":
        pytest.skip("Disposable PostgreSQL concurrent identity test")
    factory = sessionmaker(bind=db.bind)

    def ingest(_):
        with factory() as other, other.begin():
            return apply_bundle(
                other, bundle(), idempotency_key="same-concurrent-key"
            ).id

    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = list(pool.map(ingest, range(2)))
    assert ids[0] == ids[1]
    assert db.query(TVShow).count() == db.query(SeriesEpisode).count() == 1


def test_refresh_reason_filters_are_bounded(series_db):
    from app.services.series_jobs import refresh_candidates

    db = series_db
    db.add_all(
        [
            TVShow(
                tmdb_id=100, name="Returning", status="Returning Series", adult=False
            ),
            TVShow(
                tmdb_id=101,
                name="Ended",
                status="Ended",
                poster_path="/p.jpg",
                backdrop_path="/b.jpg",
                adult=False,
            ),
        ]
    )
    db.commit()
    assert [r.tmdb_id for r in refresh_candidates(db, "upcoming_episodes", 0, 10)] == [
        100
    ]
    assert [r.tmdb_id for r in refresh_candidates(db, "artwork", 0, 10)] == [100]
    assert len(refresh_candidates(db, "metadata", 0, 1)) == 1


def test_postgres_discovery_failure_is_sanitized_and_resumable(series_db, monkeypatch):
    from app.services import series_jobs

    db = series_db
    if db.bind.dialect.name != "postgresql":
        pytest.skip("Disposable PostgreSQL checkpoint test")
    monkeypatch.setattr(settings, "SERIES_SCHEDULES_ENABLED", True)
    monkeypatch.setattr(series_jobs, "quota", lambda _: lambda: None)
    c = Mock()
    c.get.side_effect = TMDbRequestError("/discover/tv", 429)
    result = scheduled_refresh(
        sessionmaker(bind=db.bind), kind="announcements", tick_key="1", client=c
    )
    assert result == {"status": "DEFERRED", "failure_code": "SOURCE_TRANSIENT"}
    db.expire_all()
    cursor = db.query(SeriesIngestRun).one()
    assert cursor.failure_code == "SOURCE_TRANSIENT" and cursor.checkpoint["page"] == 1


def test_new_episode_updates_owned_count_without_deleting_old(series_db):
    db = series_db
    b = bundle()
    apply_bundle(db, b, idempotency_key="initial")
    db.commit()
    b["seasons"][0]["episodes"].append(
        {"id": 1002, "episode_number": 2, "name": "New episode", "runtime": 25}
    )
    apply_bundle(db, b, idempotency_key="new-episode")
    db.commit()
    assert (
        db.query(SeriesEpisode).count()
        == db.query(SeriesSeason).one().episode_count
        == 2
    )


def test_zero_runtime_is_unknown_not_erasure(series_db):
    db = series_db
    b = bundle()
    b["seasons"][0]["episodes"][0]["runtime"] = 0
    apply_bundle(db, b, idempotency_key="unknown")
    db.commit()
    assert db.query(SeriesEpisode).one().runtime_minutes is None
    b["seasons"][0]["episodes"][0]["runtime"] = 24
    apply_bundle(db, b, idempotency_key="known")
    db.commit()
    b["seasons"][0]["episodes"][0]["runtime"] = 0
    apply_bundle(db, b, idempotency_key="missing-again")
    db.commit()
    assert db.query(SeriesEpisode).one().runtime_minutes == 24
