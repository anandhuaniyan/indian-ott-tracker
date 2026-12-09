"""Tests for the dedicated TV Series Deep Search service and public endpoint."""

from datetime import date

from fastapi.testclient import TestClient
import pytest

from app.config.settings import settings
from app.database.connection import get_db
from app.main import app
from app.models.series import SeriesContentPolicy
from app.models.tv_show import TVShow


class _FakeTMDbTVClient:
    def __init__(self, responses: dict):
        self.responses = responses
        self.calls: list[tuple[str, dict]] = []

    def get(self, endpoint: str, **params):
        self.calls.append((endpoint, params))
        handler = self.responses.get(endpoint)
        if callable(handler):
            return handler(params)
        if endpoint not in self.responses:
            raise AssertionError(f"Unexpected TMDB endpoint called: {endpoint}")
        return handler


@pytest.fixture()
def series_deep_client(database, monkeypatch):
    def override_db():
        yield database

    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    monkeypatch.setattr(settings, "TMDB_API_KEY", "test-tmdb-key")
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)
    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)
    try:
        yield client, database
    finally:
        app.dependency_overrides.clear()


def test_series_deep_search_returns_tv_only_with_in_providers_and_library_match(
    series_deep_client, monkeypatch
):
    client, db = series_deep_client

    # Seed one PUBLIC local TV show matching TMDB 1001 and one DRAFT show matching 1002
    public_show = TVShow(
        tmdb_id=1001,
        name="Kerala Crime Files",
        original_name="Kerala Crime Files",
        first_air_date=date(2023, 6, 23),
        number_of_seasons=2,
        original_language="ml",
        adult=False,
    )
    draft_show = TVShow(
        tmdb_id=1002,
        name="Suzhal",
        original_name="Suzhal",
        first_air_date=date(2022, 6, 17),
        number_of_seasons=1,
        original_language="ta",
        adult=False,
    )
    db.add_all([public_show, draft_show])
    db.flush()
    db.add_all(
        [
            SeriesContentPolicy(tv_show_id=public_show.id, visibility="PUBLIC"),
            SeriesContentPolicy(tv_show_id=draft_show.id, visibility="DRAFT"),
        ]
    )
    db.commit()

    fake_client = _FakeTMDbTVClient(
        {
            "/search/tv": {
                "page": 1,
                "total_pages": 1,
                "total_results": 2,
                "results": [
                    {
                        "id": 1001,
                        "name": "Kerala Crime Files",
                        "original_name": "Kerala Crime Files",
                        "first_air_date": "2023-06-23",
                        "original_language": "ml",
                        "overview": "A murder investigation in Ernakulam.",
                        "poster_path": "/kcf.jpg",
                        "popularity": 42.5,
                        "genre_ids": [80, 18],
                    },
                    {
                        "id": 1002,
                        "name": "Suzhal - The Vortex",
                        "original_name": "Suzhal",
                        "first_air_date": "2022-06-17",
                        "original_language": "ta",
                        "overview": "A missing person investigation in a small town.",
                        "poster_path": "/suzhal.jpg",
                        "popularity": 38.0,
                        "genre_ids": [9648],
                    },
                ],
            },
            "/tv/1001": {
                "id": 1001,
                "name": "Kerala Crime Files",
                "first_air_date": "2023-06-23",
                "original_language": "ml",
                "number_of_seasons": 2,
                "status": "Returning Series",
                "watch/providers": {
                    "results": {
                        "IN": {
                            "flatrate": [
                                {"provider_id": 122, "provider_name": "Disney Plus Hotstar", "logo_path": "/jh.png"}
                            ]
                        }
                    }
                },
            },
            "/tv/1002": {
                "id": 1002,
                "name": "Suzhal - The Vortex",
                "first_air_date": "2022-06-17",
                "original_language": "ta",
                "number_of_seasons": 2,
                "status": "Returning Series",
                "watch/providers": {
                    "results": {
                        "IN": {
                            "flatrate": [
                                {"provider_id": 119, "provider_name": "Amazon Prime Video", "logo_path": "/pv.png"}
                            ]
                        }
                    }
                },
            },
        }
    )

    from app.services.series_deep_search import SeriesDeepSearchService

    monkeypatch.setattr(
        "app.services.series_deep_search.SeriesDeepSearchService.__init__",
        lambda self, session: (
            setattr(self, "db", session)
            or setattr(self, "client", fake_client)
            or setattr(self, "cache", None)
        ),
    )

    resp = client.post("/api/v1/series/deep-search", json={"q": "Crime"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["source"] == "live"
    assert len(body["results"]) == 2

    # Confirm strictly TV endpoints called (no /search/movie)
    endpoints = [ep for ep, _ in fake_client.calls]
    assert "/search/tv" in endpoints
    assert not any("movie" in ep for ep in endpoints)

    by_id = {item["tmdb_id"]: item for item in body["results"]}
    kcf = by_id[1001]
    assert kcf["in_library"] is True
    assert kcf["local_series_id"] == public_show.id
    assert kcf["url"] == f"/series/{public_show.id}"
    assert kcf["first_air_year"] == 2023
    assert kcf["number_of_seasons"] == 2
    assert kcf["original_language"] == "ml"
    assert kcf["suggested_platform"] == "JioHotstar"
    assert kcf["watch_providers_in"][0]["name"] == "JioHotstar"

    # DRAFT show must NOT be marked in_library publicly
    suzhal = by_id[1002]
    assert suzhal["in_library"] is False
    assert suzhal["local_series_id"] is None
    assert suzhal["suggested_platform"] == "Prime Video"


def test_series_deep_search_language_filter_and_anime_detection(
    series_deep_client, monkeypatch
):
    client, _db = series_deep_client

    fake_client = _FakeTMDbTVClient(
        {
            "/search/tv": {
                "page": 1,
                "total_pages": 1,
                "total_results": 2,
                "results": [
                    {
                        "id": 2001,
                        "name": "Solo Leveling",
                        "original_name": "俺だけレベルアップな件",
                        "first_air_date": "2024-01-07",
                        "original_language": "ja",
                        "poster_path": "/sl.jpg",
                        "popularity": 120.0,
                        "genre_ids": [16, 10759],
                    },
                    {
                        "id": 2002,
                        "name": "Leveling Up",
                        "original_name": "Leveling Up",
                        "first_air_date": "2023-05-01",
                        "original_language": "en",
                        "poster_path": "/en.jpg",
                        "popularity": 20.0,
                        "genre_ids": [18],
                    },
                ],
            },
            "/tv/2001": {
                "id": 2001,
                "name": "Solo Leveling",
                "first_air_date": "2024-01-07",
                "original_language": "ja",
                "number_of_seasons": 2,
                "genres": [{"id": 16, "name": "Animation"}],
                "watch/providers": {"results": {"IN": {"flatrate": [{"provider_id": 8, "provider_name": "Netflix"}]}}},
            },
        }
    )

    monkeypatch.setattr(
        "app.services.series_deep_search.SeriesDeepSearchService.__init__",
        lambda self, session: (
            setattr(self, "db", session)
            or setattr(self, "client", fake_client)
            or setattr(self, "cache", None)
        ),
    )

    resp = client.post(
        "/api/v1/series/deep-search",
        json={"q": "Leveling", "language": "anime", "year": 2024},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["results"]) == 1
    item = data["results"][0]
    assert item["tmdb_id"] == 2001
    assert item["is_anime"] is True
    assert item["original_language"] == "ja"
    assert item["suggested_platform"] == "Netflix"

    # Verify year param mapped to first_air_date_year
    assert fake_client.calls[0][1]["first_air_date_year"] == 2024


def test_series_deep_search_validation_and_unconfigured(series_deep_client, monkeypatch):
    client, _db = series_deep_client
    assert client.post("/api/v1/series/deep-search", json={"q": "   "}).status_code == 422

    monkeypatch.setattr(settings, "TMDB_API_KEY", "")
    monkeypatch.setattr(settings, "TMDB_ACCESS_TOKEN", "")
    resp = client.post("/api/v1/series/deep-search", json={"q": "Panchayat"})
    assert resp.status_code == 503
