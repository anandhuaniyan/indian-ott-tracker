"""Unit and regression tests for TV Series Admin management endpoints."""

from datetime import date, datetime, timezone
import hashlib

from fastapi.testclient import TestClient

from app.config.settings import settings
from app.database.connection import get_db
from app.main import app
from app.models.ott_platform import OttPlatform
from app.models.series import SeriesContentPolicy, SeriesOffer, SeriesSubject
from app.models.tv_show import TVShow


def _admin_client(database, monkeypatch):
    def override_db():
        yield database

    salt = b"0123456789abcdef"
    password = "admin test password"
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 1000).hex()
    monkeypatch.setattr(
        settings, "ADMIN_PASSWORD_HASH", f"pbkdf2_sha256$1000${salt.hex()}${digest}"
    )
    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)
    resp = client.post("/api/v1/admin/login", json={"password": password})
    assert resp.status_code == 200
    return client


def test_admin_series_unauthenticated_guard(database):
    def override_db():
        yield database

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)

    # All admin series endpoints reject unauthenticated calls
    assert client.get("/api/v1/admin/series").status_code == 401
    assert client.patch("/api/v1/admin/series/1/visibility", json={"visibility": "PUBLIC"}).status_code == 401
    assert client.post("/api/v1/admin/series/sync", json={"kind": "availability"}).status_code == 401
    assert client.get("/api/v1/admin/series/social-preview").status_code == 401


def test_admin_series_list_summary_and_filtering(database, monkeypatch):
    client = _admin_client(database, monkeypatch)

    # Seed platform
    plat = OttPlatform(id=1, name="Netflix", slug="netflix", is_active=True)
    database.add(plat)

    # Seed TV shows
    show1 = TVShow(
        id=1,
        tmdb_id=1001,
        name="Kerala Crime Files",
        original_name="Kerala Crime Files",
        original_language="ml",
        first_air_date=date(2023, 6, 23),
        number_of_seasons=1,
        number_of_episodes=6,
        popularity=85.0,
        adult=False,
        poster_path="/kcf.jpg",
    )
    show2 = TVShow(
        id=2,
        tmdb_id=1002,
        name="Secret Invasion",
        original_name="Secret Invasion",
        original_language="en",
        first_air_date=date(2023, 6, 21),
        number_of_seasons=1,
        number_of_episodes=6,
        popularity=60.0,
        adult=False,
        poster_path="/si.jpg",
    )
    database.add_all([show1, show2])
    database.flush()

    # Policy for show1 (PUBLIC) and show2 (HIDDEN)
    database.add(SeriesContentPolicy(tv_show_id=show1.id, visibility="PUBLIC"))
    database.add(SeriesContentPolicy(tv_show_id=show2.id, visibility="HIDDEN"))

    # Subject & Offer for show1
    subj = SeriesSubject(id=1, tv_show_id=show1.id)
    database.add(subj)
    database.flush()

    now = datetime.now(timezone.utc)
    database.add(
        SeriesOffer(
            id=1,
            subject_id=subj.id,
            provider_id=plat.id,
            country="IN",
            state="PRESENT",
            offer_type="SUBSCRIPTION",
            first_observed_at=now,
            last_observed_at=now,
            checked_at=now,
            decision_id=1,
        )
    )
    database.commit()

    # 1. Fetch all series
    resp = client.get("/api/v1/admin/series")
    assert resp.status_code == 200
    data = resp.json()
    assert data["summary"]["total_series"] == 2
    assert data["summary"]["public_count"] == 1
    assert data["summary"]["hidden_count"] == 1
    assert data["summary"]["active_ott_count"] == 1
    assert len(data["items"]) == 2

    # Verify fields of item
    kcf = next(s for s in data["items"] if s["id"] == 1)
    assert kcf["name"] == "Kerala Crime Files"
    assert kcf["original_language"] == "ml"
    assert kcf["visibility"] == "PUBLIC"
    assert kcf["ott_offer_count"] == 1

    # 2. Filter by search
    resp_search = client.get("/api/v1/admin/series?search=Invasion")
    assert resp_search.status_code == 200
    items_search = resp_search.json()["items"]
    assert len(items_search) == 1
    assert items_search[0]["name"] == "Secret Invasion"

    # 3. Filter by language
    resp_lang = client.get("/api/v1/admin/series?language=ml")
    assert resp_lang.status_code == 200
    assert len(resp_lang.json()["items"]) == 1
    assert resp_lang.json()["items"][0]["original_language"] == "ml"

    # 4. Filter by visibility
    resp_vis = client.get("/api/v1/admin/series?visibility=HIDDEN")
    assert resp_vis.status_code == 200
    assert len(resp_vis.json()["items"]) == 1
    assert resp_vis.json()["items"][0]["id"] == 2


def test_admin_series_visibility_toggle(database, monkeypatch):
    client = _admin_client(database, monkeypatch)

    show = TVShow(
        id=10,
        tmdb_id=2010,
        name="Test Series",
        original_language="hi",
        popularity=50.0,
    )
    database.add(show)
    database.commit()

    # Initially no policy -> update to HIDDEN
    resp = client.patch("/api/v1/admin/series/10/visibility", json={"visibility": "HIDDEN"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "SUCCESS"
    assert resp.json()["visibility"] == "HIDDEN"

    # Verify policy in DB
    policy = database.query(SeriesContentPolicy).filter_by(tv_show_id=10).first()
    assert policy is not None
    assert policy.visibility == "HIDDEN"

    # Toggle to PUBLIC
    resp2 = client.patch("/api/v1/admin/series/10/visibility", json={"visibility": "PUBLIC"})
    assert resp2.status_code == 200
    assert resp2.json()["visibility"] == "PUBLIC"
    database.refresh(policy)
    assert policy.visibility == "PUBLIC"

    # 404 for non-existent show
    resp_404 = client.patch("/api/v1/admin/series/9999/visibility", json={"visibility": "PUBLIC"})
    assert resp_404.status_code == 404


def test_admin_series_sync_trigger(database, monkeypatch):
    client = _admin_client(database, monkeypatch)

    # Trigger availability sync
    resp = client.post("/api/v1/admin/series/sync", json={"kind": "availability"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["kind"] == "availability"
    assert data["queue"] == "series_ingestion"
    assert "status" in data


def test_admin_series_social_preview(database, monkeypatch):
    client = _admin_client(database, monkeypatch)

    resp = client.get("/api/v1/admin/series/social-preview?platform=all&limit=3")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "SUCCESS"
    assert "platforms" in data
