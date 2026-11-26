"""Local SQLite/temporary storage only; every transport is mocked."""
from datetime import datetime, timezone
from io import BytesIO
from uuid import uuid4

from PIL import Image
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import get_db
from app.core.user_auth import USER_COOKIE, create_user_session
from app.config.settings import settings
from app.models.community_rating import User
from app.models.operations import ContactRequest, RequestNotificationDelivery
from app.models.support import SupportContribution, SupportAuditLog
from app.services.contact_requests import ContactRequestNotificationService
from app.services.request_discord import RequestDiscordService
from app.services.notification_service import NotificationService

REPORT = "/api/v1/support/donations/reports"
ADMIN = "/api/v1/admin/support"

@pytest.fixture
def client(database, monkeypatch, tmp_path):
    for uid, role in [(701, "ADMIN"), (702, "USER"), (703, "USER")]:
        database.add(User(id=uid, email=f"account{uid}@example.invalid", display_name=f"Account {uid}", password_hash="fixture", role=role, is_active=True, email_verified_at=datetime.now(timezone.utc)))
    database.commit()
    monkeypatch.setattr(settings, "REPORT_ISSUE_UPLOAD_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.invalid")
    monkeypatch.setattr(settings, "SMTP_FROM", "tracker@example.invalid")
    monkeypatch.setattr(settings, "ADMIN_NOTIFICATION_EMAIL", "operator@example.invalid")
    monkeypatch.setattr(settings, "DISCORD_WEBHOOK_URL", "https://discord.invalid/webhook")
    monkeypatch.setattr("app.workers.celery_app.celery_app.send_task", lambda *a, **k: None)
    app.dependency_overrides[get_db] = lambda: database
    with TestClient(app) as result:
        yield result
    app.dependency_overrides.clear()

def login(client, uid):
    client.cookies.clear()
    client.cookies.set(USER_COOKIE, create_user_session(uid))

def report(client, **kwargs):
    return client.post(REPORT, data={"submission_id": str(uuid4()), **kwargs})

def test_login_roles_and_origin(client):
    assert report(client).status_code == 401
    login(client, 702)
    assert client.get(f"{ADMIN}/donation-reports").status_code == 403
    assert client.post(f"{ADMIN}/users/703/donation-reminder").status_code == 403
    assert client.post(REPORT, data={"submission_id": str(uuid4())}, headers={"Origin": "https://evil.invalid"}).status_code == 403
    login(client, 701)
    assert client.post(f"{ADMIN}/users/702/donation-reminder", headers={"Origin": "https://evil.invalid"}).status_code == 403

def test_report_is_authenticated_not_a_contribution_and_idempotent(client, database):
    login(client, 702)
    token = str(uuid4())
    response = client.post(REPORT, data={"submission_id": token, "note": "Paid S$5", "user_id": "703", "email": "spoof@example.invalid"})
    assert response.status_code == 201
    assert response.json()["notifications"] == {"discord": "PENDING", "email": "PENDING"}
    row = database.query(ContactRequest).one()
    assert row.email == "account702@example.invalid" and row.issue_type == "ACCOUNT:702"
    assert row.comment == "Paid S$5"
    assert database.query(SupportContribution).count() == 0
    assert client.post(REPORT, data={"submission_id": token}).json()["deduplicated"]
    assert database.query(ContactRequest).count() == 1
    assert database.query(RequestNotificationDelivery).count() == 2
    login(client, 703)
    assert client.post(REPORT, data={"submission_id": token}).status_code == 409
    login(client, 701)
    listing = client.get(f"{ADMIN}/donation-reports").json()
    assert listing["items"][0]["user"]["user_id"] == 702

def test_screenshot_privacy_and_admin_email_attachment(client, database, monkeypatch):
    login(client, 702)
    image = BytesIO(); Image.new("RGB", (20, 20)).save(image, format="PNG")
    response = client.post(REPORT, data={"submission_id": str(uuid4())}, files={"screenshot": ("payment.png", image.getvalue(), "image/png")})
    assert response.status_code == 201
    rid = response.json()["request_id"]
    assert client.get(f"/api/v1/admin/contact-requests/{rid}/screenshot").status_code == 403
    login(client, 701)
    screenshot = client.get(f"/api/v1/admin/contact-requests/{rid}/screenshot")
    assert screenshot.status_code == 200
    assert {value.strip() for value in screenshot.headers["cache-control"].split(",")} == {"private", "no-store"}
    messages = []
    monkeypatch.setattr(ContactRequestNotificationService, "_deliver_message", staticmethod(messages.append))
    delivery = database.query(RequestNotificationDelivery).filter_by(provider="EMAIL").one()
    assert ContactRequestNotificationService(database).deliver(delivery.id)["status"] == "SENT"
    assert messages[0]["To"] == "operator@example.invalid"
    assert len(list(messages[0].iter_attachments())) == 1
    row = database.query(ContactRequest).one()
    discord = RequestDiscordService(database).contact_message(row)
    assert "MANUAL VERIFICATION" in discord and "/admin/contact-requests/" in discord
    assert row.screenshot_path not in discord
    sent_discord = []
    monkeypatch.setattr(NotificationService, "_discord", lambda self, message: sent_discord.append(message))
    discord_delivery = database.query(RequestNotificationDelivery).filter_by(provider="DISCORD").one()
    assert RequestDiscordService(database).deliver(discord_delivery.id)["status"] == "SENT"
    assert RequestDiscordService(database).deliver(discord_delivery.id)["deduplicated"]
    assert len(sent_discord) == 1
    assert ContactRequestNotificationService(database).deliver(delivery.id)["deduplicated"]
    assert len(messages) == 1

@pytest.mark.parametrize("mime,content,status", [("text/html", b"<script>x</script>", 415), ("image/png", b"invalid", 422), ("image/png", b"", 422), ("image/png", b"x" * (5*1024*1024+1), 413)], ids=["mime", "corrupt", "empty", "oversize"])
def test_invalid_uploads(client, database, mime, content, status):
    login(client, 702)
    assert client.post(REPORT, data={"submission_id": str(uuid4())}, files={"screenshot": ("file", content, mime)}).status_code == status
    assert database.query(ContactRequest).count() == 0

def test_reminder_is_targeted_queued_audited_and_limited(client, database, monkeypatch):
    login(client, 701)
    result = client.post(f"{ADMIN}/users/702/donation-reminder")
    assert result.status_code == 200 and result.json()["delivery_status"] == "PENDING"
    delivery = database.query(RequestNotificationDelivery).one()
    messages = []
    monkeypatch.setattr(ContactRequestNotificationService, "_deliver_message", staticmethod(messages.append))
    assert ContactRequestNotificationService(database).deliver(delivery.id)["status"] == "SENT"
    assert messages[0]["To"] == "account702@example.invalid"
    assert "no obligation" in messages[0].get_content() and "/donate" in messages[0].get_content()
    assert "already donated" in messages[0].get_content()
    from app.core.rate_limit import _reset_local_fallback_for_tests
    _reset_local_fallback_for_tests()
    cooldown = client.post(f"{ADMIN}/users/702/donation-reminder")
    assert cooldown.status_code == 429
    assert "already requested" in cooldown.json()["detail"] and "SGT" in cooldown.json()["detail"]
    assert database.query(SupportAuditLog).one().target_user_id == 702
    assert database.query(SupportContribution).count() == 0

def test_reminder_requires_configured_email_and_verified_account(client, database, monkeypatch):
    login(client, 701)
    monkeypatch.setattr(settings, "SMTP_HOST", "")
    assert client.post(f"{ADMIN}/users/702/donation-reminder").status_code == 503
    monkeypatch.setattr(settings, "SMTP_HOST", "smtp.invalid")
    database.get(User, 702).email_verified_at = None; database.commit()
    assert client.post(f"{ADMIN}/users/702/donation-reminder").status_code == 409
    assert client.post(f"{ADMIN}/users/99999/donation-reminder").status_code == 404
    database.get(User, 703).is_active = False; database.commit()
    assert client.post(f"{ADMIN}/users/703/donation-reminder").status_code == 404
    assert database.query(RequestNotificationDelivery).count() == 0

def test_report_rate_limit_and_absent_transports_remain_visible(client, database, monkeypatch):
    monkeypatch.setattr(settings, "DISCORD_BOT_ENDPOINT", "")
    monkeypatch.setattr(settings, "DISCORD_WEBHOOK_URL", "")
    monkeypatch.setattr(settings, "SMTP_HOST", "")
    login(client, 702)
    for _ in range(3):
        result = report(client)
        assert result.status_code == 201
        assert result.json()["notifications"] == {"discord": "NOT_CONFIGURED", "email": "NOT_CONFIGURED"}
    assert report(client).status_code == 429


def test_reminder_worker_recognizes_event_and_transport_failure(client, database, monkeypatch):
    from app.workers import tasks
    from app.services.contact_requests import ContactEmailDeliveryError
    login(client, 701)
    assert client.post(f"{ADMIN}/users/702/donation-reminder").status_code == 200
    delivery = database.query(RequestNotificationDelivery).one()
    assert delivery.notification_type == "CONTACT_EMAIL_DONATION_REMINDER"
    monkeypatch.setattr(tasks, "_run", lambda callback: callback(database))
    def fail(message):
        raise RuntimeError("Mock SMTP unavailable")
    monkeypatch.setattr(ContactRequestNotificationService, "_deliver_message", staticmethod(fail))
    with pytest.raises(ContactEmailDeliveryError):
        tasks.contact_request_email.run(delivery.id)
    assert delivery.status == "FAILED"
    messages = []
    monkeypatch.setattr(ContactRequestNotificationService, "_deliver_message", staticmethod(messages.append))
    assert tasks.contact_request_email.run(delivery.id)["status"] == "SENT"
    assert messages[0]["To"] == "account702@example.invalid"
    assert "no obligation" in messages[0].get_content()


def test_reminder_admin_rate_limit_creates_no_event(client, database, monkeypatch):
    from fastapi import HTTPException
    def reject(*args, **kwargs):
        raise HTTPException(429, "Rate limit reached. Try again later.")
    monkeypatch.setattr("app.api.v1.donation_reports.limit", reject)
    login(client, 701)
    assert client.post(f"{ADMIN}/users/702/donation-reminder").status_code == 429
    assert database.query(ContactRequest).count() == 0
    assert database.query(RequestNotificationDelivery).count() == 0
