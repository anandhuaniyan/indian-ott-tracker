"""Series-only qualification. External recovery acceptance is never inferred."""

import importlib.util
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from test_series_phase2 import series_db, seeded, client, authenticate
from app.api.v1.series_account import router
from app.config.settings import settings
from app.database.connection import get_db


def test_watchlist_and_watched_unwatched_cycle(client, seeded):
    authenticate(client, seeded["user"])
    path = f'/api/v1/me/series/{seeded["show"].id}/watchlist'
    progress = f'/api/v1/me/series/episodes/{seeded["episode"].id}/progress'
    assert (
        client.put(
            path, json={"watchlist_status": "WATCHING", "revision": 0}
        ).status_code
        == 200
    )
    watched = client.put(progress, json={"watched": True, "revision": 0})
    assert watched.status_code == 200 and watched.json()["completed_at"]
    undone = client.put(
        progress, json={"watched": False, "revision": watched.json()["revision"]}
    )
    assert undone.status_code == 200 and undone.json()["watched"] is False
    assert undone.json()["completed_at"] is None
    authenticate(client, seeded["second"])
    assert client.get("/api/v1/me/series/watchlist").json()["items"] == []
    assert (
        client.delete(path + "?revision=1").status_code == 200
    )  # idempotent own-scope no-op
    authenticate(client, seeded["user"])
    assert len(client.get("/api/v1/me/series/watchlist").json()["items"]) == 1
    assert client.delete(path + "?revision=1").status_code == 200
    # Removing watchlist membership never erases episode state.
    state = client.get(f'/api/v1/me/series/{seeded["show"].id}/progress')
    assert state.status_code == 200 and state.json()["items"][0]["watched"] is False


def test_real_recovery_unavailable_denies_without_boundary_mock(seeded, monkeypatch):
    """Actual admission sees a missing authority, not an overridden allowed()."""
    from app.api.v1.auth import router as auth_router

    monkeypatch.delenv("AUTH_RECOVERY_URL", raising=False)
    monkeypatch.setattr(settings, "SERIES_ENABLED", True)
    monkeypatch.setattr(settings, "SERIES_ACCOUNT_ENABLED", True)
    app = FastAPI()
    app.include_router(auth_router)
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: seeded["db"]
    with TestClient(app) as c:
        response = c.post(
            "/api/v1/auth/login",
            json={
                "email": "series@example.invalid",
                "password": "synthetic-only-password",
            },
        )
        assert response.status_code == 503
        assert "quarantine" in response.json()["detail"].lower()
        assert not response.cookies
        assert c.get("/api/v1/me/series/watchlist").status_code == 401
        assert (
            c.put(
                f'/api/v1/me/series/episodes/{seeded["episode"].id}/progress',
                json={"watched": True, "revision": 0},
            ).status_code
            == 401
        )


def test_lineage_planner_never_treats_old_parent_as_tv_only():
    spec = importlib.util.spec_from_file_location(
        "tv_lineage_planner",
        Path("ops/tv-series-phase7-20261024/migration_preflight.py"),
    )
    planner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(planner)
    assert planner.plan()["status"] == "BLOCKED"
    held = planner.plan("c13a2026dream")
    assert held["status"] == "BLOCKED"
    assert held["held_or_unrelated_prerequisites"] == ["c14a2026auth", "c15a2026auth"]
    assert planner.plan("not-a-real-revision")["status"] == "BLOCKED"
    current = planner.plan("c15a2026auth")
    assert current["status"] == "PASS" and current["pending"] == ["s01a2026series"]
    assert current["production_release_gate"].startswith("BLOCKED")
