"""Authenticated donation reports and individually addressed voluntary reminders.

Reports use the existing private contact inbox/upload/outbox; they never create
contributions. ACCOUNT:<id> is server-owned identity metadata, not user input.
"""
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.rate_limit import limit
from app.core.session_auth import require_admin_session, require_same_origin
from app.core.user_auth import require_user, require_user_same_origin
from app.database.connection import get_db
from app.models.community_rating import User
from app.models.operations import ContactRequest
from app.models.support import SupportAuditLog
from app.services.contact_requests import ContactRequestNotificationService
from app.services.request_discord import RequestDiscordService
from app.services.report_issue_uploads import (
    ScreenshotUploadError, delete_screenshot, store_screenshot, validate_screenshot,
)

router = APIRouter()
admin_router = APIRouter()


def notify_report(db, item):
    discord = RequestDiscordService(db).schedule_submission(item)
    email = ContactRequestNotificationService(db).schedule_admin_email(item)
    return {"discord": discord.status, "email": email.status if email else "NOT_CONFIGURED"}


@router.post("/donations/reports", status_code=201, dependencies=[Depends(require_user_same_origin)])
async def report_donation(
    request: Request,
    submission_id: UUID = Form(...),
    note: str = Form(default="", max_length=1000),
    screenshot: UploadFile | None = File(default=None),
    user: User = Depends(require_user), db: Session = Depends(get_db),
):
    request_id = f"DON-{submission_id.hex[:28]}"
    identity = f"ACCOUNT:{user.id}"
    existing = db.query(ContactRequest).filter_by(request_id=request_id).first()
    if existing:
        if existing.request_type != "DONATION_REPORT" or existing.issue_type != identity:
            raise HTTPException(409, "Please start a new donation report.")
        return {"request_id": request_id, "notifications": notify_report(db, existing), "deduplicated": True}
    limit(request, "donation-report", 3, 3600, identity=user.id)
    item = ContactRequest(request_id=request_id, request_type="DONATION_REPORT",
                          name=user.display_name, email=user.email, issue_type=identity,
                          comment=note.strip() or "User reports making a donation. Awaiting manual verification.",
                          receipt_email_status="NOT_REQUESTED")
    filename = None
    if screenshot:
        try:
            validated = await validate_screenshot(screenshot)
            filename, size = store_screenshot(validated)
            item.screenshot_path = filename
            item.screenshot_mime_type = validated.mime_type
            item.screenshot_size = size
        except ScreenshotUploadError as exc:
            raise HTTPException(exc.status_code, str(exc)) from exc
        except OSError as exc:
            raise HTTPException(503, "Screenshot storage is temporarily unavailable.") from exc
        finally:
            await screenshot.close()
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        delete_screenshot(filename)
        existing = db.query(ContactRequest).filter_by(request_id=request_id, issue_type=identity, request_type="DONATION_REPORT").first()
        if not existing:
            raise HTTPException(409, "Please start a new donation report.") from None
        item = existing
    except Exception:
        db.rollback()
        delete_screenshot(filename)
        raise
    return {"request_id": request_id, "notifications": notify_report(db, item)}


@admin_router.get("/donation-reports")
def donation_reports(
    page: int = Query(default=1, ge=1),
    db: Session = Depends(get_db), _: str = Depends(require_admin_session),
):
    query = db.query(ContactRequest).filter_by(request_type="DONATION_REPORT")
    rows = query.order_by(ContactRequest.created_at.desc(), ContactRequest.id.desc()).offset((page - 1) * 25).limit(25).all()
    items = []
    for row in rows:
        account = db.get(User, int(row.issue_type.split(":", 1)[1])) if row.issue_type and row.issue_type.startswith("ACCOUNT:") and row.issue_type[8:].isdigit() else None
        items.append({"request_id": row.request_id, "status": row.status, "note": row.comment,
                      "created_at": row.created_at, "has_screenshot": bool(row.screenshot_path),
                      "user": {"user_id": account.id, "display_name": account.display_name, "email": account.email} if account else None})
    return {"items": items, "total": query.count(), "page_size": 25, "page": page}


@admin_router.post("/users/{user_id}/donation-reminder", dependencies=[Depends(require_same_origin)])
def remind_donation(
    user_id: int, request: Request, db: Session = Depends(get_db),
    actor: str = Depends(require_admin_session),
):
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(404, "Active registered user not found")
    if not user.email_verified_at:
        raise HTTPException(409, "The user's email must be verified before sending a reminder.")
    service = ContactRequestNotificationService(db)
    if not service.configured():
        raise HTTPException(503, "Email delivery is not configured.")
    identity = f"ACCOUNT:{user.id}"
    cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    previous = db.query(ContactRequest).filter_by(request_type="DONATION_REMINDER", issue_type=identity).filter(ContactRequest.created_at > cutoff).order_by(ContactRequest.created_at.desc()).first()
    if previous:
        requested_at = previous.created_at
        if requested_at.tzinfo is None:
            requested_at = requested_at.replace(tzinfo=timezone.utc)
        date = requested_at.astimezone(ZoneInfo("Asia/Singapore")).strftime("%d %b %Y, %H:%M SGT")
        raise HTTPException(429, f"A donation reminder was already requested for this user on {date}. Delivery may still need attention; check the private inbox. Another reminder is available after 7 days.")
    limit(request, "donation-reminder-admin", 10, 3600, identity=actor)
    limit(request, "donation-reminder-user", 1, 604800, identity=user.id)
    item = ContactRequest(request_id=f"REM-{uuid4().hex[:28]}", request_type="DONATION_REMINDER",
                          status="RESOLVED", name=user.display_name, email=user.email, issue_type=identity,
                          comment="Administrator requested a voluntary donation reminder.",
                          discord_status="NOT_REQUESTED", receipt_email_status="NOT_REQUESTED")
    db.add(item)
    db.add(SupportAuditLog(action="DONATION_REMINDER_REQUESTED", actor=actor if actor.startswith("user:") else "legacy-admin",
                           source="WEB_ADMIN", target_user_id=user.id, after_value={"request_id": item.request_id}))
    db.commit()
    delivery = service.schedule_email(item, "DONATION_REMINDER")
    return {"request_id": item.request_id, "delivery_status": delivery.status}
