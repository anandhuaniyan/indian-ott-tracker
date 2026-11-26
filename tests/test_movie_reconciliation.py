from datetime import date, datetime, timedelta, timezone
import copy

import pytest
from sqlalchemy import text

from app.config.settings import settings
from app.models.discovery import MovieDiscoveryCandidate, MovieDiscoveryRun
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId, AlternativeTitle, MovieCredit, Person
from app.models.operations import OperationState
from app.services.movie_reconciliation import (
    MovieReconciliationService,
    BoundedClient,
    RequestBudgetExceeded,
    reconciliation_lock,
    OPERATION,
)
from app.services.tmdb.client import TMDbRequestError


def movie_payload(ident=1541720, language="ml", release=None, status="In Production"):
    return {
        "id": ident,
        "title": "Odiyan",
        "original_title": "ഒടിയൻ",
        "original_language": language,
        "release_date": release,
        "status": status,
        "adult": False,
        "video": False,
        "poster_path": "/odiyan.jpg",
        "genres": [{"id": 27, "name": "Horror"}],
        "production_companies": [{"id": 111629, "name": "Prithviraj Productions"}],
        "production_countries": [{"iso_3166_1": "GB", "name": "United Kingdom"}],
        "external_ids": {
            "imdb_id": "tt43588013" if ident == 1541720 else f"tt{ident:08d}"
        },
        "credits": {
            "cast": [
                {
                    "id": 117690,
                    "name": "Prithviraj Sukumaran",
                    "order": 0,
                    "character": "",
                    "credit_id": "cast-1",
                }
            ],
            "crew": [
                {
                    "id": 3259226,
                    "name": "Rahul Sadasivan",
                    "job": "Director",
                    "department": "Directing",
                    "credit_id": "crew-1",
                }
            ],
        },
    }


class FakeClient:
    def __init__(self, payloads=None, feed=None):
        self.payloads = payloads or {1541720: movie_payload()}
        self.feed = feed or {
            ("ml", 1): [
                {"id": x, "title": p["title"]} for x, p in self.payloads.items()
            ]
        }
        self.calls = []
        self.requests = 0
        self.fail = {}
        self.maximum = 1000

    def get(self, path, **params):
        if self.requests >= self.maximum:
            raise RequestBudgetExceeded("budget")
        self.requests += 1
        self.calls.append((path, params))
        if path == "/discover/movie":
            items = self.feed.get(
                (params["with_original_language"], params["page"]), []
            )
            pages = max(
                (
                    p
                    for lang, p in self.feed
                    if lang == params["with_original_language"]
                ),
                default=1,
            )
            return {"results": items, "total_pages": pages}
        if path == "/movie/changes":
            return {"results": [], "total_pages": 1}
        ident = int(path.split("/")[2])
        if ident in self.fail:
            raise self.fail[ident]
        return copy.deepcopy(self.payloads[ident])


@pytest.fixture(autouse=True)
def bounded_settings(monkeypatch):
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_EXPORT_ENABLED", False)
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_BATCH_SIZE", 40)
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_MAX_IMPORTS", 5)
    monkeypatch.setattr(
        "app.services.movie_reconciliation.NotificationService.notify",
        lambda *args, **kwargs: False,
    )


def service(database, client=None):
    return MovieReconciliationService(database, client=client or FakeClient())


@pytest.mark.parametrize("release", [None, "", "2028-05-01", "2018-01-01"])
@pytest.mark.parametrize(
    "status", ["Planned", "In Production", "Post Production", "Released"]
)
def test_undated_upcoming_and_historical_movies(database, release, status):
    client = FakeClient({1541720: movie_payload(release=release, status=status)})
    report = service(database, client).run(dry_run=False)
    assert report["imports"] == 1
    m = database.query(Movie).filter_by(tmdb_id=1541720).one()
    assert m.release_date == (date.fromisoformat(release) if release else None)
    assert m.status == status
    assert not m.ott_availabilities
    assert len(m.credits) == 2
    assert m.external_ids[0].provider == "imdb"


def test_missing_date_key_is_not_fabricated(database):
    payload = movie_payload()
    payload.pop("release_date")
    report = service(database, FakeClient({1541720: payload})).run(dry_run=False)
    assert report["imports"] == 1
    assert database.query(Movie).filter_by(tmdb_id=1541720).one().release_date is None


@pytest.mark.parametrize(
    "language",
    [
        "ml",
        "ta",
        "te",
        "hi",
        "kn",
        "bn",
        "mr",
        "pa",
        "gu",
        "or",
        "as",
        "en",
        "ko",
        "ja",
        "zh",
        "es",
        "fr",
        "th",
    ],
)
def test_all_enabled_languages_and_non_indian_countries(database, language):
    payload = movie_payload(language=language)
    client = FakeClient({1541720: payload}, feed={(language, 1): [{"id": 1541720}]})
    report = service(database, client).run(dry_run=False)
    assert report["imports"] == 1
    calls = [params for path, params in client.calls if path == "/discover/movie"]
    assert all(
        not any(
            "date" in k
            or "year" in k
            or "country" in k
            or "vote_count" in k
            or "watch" in k
            for k in p
        )
        for p in calls
    )


def test_dry_run_is_read_only_and_idempotent(database):
    before = {
        t: database.execute(text(f"select count(*) from {t}")).scalar()
        for t in [
            "movies",
            "movie_discovery_candidates",
            "movie_discovery_runs",
            "operation_states",
            "external_ids",
        ]
    }
    s = service(database)
    assert s.run()["counts"]["ELIGIBLE"] == 1
    assert s.run()["counts"]["ELIGIBLE"] == 1
    after = {
        t: database.execute(text(f"select count(*) from {t}")).scalar() for t in before
    }
    assert before == after


def test_repeated_discovery_does_not_modify_existing_movie(database):
    s = service(database)
    assert s.run(dry_run=False)["imports"] == 1
    m = database.query(Movie).filter_by(tmdb_id=1541720).one()
    stamp = m.updated_at
    s2 = service(database)
    assert s2.run(dry_run=False)["counts"]["EXISTING"] == 1
    assert len([p for p, _ in s2.client.calls if p.startswith("/movie/1541720")]) == 0
    assert m.updated_at == stamp
    assert database.query(Movie).filter_by(tmdb_id=1541720).count() == 1


def test_imdb_conflict_is_review_not_merge(database):
    m = database.query(Movie).first()
    database.add(ExternalId(movie_id=m.id, provider="imdb", external_id="tt43588013"))
    database.commit()
    report = service(database).run(dry_run=False)
    assert report["counts"]["NEEDS_REVIEW"] == 1 and report["imports"] == 0
    assert (
        database.query(MovieDiscoveryCandidate)
        .filter_by(tmdb_id=1541720)
        .one()
        .matched_movie_id
        == m.id
    )


def test_no_imdb_can_be_corroborated(database):
    p = movie_payload()
    p["external_ids"] = {}
    p["credits"]["cast"].append(
        {
            "id": 1178639,
            "name": "Manju Warrier",
            "order": 1,
            "character": "",
            "credit_id": "cast-2",
        }
    )
    assert (
        service(database, FakeClient({1541720: p})).run(dry_run=False)["imports"] == 1
    )


@pytest.mark.parametrize(
    "mutation,reason",
    [
        (
            {"credits": {}, "production_companies": [], "external_ids": {}},
            "Insufficient",
        ),
        ({"adult": True}, "Adult"),
        ({"video": True}, "Adult"),
        ({"media_type": "tv"}, "TV"),
        ({"original_language": "ur"}, "Unsupported"),
        ({"runtime": 10}, "Short"),
        ({"release_date": "unknown"}, "Malformed"),
    ],
)
def test_clear_rejection_reasons(database, mutation, reason):
    p = movie_payload()
    p.update(mutation)
    report = service(database, FakeClient({1541720: p})).run()
    assert report["decisions"][0]["status"] in {"FILTERED", "TV_SERIES", "NEEDS_REVIEW"}
    assert reason in report["decisions"][0]["reason"]


def test_title_collision_requires_review_without_year_or_director_evidence(database):
    database.add(
        Movie(
            tmdb_id=461166,
            title="Odiyan",
            original_language="ml",
            release_date=date(2018, 12, 14),
        )
    )
    database.commit()
    assert service(database).run(dry_run=False)["counts"]["NEEDS_REVIEW"] == 1


def test_odiyan_2018_and_undated_remain_distinct(database):
    old = Movie(
        tmdb_id=461166,
        title="Odiyan",
        original_language="ml",
        release_date=date(2018, 12, 14),
    )
    director = Person(tmdb_id=1661860, name="V. A. Shrikumar")
    database.add_all([old, director])
    database.flush()
    database.add_all(
        [
            ExternalId(movie_id=old.id, provider="imdb", external_id="tt6707906"),
            MovieCredit(
                movie_id=old.id,
                person_id=director.id,
                credit_type="crew",
                job="Director",
                department="Directing",
            ),
        ]
    )
    database.commit()
    assert service(database).run(dry_run=False)["imports"] == 1
    assert database.query(Movie).filter(Movie.title == "Odiyan").count() == 2
    assert old.tmdb_id == 461166 and old.release_date == date(2018, 12, 14)


def test_alternate_title_conflict_is_not_silently_imported(database):
    m = database.query(Movie).first()
    m.original_language = "ml"
    database.add(AlternativeTitle(movie_id=m.id, country="IN", title="Odiyan"))
    database.commit()
    assert service(database).run()["counts"]["NEEDS_REVIEW"] == 1


def test_same_title_different_known_years_can_import(database):
    database.add(
        Movie(
            tmdb_id=461166,
            title="Odiyan",
            original_language="ml",
            release_date=date(2018, 12, 14),
        )
    )
    database.commit()
    assert (
        service(
            database, FakeClient({1541720: movie_payload(release="2028-05-01")})
        ).run(dry_run=False)["imports"]
        == 1
    )


def test_failure_retry_and_cooldown(database):
    client = FakeClient()
    client.fail[1541720] = TMDbRequestError("/movie/1541720", 503)
    assert service(database, client).run(dry_run=False)["counts"]["FAILED"] == 1
    c = database.query(MovieDiscoveryCandidate).filter_by(tmdb_id=1541720).one()
    assert service(database, FakeClient()).run(dry_run=False)["counts"]["RECENT"] >= 1
    c.last_seen_at = datetime.now(timezone.utc) - timedelta(hours=2)
    database.commit()
    report = service(database, FakeClient()).run(dry_run=False)
    assert report["imports"] == 1 and report["retries"] == 1


def test_429_stops_run_and_tracks_retry(database):
    client = FakeClient()
    client.fail[1541720] = TMDbRequestError("/movie/1541720", 429)
    report = service(database, client).run(dry_run=False)
    assert report["status"] == "RATE_LIMITED" and report["api_failures"] == 1
    assert client.requests == 3


def test_partial_page_resumes_at_item_offset(database, monkeypatch):
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_BATCH_SIZE", 1)
    payloads = {1541720: movie_payload(), 1541721: movie_payload(1541721)}
    payloads[1541721]["title"] = "Different Film"
    payloads[1541721]["original_title"] = "Different Film"
    assert service(database, FakeClient(payloads)).run(dry_run=False)["imports"] == 1
    state = database.query(OperationState).filter_by(name=OPERATION).one()
    assert state.details["offsets"]["ml"] == 1
    assert service(database, FakeClient(payloads)).run(dry_run=False)["imports"] == 1
    assert database.query(Movie).filter(Movie.tmdb_id.in_(payloads)).count() == 2


def test_concurrent_runs_are_rejected(database):
    with reconciliation_lock(database) as acquired:
        assert acquired
        assert service(database).run()["status"] == "ALREADY_RUNNING"
    assert service(database).run()["status"] == "COMPLETE"


def test_request_budget_leaves_unconsumed_candidate_for_next_run(database):
    client = FakeClient()
    client.maximum = 2
    report = service(database, client).run(dry_run=False)
    assert report["status"] == "BOUNDED" and report["imports"] == 0
    assert report["requests"] == 2
    assert service(database).run(dry_run=False)["imports"] == 1


def test_export_source_discovers_undated_movie_without_search_query(
    database, monkeypatch
):
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_EXPORT_ENABLED", True)
    client = FakeClient(feed={("ml", 1): []})
    s = MovieReconciliationService(
        database,
        client=client,
        export_loader=lambda cursor, limit: (
            [{"id": 1541720, "original_title": "ഒടിയൻ"}] if cursor < 1541720 else [],
            {"rows": 1},
        ),
    )
    assert s.run(dry_run=False)["imports"] == 1
    assert not any("search" in p for p, _ in client.calls)
    assert (
        database.query(OperationState)
        .filter_by(name=OPERATION)
        .one()
        .details["export_cursor"]
        == 1541720
    )


def test_schedule_disabled_and_original_schedules_preserved():
    from app.workers.celery_app import celery_app

    assert "movie-discovery-morning-evening" in celery_app.conf.beat_schedule
    assert "movie-discovery-weekly-reconciliation" in celery_app.conf.beat_schedule
    assert "tmdb-catalogue-weekly-reconciliation" in celery_app.conf.beat_schedule
    assert not settings.MOVIE_RECONCILIATION_ENABLED
    assert "missing-movie-reconciliation" not in celery_app.conf.beat_schedule


def test_bounded_client_does_not_make_request_after_cap(monkeypatch):
    monkeypatch.setattr(
        "app.services.tmdb.client.TMDbClient.get", lambda *_args, **_kwargs: {}
    )
    c = BoundedClient(maximum=1)
    assert c.max_retries == 1
    assert c.get("/movie/1") == {}
    with pytest.raises(RequestBudgetExceeded):
        c.get("/movie/2")
    assert c.requests == 1


def test_import_cap_leaves_candidate_queued(database, monkeypatch):
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_MAX_IMPORTS", 0)
    report = service(database).run(dry_run=False)
    assert report["counts"]["ELIGIBLE"] == 1 and report["imports"] == 0
    assert (
        database.query(MovieDiscoveryCandidate).filter_by(tmdb_id=1541720).one().status
        == "DISCOVERED"
    )
    assert database.query(Movie).filter_by(tmdb_id=1541720).first() is None


def test_admin_duplicate_disposition_preserved(database):
    now = datetime.now(timezone.utc)
    c = MovieDiscoveryCandidate(
        source="tmdb",
        external_key="1541720",
        tmdb_id=1541720,
        title="Odiyan",
        status="DUPLICATE",
        first_discovered_at=now,
        last_seen_at=now,
        match_reason="Reviewed duplicate",
    )
    database.add(c)
    database.commit()
    assert service(database).run(dry_run=False)["counts"]["DUPLICATE"] == 1
    assert c.match_reason == "Reviewed duplicate"


def test_export_download_and_scan_budgets(monkeypatch):
    import gzip, json
    from contextlib import contextmanager
    from app.services.movie_reconciliation import export_ids

    raw = [
        {"id": 99},
        {"id": 7},
        {"id": 15},
        {"id": 2},
        {"id": 3, "adult": True},
        {"id": 4, "video": True},
    ]
    compressed = gzip.compress(("\n".join(json.dumps(i) for i in raw) + "\n").encode())

    class Response:
        def raise_for_status(self):
            pass

        def iter_bytes(self):
            yield compressed

    class Client:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        @contextmanager
        def stream(self, *args):
            yield Response()

    monkeypatch.setattr("app.services.movie_reconciliation.httpx.Client", Client)
    items, meta = export_ids(2, 2, date(2026, 10, 11))
    assert [i["id"] for i in items] == [7, 15]
    assert meta["rows"] == 6 and meta["compressed_bytes"] == len(compressed)
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_EXPORT_MAX_BYTES", 1)
    with pytest.raises(RuntimeError, match="compressed"):
        export_ids(0, 1)
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_EXPORT_MAX_BYTES", 1000)
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_EXPORT_MAX_EXPANDED_BYTES", 1)
    with pytest.raises(RuntimeError, match="expanded"):
        export_ids(0, 1)


def test_source_failure_does_not_advance_cursor(database, monkeypatch):
    monkeypatch.setattr(settings, "MOVIE_RECONCILIATION_EXPORT_ENABLED", True)

    def failing(*args):
        raise RuntimeError("export temporarily unavailable")

    report = MovieReconciliationService(
        database, client=FakeClient(), export_loader=failing
    ).run(dry_run=False)
    assert report["status"] == "PARTIAL" and report["api_failures"] == 1
    state = database.query(OperationState).filter_by(name=OPERATION).one()
    assert state.details.get("export_cursor", 0) == 0 and state.last_success_at is None
    assert report["imports"] == 1  # Other sources keep working.


def test_failed_language_is_isolated(database):
    class Client(FakeClient):
        def get(self, path, **params):
            if path == "/discover/movie" and params["with_original_language"] == "ml":
                raise TMDbRequestError(path, 503)
            return super().get(path, **params)

    p = movie_payload(language="fr")
    client = Client({1541720: p}, feed={("fr", 1): [{"id": 1541720}]})
    report = service(database, client).run(dry_run=False)
    assert (
        report["imports"] == 1
        and report["api_failures"] == 1
        and report["status"] == "PARTIAL"
    )
    assert "ml" not in report["checkpoint"]["pages"]


def test_duplicate_source_candidates_are_counted(database):
    client = FakeClient(feed={("ml", 1): [{"id": 1541720}, {"id": 1541720}]})
    report = service(database, client).run(dry_run=False)
    assert report["imports"] == 1 and report["counts"]["DUPLICATE_SOURCE"] == 1


def test_task_signal_does_not_persist_dry_run_success(database, monkeypatch):
    from app.workers.celery_app import record_task_success

    class Sender:
        name = "movies.missing_reconciliation"

    monkeypatch.setattr(
        "app.database.connection.SessionLocal",
        lambda: (_ for _ in ()).throw(AssertionError("must not open DB")),
    )
    record_task_success(sender=Sender())


def test_settings_reject_unsafe_limits():
    from app.config.settings import Settings
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(_env_file=None, MOVIE_RECONCILIATION_MAX_REQUESTS=100000)


def test_large_changes_page_does_not_starve_language_scans(database):
    class ChangesClient(FakeClient):
        def get(self, path, **params):
            if path == "/movie/changes":
                self.requests += 1
                return {
                    "results": [{"id": 100 + i} for i in range(1000)],
                    "total_pages": 10,
                }
            if path.startswith("/movie/") and int(path.split("/")[2]) < 110:
                self.requests += 1
                p = movie_payload(int(path.split("/")[2]))
                p["title"] = "Different title " + str(p["id"])
                p["original_title"] = p["title"]
                return p
            return super().get(path, **params)

    report = service(database, ChangesClient()).run()
    assert report["checkpoint"]["changes_offset"] == 10
    assert any(d["source"] == "date_free_discover:ml" for d in report["decisions"])
