import hashlib
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config.settings import settings
from app.database.connection import get_db
from app.main import app
from app.models.pinterest import PinterestOAuthToken
from app.services.pinterest.client import PinterestAPIError
from app.services.pinterest.oauth_state import _reset_oauth_states_for_tests


@pytest.fixture()
def client(database):
    def override_db():
        yield database

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture()
def auth_setup(client, monkeypatch):
    _reset_oauth_states_for_tests()
    salt = b"pinterest-test-salt"
    password = "correct horse battery staple"
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 1_000).hex()
    monkeypatch.setattr(
        settings,
        "ADMIN_PASSWORD_HASH",
        f"pbkdf2_sha256$1000${salt.hex()}${digest}",
    )
    monkeypatch.setattr(settings, "PINTEREST_APP_ID", "test-client")
    monkeypatch.setattr(settings, "PINTEREST_APP_SECRET", "test-secret")
    assert client.post("/api/v1/admin/login", json={"password": password}).status_code == 200

    auth_url = client.get("/api/v1/pinterest/auth/url").json()["url"]
    state = parse_qs(urlparse(auth_url).query)["state"][0]
    return state


def test_successful_exchange(client, auth_setup, database, monkeypatch):
    monkeypatch.setattr(
        "app.services.pinterest.client.PinterestClient.exchange_code",
        lambda _self, _code: {
            "access_token": "valid_access",
            "refresh_token": "valid_refresh",
            "access_token_expiration": 3600,
            "refresh_token_expiration": 86400,
            "scope": "boards:read,pins:read",
        },
    )
    res = client.get(
        "/api/v1/integrations/pinterest/callback",
        params={"code": "valid-code", "state": auth_setup},
        follow_redirects=False,
    )
    assert res.headers["location"] == "/admin/pinterest?oauth=connected"
    
    token = database.query(PinterestOAuthToken).filter_by(is_active=True).first()
    assert token.access_token == "valid_access"
    assert token.refresh_token == "valid_refresh"
    assert token.scope == "boards:read,pins:read"
    assert token.expires_at is not None
    assert token.refresh_token_expires_at is not None


def test_pinterest_400_response(client, auth_setup, monkeypatch):
    def mock_exchange(*args):
        raise PinterestAPIError(400, "Bad Request")

    monkeypatch.setattr("app.services.pinterest.client.PinterestClient.exchange_code", mock_exchange)
    res = client.get(
        "/api/v1/integrations/pinterest/callback",
        params={"code": "bad-code", "state": auth_setup},
        follow_redirects=False,
    )
    assert res.headers["location"] == "/admin/pinterest?oauth=failed&stage=token_exchange"


def test_pinterest_401_response(client, auth_setup, monkeypatch):
    def mock_exchange(*args):
        raise PinterestAPIError(401, "Invalid client authentication")

    monkeypatch.setattr("app.services.pinterest.client.PinterestClient.exchange_code", mock_exchange)
    res = client.get(
        "/api/v1/integrations/pinterest/callback",
        params={"code": "code", "state": auth_setup},
        follow_redirects=False,
    )
    assert res.headers["location"] == "/admin/pinterest?oauth=failed&stage=token_exchange"


def test_redirect_uri_mismatch(client, auth_setup, monkeypatch):
    def mock_exchange(*args):
        raise PinterestAPIError(400, "Redirect URI mismatch")

    monkeypatch.setattr("app.services.pinterest.client.PinterestClient.exchange_code", mock_exchange)
    res = client.get(
        "/api/v1/integrations/pinterest/callback",
        params={"code": "code", "state": auth_setup},
        follow_redirects=False,
    )
    assert res.headers["location"] == "/admin/pinterest?oauth=failed&stage=token_exchange"


def test_malformed_token_response(client, auth_setup, monkeypatch):
    def mock_exchange(*args):
        raise KeyError("access_token")

    monkeypatch.setattr("app.services.pinterest.client.PinterestClient.exchange_code", mock_exchange)
    res = client.get(
        "/api/v1/integrations/pinterest/callback",
        params={"code": "code", "state": auth_setup},
        follow_redirects=False,
    )
    assert res.headers["location"] == "/admin/pinterest?oauth=failed&stage=token_exchange"


def test_db_token_storage_failure(client, auth_setup, monkeypatch):
    monkeypatch.setattr(
        "app.services.pinterest.client.PinterestClient.exchange_code",
        lambda _self, _code: {
            "access_token": "valid_access",
        },
    )
    
    # Mock db.commit to throw an error
    def mock_commit(*args):
        raise Exception("Database disconnected")

    monkeypatch.setattr("sqlalchemy.orm.Session.commit", mock_commit)
    
    res = client.get(
        "/api/v1/integrations/pinterest/callback",
        params={"code": "code", "state": auth_setup},
        follow_redirects=False,
    )
    assert res.headers["location"] == "/admin/pinterest?oauth=failed&stage=db_storage"
