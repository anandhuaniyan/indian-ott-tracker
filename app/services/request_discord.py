"""Durable, idempotent Discord delivery for private user submissions."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.secrets import sanitize_error
from app.models.operations import (
    ContactRequest,
    MovieRequest,
    NotificationLog,
    RequestNotificationDelivery,
    SeriesRequest,
)
from app.services.contact_requests import TYPE_LABELS
from app.services.email_layout import canonical_poster_url
from app.services.notification_service import NotificationService
from app.services.request_notification_data import request_notification_data


FINAL_STATUSES = {"SENT", "FAILED", "NOT_CONFIGURED"}


class DiscordDeliveryError(RuntimeError):
    """A sanitized retryable Discord delivery failure."""


def _value(value: object | None, fallback: str = "Not supplied", limit: int = 500) -> str:
    if value in (None, ""):
        return fallback
    text = str(value).strip()
    return text if len(text) <= limit else f"{text[: limit - 1]}…"


class RequestDiscordService:
    """Create, enqueue, deliver, and inspect Discord request notifications."""

    def __init__(self, db: Session):
        self.db = db

    def movie_message(
        self, item: MovieRequest, *, update: bool = False, completion: bool = False
    ) -> str:
        data = request_notification_data(self.db, item)
        title = data.title
        lines = [
            "🎬 MOVIE REQUEST COMPLETED" if completion else "🎬 MOVIE REQUEST OTT UPDATE" if update else "🎬 NEW MOVIE REQUEST",
            f"Request ID: {data.request_id}",
            f"Movie Name: {_value(title, 'Unknown')}",
        ]
        if data.original_title:
            lines.append(f"Original Movie Name: {_value(data.original_title)}")
        lines.extend(
            [
                f"Year: {_value(data.year, 'Unknown')}",
                f"Language: {_value(data.language, 'Unknown')}",
                f"TMDB ID: {_value(data.tmdb_id, 'Unknown')}",
                f"IMDb ID: {_value(data.imdb_id, 'Pending')}",
                f"Theatrical Release Date: {_value(data.release_date, 'Unknown')}",
                f"OTT Platform: {_value(data.ott_platform, 'Researching')}",
                f"OTT Release Date: {_value(data.ott_release_date, 'Researching')}",
                f"Requester Email: {_value(item.email)}",
                f"Requester WhatsApp / Phone: {_value(item.whatsapp_phone)}",
                f"Comments: {_value(item.details, limit=420)}",
                f"Request Time: {_value(item.created_at, 'Unknown')}",
                f"Request Status: {_value(data.status, 'Unknown')}",
                f"Already in library: {'Yes' if data.already_in_library else 'No'}",
                f"Local Movie ID: {_value(data.movie_id, 'Pending')}",
                f"Movie URL: {_value(data.movie_url)}",
                f"Poster: {_value(data.poster_url)}",
                f"Admin URL: {settings.SITE_URL.rstrip('/')}/admin/requests/{item.request_id}",
            ]
        )
        return "\n".join(lines)[:1900]

    def contact_message(self, item: ContactRequest) -> str:
        if item.request_type == "DONATION_REPORT":
            # Screenshots stay behind admin authentication; never publish a private media URL.
            return "\n".join([
                "NEW DONATION REPORT — MANUAL VERIFICATION REQUIRED",
                f"Request ID: {item.request_id}",
                f"Name: {_value(item.name)}", f"Email: {_value(item.email)}",
                f"Account: {_value(item.issue_type)}",
                f"Note: {_value(item.comment, limit=600)}",
                f"Screenshot: {'Attached in private admin inbox and email' if item.screenshot_path else 'Not supplied'}",
                "No donation has been credited automatically.",
                f"Admin URL: {settings.SITE_URL.rstrip('/')}/admin/contact-requests/{item.request_id}",
            ]).replace("@", "@\u200b")[:1900]
        if item.request_type == "ACCESS_REQUEST":
            lines = [
                "🔐 NEW ACCESS REQUEST",
                f"Request ID: {item.request_id}",
                f"Name: {_value(item.name)}",
                f"WhatsApp: {_value(item.whatsapp)}",
                f"Phone: {_value(item.phone)}",
                f"Email: {_value(item.email)}",
                f"Reason / Comment: {_value(item.comment, limit=700)}",
                f"Submitted Time: {_value(item.created_at, 'Unknown')}",
                f"Status: {_value(item.status, 'Unknown')}",
            ]
        else:
            lines = [
                "⚠️ NEW WEBSITE ISSUE",
                f"Request ID: {item.request_id}",
                f"Issue Type: {TYPE_LABELS.get(item.request_type, item.request_type)}",
                f"Name: {_value(item.name)}",
                f"WhatsApp: {_value(item.whatsapp)}",
                f"Phone: {_value(item.phone)}",
                f"Email: {_value(item.email)}",
                f"Movie Name: {_value(item.movie_name)}",
                f"TMDB ID: {_value(item.tmdb_id)}",
                f"Movie URL: {_value(item.movie_url)}",
                f"Expected OTT Platform: {_value(item.expected_ott_platform)}",
                f"Expected OTT Date: {_value(item.expected_ott_release_date)}",
                f"Evidence URL: {_value(item.evidence_url)}",
                f"Comment: {_value(item.comment, limit=600)}",
                f"Submitted Time: {_value(item.created_at, 'Unknown')}",
                f"Status: {_value(item.status, 'Unknown')}",
            ]
        lines.append(
            f"Admin URL: {settings.SITE_URL.rstrip('/')}/admin/contact-requests/{item.request_id}"
        )
        return "\n".join(lines)[:1900]

    def series_message(self, item: SeriesRequest, *, completion: bool = False) -> str:
        title = getattr(item, "verified_title", None) or item.title
        season_label = f"Season {item.season_number}" if item.season_number else "Full Series"
        first_air = getattr(item, "verified_first_air_date", None)
        year = first_air.year if first_air else None
        lang = getattr(item, "verified_language_name", None) or item.original_language
        poster_url = canonical_poster_url(getattr(item, "poster_path", None))
        series_url = (
            f"{settings.SITE_URL.rstrip('/')}/series/{item.resolved_series_id}"
            if item.resolved_series_id
            else None
        )
        lines = [
            "📺 SERIES REQUEST COMPLETED" if completion else "📺 NEW SERIES REQUEST",
            f"Request ID: {item.request_id}",
            f"Series Title: {_value(title, 'Unknown')}",
        ]
        orig = getattr(item, "original_title", None)
        if orig and orig.casefold() != title.casefold():
            lines.append(f"Original Series Title: {_value(orig)}")
        lines.extend(
            [
                f"Season: {season_label}",
                f"Year: {_value(year, 'Unknown')}",
                f"Language: {_value(lang, 'Unknown')}{' (Anime)' if item.is_anime else ''}",
                f"TMDB ID: {_value(item.tmdb_id, 'Pending')}",
                f"IMDb ID: {_value(item.imdb_id, 'Pending')}",
                f"Expected OTT Platform: {_value(item.platform, 'Researching')}",
                f"Requester Email: {_value(item.requester_email)}",
                f"Requester WhatsApp / Phone: {_value(getattr(item, 'whatsapp_phone', None))}",
                f"Comments: {_value(item.notes, limit=420)}",
                f"Request Time: {_value(item.created_at, 'Unknown')}",
                f"Request Status: {_value(item.status, 'Unknown')}",
                f"Votes: {item.request_count or 1}",
                f"Local Series ID: {_value(item.resolved_series_id, 'Pending')}",
                f"Series URL: {_value(series_url)}",
                f"Poster: {_value(poster_url)}",
                f"Admin URL: {settings.SITE_URL.rstrip('/')}/admin/series?tab=requests",
            ]
        )
        return "\n".join(lines)[:1900]

    def create(
        self,
        *,
        request_id: str,
        request_kind: str,
        notification_type: str,
        event_key: str,
    ) -> RequestNotificationDelivery:
        dedupe_key = f"{request_kind}:{request_id}:DISCORD:{event_key}"
        existing = (
            self.db.query(RequestNotificationDelivery)
            .filter_by(dedupe_key=dedupe_key)
            .first()
        )
        if existing:
            return existing
        configured = NotificationService.discord_method()["configured"]
        record = RequestNotificationDelivery(
            request_id=request_id,
            request_kind=request_kind,
            notification_type=notification_type,
            provider="DISCORD",
            dedupe_key=dedupe_key,
            status="PENDING" if configured else "NOT_CONFIGURED",
        )
        self.db.add(record)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return (
                self.db.query(RequestNotificationDelivery)
                .filter_by(dedupe_key=dedupe_key)
                .one()
            )
        self._sync_contact_status(record)
        self.db.commit()
        return record

    def enqueue(self, record: RequestNotificationDelivery) -> RequestNotificationDelivery:
        if record.status == "NOT_CONFIGURED":
            return record
        try:
            from app.workers.celery_app import celery_app

            celery_app.send_task(
                "notifications.request_discord",
                args=[record.id],
                ignore_result=True,
            )
        except Exception as exc:
            record.status = "FAILED"
            record.sanitized_error = sanitize_error(exc)
            self._sync_contact_status(record)
            self.db.commit()
        return record

    def schedule_submission(
        self, item: MovieRequest | ContactRequest | SeriesRequest
    ) -> RequestNotificationDelivery:
        if isinstance(item, MovieRequest):
            request_kind = "MOVIE_REQUEST"
            notification_type = "MOVIE_REQUEST_SUBMITTED"
        elif isinstance(item, SeriesRequest):
            request_kind = "SERIES_REQUEST"
            notification_type = "SERIES_REQUEST_SUBMITTED"
        else:
            request_kind = "CONTACT_REQUEST"
            notification_type = f"{item.request_type}_SUBMITTED"
        record = self.create(
            request_id=item.request_id,
            request_kind=request_kind,
            notification_type=notification_type,
            event_key="SUBMITTED",
        )
        return self.enqueue(record)

    def schedule_ott_update(self, item: MovieRequest, event_key: str) -> RequestNotificationDelivery:
        record = self.create(
            request_id=item.request_id,
            request_kind="MOVIE_REQUEST",
            notification_type="MOVIE_REQUEST_OTT_UPDATE",
            event_key=f"OTT_UPDATE:{event_key}",
        )
        return self.enqueue(record)

    def schedule_completion(
        self, item: MovieRequest | SeriesRequest
    ) -> RequestNotificationDelivery:
        is_series = isinstance(item, SeriesRequest)
        record = self.create(
            request_id=item.request_id,
            request_kind="SERIES_REQUEST" if is_series else "MOVIE_REQUEST",
            notification_type="SERIES_REQUEST_COMPLETED" if is_series else "MOVIE_REQUEST_COMPLETED",
            event_key="ADMIN_COMPLETION",
        )
        return self.enqueue(record)

    def schedule_admin_resend(
        self, item: MovieRequest | ContactRequest | SeriesRequest
    ) -> RequestNotificationDelivery:
        if isinstance(item, MovieRequest):
            request_kind = "MOVIE_REQUEST"
        elif isinstance(item, SeriesRequest):
            request_kind = "SERIES_REQUEST"
        else:
            request_kind = "CONTACT_REQUEST"
        record = self.create(
            request_id=item.request_id,
            request_kind=request_kind,
            notification_type="ADMIN_RESEND",
            event_key=f"ADMIN_RESEND:{uuid4()}",
        )
        return self.enqueue(record)

    def deliver(self, delivery_id: int) -> dict:
        record = self.db.get(RequestNotificationDelivery, delivery_id)
        if not record:
            return {"status": "MISSING", "delivery_id": delivery_id}
        if record.status == "SENT":
            return {"status": "SENT", "delivery_id": record.id, "deduplicated": True}
        if not NotificationService.discord_method()["configured"]:
            record.status = "NOT_CONFIGURED"
            record.sanitized_error = None
            self._sync_contact_status(record)
            self.db.commit()
            return {"status": record.status, "delivery_id": record.id}
        now = datetime.now(timezone.utc)
        record.attempt_count = (record.attempt_count or 0) + 1
        record.attempted_at = now
        item = self._request(record)
        if not item:
            record.status = "FAILED"
            record.sanitized_error = "Request record no longer exists"
            self.db.commit()
            return {"status": record.status, "delivery_id": record.id}
        if record.request_kind == "MOVIE_REQUEST":
            message = self.movie_message(
                item,
                update=record.notification_type == "MOVIE_REQUEST_OTT_UPDATE",
                completion=record.notification_type == "MOVIE_REQUEST_COMPLETED",
            )
        elif record.request_kind == "SERIES_REQUEST":
            message = self.series_message(
                item,
                completion=record.notification_type == "SERIES_REQUEST_COMPLETED",
            )
        else:
            message = self.contact_message(item)
        try:
            NotificationService(self.db)._discord(message)
        except Exception as exc:
            safe_error = sanitize_error(exc)
            record.status = "FAILED"
            record.sanitized_error = safe_error
            self._sync_contact_status(record)
            self.db.commit()
            raise DiscordDeliveryError(safe_error) from exc
        record.status = "SENT"
        record.sent_at = now
        record.sanitized_error = None
        self.db.add(
            NotificationLog(
                fingerprint=record.dedupe_key,
                channel="discord",
                severity="info",
                message=message,
                last_notified_at=now,
            )
        )
        self._sync_contact_status(record)
        self.db.commit()
        return {"status": record.status, "delivery_id": record.id}

    def recover(self, limit: int = 100) -> list[int]:
        if not NotificationService.discord_method()["configured"]:
            return []
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=5)
        rows = (
            self.db.query(RequestNotificationDelivery)
            .filter(
                RequestNotificationDelivery.provider == "DISCORD",
                RequestNotificationDelivery.status.in_({"PENDING", "FAILED", "NOT_CONFIGURED"}),
                RequestNotificationDelivery.attempt_count < 6,
                or_(
                    RequestNotificationDelivery.attempted_at.is_(None),
                    RequestNotificationDelivery.attempted_at < cutoff,
                ),
            )
            .order_by(RequestNotificationDelivery.created_at.asc())
            .limit(limit)
            .all()
        )
        queued = []
        for row in rows:
            row.status = "PENDING"
            row.sanitized_error = None
            self.db.commit()
            self.enqueue(row)
            queued.append(row.id)
        return queued

    def _request(self, record: RequestNotificationDelivery):
        if record.request_kind == "MOVIE_REQUEST":
            model = MovieRequest
        elif record.request_kind == "SERIES_REQUEST":
            model = SeriesRequest
        else:
            model = ContactRequest
        return self.db.query(model).filter_by(request_id=record.request_id).first()

    def _sync_contact_status(self, record: RequestNotificationDelivery) -> None:
        if record.request_kind != "CONTACT_REQUEST":
            return
        item = self.db.query(ContactRequest).filter_by(request_id=record.request_id).first()
        if item:
            item.discord_status = record.status


def serialize_delivery(row: RequestNotificationDelivery) -> dict:
    return {
        "request_id": row.request_id,
        "notification_type": row.notification_type,
        "provider": row.provider,
        "attempted_at": row.attempted_at,
        "sent_at": row.sent_at,
        "status": row.status,
        "attempt_count": row.attempt_count,
        "sanitized_error": row.sanitized_error,
        "created_at": row.created_at,
    }
