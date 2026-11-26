"""Disposable donation QA. Never included in the production app entrypoint.

Run in a fresh container with no production volumes or environment variables.
Uses in-memory SQLite, fake accounts and local-only Redis URL.
PAYNOW_QA_REAL_ASSET=1 uses the bundled real QR for display-only checks; never pay during QA.
"""
import os
os.environ.update(DATABASE_URL="sqlite://", REDIS_URL="redis://127.0.0.1:1/0",
    ENVIRONMENT="test", SECRET_KEY="donations-local-preview-only",
    ADMIN_SESSION_SECRET="donations-local-preview-only", ADMIN_PASSWORD_HASH="",
    FRONTEND_ORIGINS="http://127.0.0.1:5198", SITE_URL="http://127.0.0.1:5198",
    MEDIA_ROOT="/tmp/donations-preview-media", PRIVATE_UPLOAD_ROOT="/tmp/donations-preview-private",
    PAYNOW_QR_URL="/api/v1/preview-donations/image", PAYNOW_RECIPIENT_LABEL="QA ONLY — NOT A PAYMENT QR",
    PAYNOW_INSTRUCTIONS="Test display only. No payment can be made with this image.")
if os.environ.get("PAYNOW_QA_REAL_ASSET") == "1":
    os.environ.update(PAYNOW_QR_URL="/donations/paynow-qr.png", PAYNOW_RECIPIENT_LABEL="",
        PAYNOW_INSTRUCTIONS="Open your banking app, scan the QR and enter the amount you would like to donate.")

from fastapi import Response
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database.base import Base
from app.database.connection import get_db
from app.models.community_rating import User
from app.services.support import SupportService
from app.core.user_auth import hash_password
from datetime import datetime, timezone

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(engine)
LocalSession = sessionmaker(bind=engine)
with LocalSession() as db:
    for uid, email, role in [(1, "donor@local.invalid", "USER"), (2, "admin@local.invalid", "ADMIN"), (3, "another-donor-with-a-very-long-email-address-for-responsive-testing@local.invalid", "USER")]:
        db.add(User(id=uid, email=email, display_name="Local " + role, password_hash=hash_password("LocalTest123!"),
            role=role, is_active=True, email_verified_at=datetime.now(timezone.utc)))
    db.commit()
    for amount in ["20.00", "30.00", "50.00"]:
        SupportService(db).add_contribution(db.get(User, 1), amount=amount, contribution_status="CONFIRMED", actor="user:2", source="WEB_ADMIN", reference="long-reference-" * 10, admin_note="QA private note")
    SupportService(db).add_contribution(db.get(User, 3), amount="0.30", contribution_status="CONFIRMED", actor="user:2", source="WEB_ADMIN", reference="long-reference-" * 10)

def local_db():
    with LocalSession() as db:
        yield db

app.dependency_overrides[get_db] = local_db

@app.get("/api/v1/preview-donations/image")
def image():
    return Response('<svg xmlns="http://www.w3.org/2000/svg" width="280" height="280"><rect width="280" height="280" fill="white"/><text x="140" y="130" text-anchor="middle" fill="black">LOCAL QA IMAGE</text><text x="140" y="155" text-anchor="middle" fill="black">NOT A PAYMENT QR</text></svg>', media_type="image/svg+xml")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8028)
