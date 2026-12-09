"""Comprehensive tests for the Request a Series workflow (public + admin)."""

from datetime import date
import hashlib

from fastapi.testclient import TestClient
import pytest

from app.config.settings import settings
from app.database.connection import get_db
from app.main import app
from app.models.operations import AdminAuditLog, SeriesRequest
from app.models.series import SeriesContentPolicy, SeriesSeason
from app.models.tv_show import TVShow


@pytest.fixture()
def series_req_client(database, monkeypatch):
    def override_db():
        yield database

    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    monkeypatch.setattr(
        "app.services.series_requests.notify_new_series_request",
        lambda *_args, **_kwargs: None,
    )
    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)
    try:
        yield client, database
    finally:
        app.dependency_overrides.clear()


def _login_admin(client, monkeypatch):
    salt = b"0123456789abcdef"
    password = "admin test password"
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 1000).hex()
    monkeypatch.setattr(
        settings, "ADMIN_PASSWORD_HASH", f"pbkdf2_sha256$1000${salt.hex()}${digest}"
    )
    resp = client.post("/api/v1/admin/login", json={"password": password})
    assert resp.status_code == 200


def test_create_series_request_success_and_alias(series_req_client, monkeypatch):
    client, db = series_req_client
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)

    resp = client.post(
        "/api/v1/series/requests",
        json={
            "title": "Aaranyak Returns",
            "original_language": "hi",
            "season_number": 2,
            "platform": "Netflix",
            "external_url": "https://www.themoviedb.org/tv/134567-aaranyak",
            "notes": "Confirmed renewal announced",
            "requester_email": "Fan@Example.com",
        },
    )
    assert resp.status_code == 201
    assert resp.headers.get("cache-control") == "no-store, private"
    data = resp.json()
    assert data["request_id"].startswith("SREQ-")
    assert data["title"] == "Aaranyak Returns"
    assert data["original_language"] == "hi"
    assert data["season_number"] == 2
    assert data["platform"] == "Netflix"
    assert data["request_count"] == 1
    assert data["status"] == "pending"
    assert data["duplicate"] is False
    assert data["already_exists"] is False
    assert "requester_email" not in data

    row = db.query(SeriesRequest).filter_by(request_id=data["request_id"]).one()
    assert row.tmdb_id == 134567
    assert row.requester_email == "fan@example.com"

    # Alias endpoint also works for anime language shorthand
    alias_resp = client.post(
        "/api/v1/series-requests",
        json={
            "title": "Dandadan",
            "original_language": "anime",
            "season_number": 1,
            "platform": "Netflix",
        },
    )
    assert alias_resp.status_code == 201
    alias_data = alias_resp.json()
    assert alias_data["original_language"] == "ja"
    assert alias_data["is_anime"] is True


def test_duplicate_pending_request_increments_vote_and_respects_season(
    series_req_client, monkeypatch
):
    client, db = series_req_client
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)

    first = client.post(
        "/api/v1/series/requests",
        json={
            "title": "Kerala Crime Files",
            "original_language": "ml",
            "season_number": 2,
            "platform": "JioHotstar",
        },
    )
    assert first.status_code == 201
    req_id = first.json()["request_id"]

    # Same normalized title (extra spaces, different casing) + same season -> duplicate upvote
    dup = client.post(
        "/api/v1/series/requests",
        json={
            "title": "  kerala   crime  files ",
            "original_language": "ml",
            "season_number": 2,
        },
    )
    assert dup.status_code == 200
    dup_data = dup.json()
    assert dup_data["duplicate"] is True
    assert dup_data["already_exists"] is False
    assert dup_data["request_id"] == req_id
    assert dup_data["request_count"] == 2

    # Different season (Season 3) creates a new separate request
    s3 = client.post(
        "/api/v1/series/requests",
        json={
            "title": "Kerala Crime Files",
            "original_language": "ml",
            "season_number": 3,
        },
    )
    assert s3.status_code == 201
    assert s3.json()["request_id"] != req_id
    assert s3.json()["request_count"] == 1
    assert db.query(SeriesRequest).count() == 2


def test_already_in_catalog_detection(series_req_client, monkeypatch):
    client, db = series_req_client
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)

    show = TVShow(
        tmdb_id=55501,
        name="Suzhal - The Vortex",
        original_name="Suzhal",
        original_language="ta",
        first_air_date=date(2022, 6, 17),
        number_of_seasons=1,
        adult=False,
    )
    db.add(show)
    db.flush()
    db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))
    db.add(
        SeriesSeason(
            tv_show_id=show.id,
            season_number=1,
            name="Season 1",
            visibility="PUBLIC",
        )
    )
    db.commit()

    # Season 1 is live -> returns already_exists=True with /series/{id} link
    resp = client.post(
        "/api/v1/series/requests",
        json={
            "title": "Suzhal - The Vortex",
            "original_language": "ta",
            "season_number": 1,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["already_exists"] is True
    assert body["series"]["id"] == show.id
    assert body["series"]["url"] == f"/series/{show.id}"
    assert db.query(SeriesRequest).count() == 0

    # Season 2 is NOT live yet -> creates request cleanly
    s2 = client.post(
        "/api/v1/series/requests",
        json={
            "title": "Suzhal - The Vortex",
            "original_language": "ta",
            "season_number": 2,
            "platform": "Prime Video",
        },
    )
    assert s2.status_code == 201
    assert db.query(SeriesRequest).count() == 1


def test_validation_honeypot_and_rate_limit(series_req_client):
    client, _db = series_req_client

    # Missing/short title -> 422
    assert (
        client.post(
            "/api/v1/series/requests",
            json={"title": "A", "original_language": "ml"},
        ).status_code
        == 422
    )
    # Invalid language -> 422
    assert (
        client.post(
            "/api/v1/series/requests",
            json={"title": "Valid Show", "original_language": "zz"},
        ).status_code
        == 422
    )
    # Invalid external_url scheme -> 422
    assert (
        client.post(
            "/api/v1/series/requests",
            json={
                "title": "Valid Show",
                "original_language": "ml",
                "external_url": "javascript:alert(1)",
            },
        ).status_code
        == 422
    )
    # Honeypot filled -> 422 spam rejection
    spam = client.post(
        "/api/v1/series/requests",
        json={
            "title": "Valid Show",
            "original_language": "ml",
            "website": "https://spam.invalid",
        },
    )
    assert spam.status_code == 422

    # Rate-limit triggers 429 on 6th request from same client IP
    for idx in range(5):
        r = client.post(
            "/api/v1/series/requests",
            json={"title": f"Rate Test Series {idx}", "original_language": "ml"},
        )
        assert r.status_code == 201
    blocked = client.post(
        "/api/v1/series/requests",
        json={"title": "Rate Test Series 5", "original_language": "ml"},
    )
    assert blocked.status_code == 429


def test_admin_series_requests_workflow_and_delete(series_req_client, monkeypatch):
    client, db = series_req_client
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)

    # Unauthenticated admin calls fail
    assert client.get("/api/v1/admin/series/requests").status_code == 401
    assert (
        client.patch(
            "/api/v1/admin/series/requests/SREQ-NONE", json={"status": "approved"}
        ).status_code
        == 401
    )

    # Create two requests + one live show
    show = TVShow(
        tmdb_id=77701,
        name="Brinda",
        original_language="te",
        adult=False,
    )
    db.add(show)
    db.commit()

    r1 = client.post(
        "/api/v1/series/requests",
        json={"title": "Brinda Season 2", "original_language": "te", "season_number": 2, "platform": "SonyLIV"},
    ).json()
    r2 = client.post(
        "/api/v1/series/requests",
        json={"title": "Bad Show", "original_language": "hi", "season_number": 1},
    ).json()

    _login_admin(client, monkeypatch)

    listing = client.get("/api/v1/admin/series/requests?status=pending")
    assert listing.status_code == 200
    body = listing.json()
    assert body["counters"]["pending"] == 2
    assert body["counters"]["ALL"] == 2
    assert len(body["items"]) == 2

    # Transition r1: pending -> approved -> added (with resolved_series_id)
    approved = client.patch(
        f"/api/v1/admin/series/requests/{r1['request_id']}",
        json={"status": "approved"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"

    added = client.patch(
        f"/api/v1/admin/series/requests/{r1['request_id']}",
        json={"status": "added", "resolved_series_id": show.id},
    )
    assert added.status_code == 200
    assert added.json()["status"] == "added"
    assert added.json()["resolved_series_id"] == show.id
    assert added.json()["resolved_series"]["url"] == f"/series/{show.id}"

    # Reject r2 with admin notes
    rejected = client.patch(
        f"/api/v1/admin/series/requests/{r2['request_id']}",
        json={"status": "rejected", "admin_notes": "Duplicate or invalid title"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "rejected"
    assert rejected.json()["admin_notes"] == "Duplicate or invalid title"

    # Delete r2
    deleted = client.delete(f"/api/v1/admin/series/requests/{r2['request_id']}")
    assert deleted.status_code == 200
    assert db.query(SeriesRequest).filter_by(request_id=r2["request_id"]).first() is None
    assert db.query(AdminAuditLog).filter_by(target_type="series_request").count() >= 3


def test_admin_series_request_tmdb_import_links_existing_or_candidates(
    series_req_client, monkeypatch
):
    client, db = series_req_client
    monkeypatch.setattr("app.api.v1.series_public.rate_limit", lambda *_a, **_kw: None)

    show = TVShow(
        tmdb_id=88801,
        name="Farzi",
        original_language="hi",
        adult=False,
    )
    db.add(show)
    db.commit()

    req = client.post(
        "/api/v1/series/requests",
        json={"title": "Farzi Season 2", "original_language": "hi", "season_number": 2},
    ).json()

    _login_admin(client, monkeypatch)
    monkeypatch.setattr(settings, "TMDB_API_KEY", "dummy-key")

    # Multiple TMDB search hits return 409 with candidate list
    monkeypatch.setattr(
        "app.services.tmdb.client.TMDbClient.get",
        lambda _self, endpoint, **_kw: {
            "results": [
                {"id": 88801, "name": "Farzi", "original_language": "hi"},
                {"id": 88802, "name": "Farzi Story", "original_language": "hi"},
            ]
        },
    )
    multi = client.post(f"/api/v1/admin/series/requests/{req['request_id']}/tmdb-import")
    assert multi.status_code == 409
    assert len(multi.json()["candidates"]) == 2

    # Selecting the matching local tmdb_id links & marks added + PUBLIC
    linked = client.post(
        f"/api/v1/admin/series/requests/{req['request_id']}/tmdb-import",
        json={"tmdb_id": 88801},
    )
    assert linked.status_code == 200
    assert linked.json()["status"] == "ADDED"
    assert linked.json()["request"]["resolved_series_id"] == show.id
    policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=show.id).one()
    assert policy.visibility == "PUBLIC"
