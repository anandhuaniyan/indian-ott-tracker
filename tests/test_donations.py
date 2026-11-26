"""Donation security, exact totals and administration on disposable SQLite."""
from datetime import datetime, timezone

import pytest
from sqlalchemy import text
from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import get_db
from app.core.user_auth import USER_COOKIE, create_user_session
from app.models.community_rating import User
from app.models.support import SupportAuditLog, SupportContribution
from app.config.settings import settings

ADMIN = "/api/v1/admin/support"
ME = "/api/v1/support/donations/me"


@pytest.fixture
def donation_client(database):
    database.execute(text("PRAGMA foreign_keys=ON"))
    for uid, role in [(501, "ADMIN"), (502, "USER"), (503, "USER")]:
        database.add(User(id=uid, email=f"donor{uid}@example.com", display_name=f"Donor {uid}",
            password_hash="not-a-secret", role=role, is_active=True, email_verified_at=datetime.now(timezone.utc)))
    database.commit()
    app.dependency_overrides[get_db] = lambda: database
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def login(client, uid):
    client.cookies.clear()
    client.cookies.set(USER_COOKIE, create_user_session(uid))


def add(client, amount="12.34", uid=502, **extra):
    return client.post(f"{ADMIN}/users/{uid}/contributions", json={"amount": amount,
        "status": "CONFIRMED", "admin_note": "private-note", "reference": "private-payment", **extra})


def test_admin_crud_and_private_audits(donation_client, database):
    client = donation_client
    login(client, 501)
    created = add(client)
    assert created.status_code == 200
    ref = created.json()["reference"]
    listing = client.get(f"{ADMIN}/contributions").json()
    assert listing["transactions"] == listing["donors"] == 1
    assert listing["totals"] == [{"currency": "SGD", "amount": "12.34"}]
    assert client.get(f"{ADMIN}/contributions?search=donor502").json()["total"] == 1
    assert client.get(f"{ADMIN}/contributions?search=missing").json()["total"] == 0
    updated = client.patch(f"{ADMIN}/contributions/{ref}", json={"amount": "50.01", "payment_date": "2026-10-01T00:00:00+08:00", "admin_note": "corrected", "user_id": 503})
    assert updated.status_code == 200 and updated.json()["amount"] == "50.01"
    login(client, 502)
    assert client.get(ME).json()["total"] == 0
    login(client, 503)
    result = client.get(ME)
    assert result.json()["total"] == 1
    assert result.headers["cache-control"] == "no-store, private"
    for secret in ["corrected", "private-payment", "user_id", "created_at", "reference", "donor502", "admin_note"]:
        assert secret not in result.text
    login(client, 501)
    assert client.delete(f"{ADMIN}/contributions/{ref}").status_code == 200
    assert database.query(SupportContribution).count() == 0
    audits = database.query(SupportAuditLog).all()
    assert len(audits) == 3
    assert all(row.contribution_id is None for row in audits)
    assert audits[-1].before_value["amount"] == "50.01"
    assert client.delete(f"{ADMIN}/contributions/{ref}").status_code == 404


@pytest.mark.parametrize("uid,code", [(None, 401), (502, 403)])
def test_admin_permissions_for_every_method(donation_client, uid, code):
    client = donation_client
    login(client, 501)
    ref = add(client).json()["reference"]
    client.cookies.clear()
    if uid:
        login(client, uid)
    assert add(client).status_code == code
    assert client.get(f"{ADMIN}/contributions").status_code == code
    assert client.get(f"{ADMIN}/overview").status_code == code
    assert client.patch(f"{ADMIN}/contributions/{ref}", json={"amount": "20.00"}).status_code == code
    assert client.delete(f"{ADMIN}/contributions/{ref}").status_code == code


def test_exact_totals_isolation_currency_and_pagination(donation_client):
    client = donation_client
    assert client.get(ME).status_code == 401
    login(client, 501)
    for amount in ["0.10", "0.20", "20.00", "30.00", "50.00"]:
        assert add(client, amount).status_code == 200
    add(client, "7.25", currency="USD")
    add(client, "99.00", status="REFUNDED")
    add(client, "500.00", uid=503)
    login(client, 502)
    data = client.get(ME + "?user_id=503&page_size=2").json()
    assert data["totals"] == [{"currency": "SGD", "amount": "100.30"}, {"currency": "USD", "amount": "7.25"}]
    assert data["donation_count"] == 6 and data["total"] == 7 and len(data["items"]) == 2
    assert all(item["amount"] != "500.00" for item in data["items"])
    assert len(client.get(ME + "?page=4&page_size=2").json()["items"]) == 1
    assert client.get("/api/v1/support/donations/503").status_code == 404


@pytest.mark.parametrize("changes", [{"amount": "0"}, {"amount": "-1"}, {"amount": "NaN"}, {"amount": "1.001"}, {"currency": "ZZZ"}, {"currency": "123"}, {"payment_date": "invalid"}, {"status": "BOGUS"}, {"payment_method": "   "}])
def test_invalid_create_and_edit(donation_client, changes):
    client = donation_client
    login(client, 501)
    ref = add(client).json()["reference"]
    assert add(client, **changes).status_code == 422
    assert client.patch(f"{ADMIN}/contributions/{ref}", json=changes).status_code == 422


def test_user_validation_and_cross_origin_mutations(donation_client):
    client = donation_client
    login(client, 501)
    assert add(client, uid=99999).status_code == 404
    ref = add(client).json()["reference"]
    assert client.patch(f"{ADMIN}/contributions/{ref}", json={"user_id": 99999}).status_code == 404
    assert client.delete(f"{ADMIN}/contributions/{ref}", headers={"Origin": "https://attacker.invalid"}).status_code == 403
    assert client.patch(f"{ADMIN}/contributions/{ref}", json={"amount": "20"}, headers={"Origin": "https://attacker.invalid"}).status_code == 403


def test_public_paynow_config_is_safe(donation_client, monkeypatch):
    monkeypatch.setattr(settings, "PAYNOW_QR_URL", "/media/paynow.png")
    monkeypatch.setattr(settings, "PAYNOW_RECIPIENT_LABEL", "Operator")
    result = donation_client.get("/api/v1/support/config")
    assert result.status_code == 200
    assert set(result.json()) == {"configured", "qr_url", "recipient_label", "instructions"}
    assert result.json()["configured"] is True
    for bad in ["", "javascript:alert(1)", "//attacker.invalid/image", "https://remote.invalid/qr.png", "/\\attacker.invalid"]:
        monkeypatch.setattr(settings, "PAYNOW_QR_URL", bad)
        assert donation_client.get("/api/v1/support/config").json()["configured"] is False


def test_bundled_paynow_qr_needs_no_recipient_name(donation_client, monkeypatch):
    from app.config.settings import Settings
    monkeypatch.setattr(settings, "PAYNOW_QR_URL", Settings.model_fields["PAYNOW_QR_URL"].default)
    monkeypatch.setattr(settings, "PAYNOW_RECIPIENT_LABEL", "")
    result = donation_client.get("/api/v1/support/config").json()
    assert result["qr_url"] == "/donations/paynow-qr.png"
    assert result["configured"] is True and result["recipient_label"] is None


def test_existing_support_migration_roundtrip():
    """Exercise the reused migration on a throwaway pre-Support schema only."""
    import importlib.util
    from pathlib import Path
    import sqlalchemy as sa
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    path = Path(__file__).parents[1] / "alembic/versions/c2d3e4f5a6b7_add_auth_tokens_and_support.py"
    spec = importlib.util.spec_from_file_location("existing_support_migration", path)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    engine = sa.create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(sa.text("CREATE TABLE users (id INTEGER PRIMARY KEY)"))
        with Operations.context(MigrationContext.configure(connection)):
            migration.upgrade()
            inspector = sa.inspect(connection)
            columns = {column["name"]: column for column in inspector.get_columns("support_contributions")}
            assert columns["amount"]["type"].precision == 12 and columns["amount"]["type"].scale == 2
            assert columns["user_id"]["nullable"] is False
            assert len(inspector.get_indexes("support_contributions")) == 4
            assert inspector.get_foreign_keys("support_contributions")[0]["referred_table"] == "users"
            migration.downgrade()
            assert sa.inspect(connection).get_table_names() == ["users"]
    engine.dispose()
