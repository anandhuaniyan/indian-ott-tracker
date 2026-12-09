"""Series request validation, catalog deduplication, and serialization helpers."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import unicodedata
from typing import Any

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.secrets import sanitize_error
from app.models.operations import RequestNotificationDelivery, SeriesRequest
from app.models.series import SeriesAlias, SeriesSeason, SeriesSubject
from app.models.tv_show import TVShow
from app.repositories import series_repository as repo
from app.services.email_layout import build_transactional_email, canonical_poster_url, deliver_email
from app.services.languages import (
    INDIAN_ORIGINAL_LANGUAGE_CODES,
    language_name,
    normalize_language_code,
)

SERIES_REQUEST_STATUSES = ("pending", "approved", "added", "rejected")
OPEN_SERIES_REQUEST_STATUSES = ("pending", "approved")
SERIES_EMAIL_KINDS = ("confirmation", "completion", "rejection", "admin_notification")

ALLOWED_SERIES_LANGUAGES = set(INDIAN_ORIGINAL_LANGUAGE_CODES) | {
    "ja",
    "en",
    "ko",
    "zh",
    "es",
    "fr",
    "th",
    "other",
    "anime",
}

SERIES_LANGUAGE_ALIASES = {
    "malayalam": "ml",
    "tamil": "ta",
    "telugu": "te",
    "hindi": "hi",
    "kannada": "kn",
    "bengali": "bn",
    "marathi": "mr",
    "punjabi": "pa",
    "gujarati": "gu",
    "odia": "or",
    "assamese": "as",
    "japanese": "ja",
    "english": "en",
    "korean": "ko",
}

SERIES_PLATFORM_OPTIONS = (
    "Netflix",
    "Prime Video",
    "JioHotstar",
    "SonyLIV",
    "ZEE5",
    "Sun NXT",
    "ManoramaMAX",
    "Aha",
    "Hoichoi",
    "Apple TV+",
    "Other",
)

TMDB_TV_URL_RE = re.compile(r"themoviedb\.org/tv/(\d+)", re.IGNORECASE)
IMDB_TITLE_URL_RE = re.compile(r"imdb\.com/title/(tt\d{5,12})", re.IGNORECASE)


def normalize_series_title(title: str | None) -> str:
    return " ".join(unicodedata.normalize("NFKC", title or "").casefold().split())


def normalize_series_language(
    value: str | None, *, is_anime: bool = False
) -> tuple[str, bool]:
    raw = str(value or "").strip().lower()
    if raw in SERIES_LANGUAGE_ALIASES:
        raw = SERIES_LANGUAGE_ALIASES[raw]
    else:
        raw = normalize_language_code(raw) or ""

    if raw == "anime":
        return "ja", True

    if raw not in ALLOWED_SERIES_LANGUAGES:
        raise ValueError(
            "Unsupported language. Choose an Indian language or Anime / Other."
        )

    return raw, bool(is_anime)


def extract_ids_from_external_url(
    url: str | None,
) -> tuple[int | None, str | None]:
    if not url:
        return None, None
    tmdb_id = None
    imdb_id = None
    tmdb_match = TMDB_TV_URL_RE.search(url)
    if tmdb_match:
        try:
            parsed = int(tmdb_match.group(1))
            if 1 <= parsed <= 2_147_483_647:
                tmdb_id = parsed
        except ValueError:
            pass
    imdb_match = IMDB_TITLE_URL_RE.search(url)
    if imdb_match:
        imdb_id = imdb_match.group(1).lower()
    return tmdb_id, imdb_id


def find_existing_public_series(
    db: Session,
    *,
    normalized_title: str,
    tmdb_id: int | None = None,
    season_number: int | None = None,
) -> tuple[TVShow | None, bool]:
    """Return (matching public TVShow, season_already_live)."""
    base = repo.public_query(db)
    show: TVShow | None = None
    if tmdb_id is not None:
        show = base.filter(TVShow.tmdb_id == tmdb_id).first()

    if show is None and normalized_title:
        alias_show_ids = (
            db.query(SeriesSubject.tv_show_id)
            .join(SeriesAlias, SeriesAlias.subject_id == SeriesSubject.id)
            .filter(
                SeriesSubject.tv_show_id.is_not(None),
                SeriesAlias.normalized_title == normalized_title,
            )
        )
        show = (
            base.filter(
                or_(
                    func.lower(func.trim(TVShow.name)) == normalized_title,
                    func.lower(func.trim(TVShow.original_name)) == normalized_title,
                    TVShow.id.in_(alias_show_ids),
                )
            )
            .order_by(TVShow.popularity.desc().nullslast(), TVShow.id.asc())
            .first()
        )

    if show is None:
        return None, False

    if season_number is None:
        return show, True

    public_seasons = (
        db.query(SeriesSeason.season_number)
        .filter(
            SeriesSeason.tv_show_id == show.id,
            SeriesSeason.visibility == "PUBLIC",
        )
        .all()
    )
    if public_seasons:
        season_numbers = {row[0] for row in public_seasons}
        return show, (season_number in season_numbers)

    # Fallback if show has no individual SeriesSeason rows stored
    if show.number_of_seasons is None:
        return show, season_number <= 1
    return show, season_number <= show.number_of_seasons


def serialize_series_request(
    item: SeriesRequest, db: Session | None = None
) -> dict[str, Any]:
    resolved_series = None
    if db is not None and item.resolved_series_id:
        show = db.get(TVShow, item.resolved_series_id)
        if show:
            resolved_series = {
                "id": show.id,
                "tmdb_id": show.tmdb_id,
                "name": show.name,
                "poster_path": show.poster_path,
                "original_language": show.original_language,
                "number_of_seasons": show.number_of_seasons,
                "url": f"/series/{show.id}",
            }

    lang_display = (
        "Anime / Japanese"
        if item.is_anime and item.original_language == "ja"
        else "Other"
        if item.original_language == "other"
        else language_name(item.original_language)
    )
    email_summary = {
        kind: {
            "status": getattr(item, f"{kind}_email_status", "PENDING"),
            "sent_at": getattr(item, f"{kind}_email_sent_at", None),
            "last_error": getattr(item, f"{kind}_email_last_error", None),
            "last_attempt_at": getattr(item, f"{kind}_email_last_attempt_at", None),
            "attempt_count": getattr(item, f"{kind}_email_attempt_count", 0) or 0,
        }
        for kind in SERIES_EMAIL_KINDS
    }
    discord_delivery = None
    if db is not None:
        discord_delivery = (
            db.query(RequestNotificationDelivery)
            .filter(
                RequestNotificationDelivery.request_kind == "SERIES_REQUEST",
                RequestNotificationDelivery.request_id == item.request_id,
            )
            .order_by(RequestNotificationDelivery.id.desc())
            .first()
        )
    return {
        "id": item.id,
        "request_id": item.request_id,
        "title": item.title,
        "verified_title": getattr(item, "verified_title", None) or item.title,
        "original_title": getattr(item, "original_title", None),
        "verified_first_air_date": getattr(item, "verified_first_air_date", None),
        "number_of_seasons": getattr(item, "number_of_seasons", None),
        "poster_path": getattr(item, "poster_path", None) or (resolved_series["poster_path"] if resolved_series else None),
        "backdrop_path": getattr(item, "backdrop_path", None),
        "verified_overview": getattr(item, "verified_overview", None),
        "verified_genres": getattr(item, "verified_genres", None) or [],
        "verified_status": getattr(item, "verified_status", None),
        "original_language": item.original_language,
        "language_name": getattr(item, "verified_language_name", None) or lang_display,
        "is_anime": bool(item.is_anime),
        "season_number": item.season_number,
        "platform": item.platform,
        "external_url": item.external_url,
        "tmdb_id": item.tmdb_id,
        "imdb_id": item.imdb_id,
        "notes": item.notes,
        "requester_email": item.requester_email,
        "whatsapp_phone": getattr(item, "whatsapp_phone", None),
        "user_id": item.user_id,
        "request_count": item.request_count,
        "status": item.status,
        "series_existed_at_submission": bool(getattr(item, "series_existed_at_submission", False)),
        "admin_notes": item.admin_notes,
        "public_rejection_reason": getattr(item, "public_rejection_reason", None),
        "internal_rejection_reason": getattr(item, "internal_rejection_reason", None),
        "resolved_series_id": item.resolved_series_id,
        "resolved_series": resolved_series,
        "emails": email_summary,
        "discord_notification_status": discord_delivery.status if discord_delivery else None,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


def serialize_public_series_request(item: SeriesRequest) -> dict[str, Any]:
    """Sanitized public response with no requester PII or private admin fields."""
    lang_display = (
        "Anime / Japanese"
        if item.is_anime and item.original_language == "ja"
        else "Other"
        if item.original_language == "other"
        else language_name(item.original_language)
    )
    return {
        "request_id": item.request_id,
        "title": item.title,
        "verified_title": getattr(item, "verified_title", None) or item.title,
        "original_title": getattr(item, "original_title", None),
        "poster_path": getattr(item, "poster_path", None),
        "first_air_date": getattr(item, "verified_first_air_date", None),
        "number_of_seasons": getattr(item, "number_of_seasons", None),
        "tmdb_id": item.tmdb_id,
        "original_language": item.original_language,
        "language_name": getattr(item, "verified_language_name", None) or lang_display,
        "is_anime": bool(item.is_anime),
        "season_number": item.season_number,
        "platform": item.platform,
        "request_count": item.request_count,
        "status": item.status,
        "resolved_series_id": item.resolved_series_id,
        "confirmation_email_status": getattr(item, "confirmation_email_status", "PENDING"),
        "admin_notification_email_status": getattr(item, "admin_notification_email_status", "PENDING"),
        "created_at": item.created_at,
    }


def _aware(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def _safe_error(exc: Exception) -> str:
    return sanitize_error(f"{type(exc).__name__}: {exc}", limit=1000)


class SeriesRequestEmailService:
    """Confirmation, completion, rejection, and admin email delivery for SeriesRequest."""

    RETRY_COOLDOWN = timedelta(minutes=5)

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def configured(kind: str = "confirmation") -> bool:
        recipient_ready = bool(settings.ADMIN_NOTIFICATION_EMAIL) if kind == "admin_notification" else True
        return bool(settings.SMTP_HOST and settings.SMTP_FROM and recipient_ready)

    @staticmethod
    def _title(item: SeriesRequest) -> str:
        return getattr(item, "verified_title", None) or item.title

    def _message(self, item: SeriesRequest, kind: str) -> EmailMessage:
        title = self._title(item)
        show = self.db.get(TVShow, item.resolved_series_id) if item.resolved_series_id else None
        series_url = (
            f"{settings.SITE_URL.rstrip('/')}/series/{item.resolved_series_id}"
            if item.resolved_series_id
            else settings.SITE_URL.rstrip("/")
        )
        poster_url = canonical_poster_url(
            getattr(item, "poster_path", None) or (show.poster_path if show else None)
        )
        season_label = f"Season {item.season_number}" if item.season_number else "Full Series"
        details = [
            ("Original title", getattr(item, "original_title", None)),
            ("Season", season_label),
            ("Language", getattr(item, "verified_language_name", None) or language_name(item.original_language)),
            ("Expected platform", item.platform),
            ("Request reference", item.request_id),
        ]
        if kind == "confirmation":
            subject = f"TV Series Request Received — {title}"
            plain = (
                f"Your request for {title} ({season_label}) has been received. "
                f"We’ll verify its streaming availability and email you when it is available.\n\n"
                f"Current status: {item.status.title()}\nRequest reference: {item.request_id}\n"
                f"Website: {settings.SITE_URL.rstrip('/')}"
            )
            return build_transactional_email(
                to=item.requester_email,
                subject=subject,
                heading="Series request received",
                intro=f"Your request for {title} ({season_label}) has been received. An administrator will verify its streaming availability.",
                plain=plain,
                details=[*details, ("Status", item.status.title())],
                action_label="Visit OTT Tracker",
                action_url=f"{settings.SITE_URL.rstrip('/')}/series",
                poster_url=poster_url,
            )
        if kind == "completion":
            if not item.resolved_series_id or not show:
                raise ValueError("A linked local TV series is required for completion email")
            subject = f"Your Requested TV Series Is Now Available — {title}"
            plain = f"Good news — {title} has been added and is now available.\n\nView Series: {series_url}"
            return build_transactional_email(
                to=item.requester_email,
                subject=subject,
                heading="Your requested TV series is available",
                intro=f"An OTT Tracker administrator verified {title} and made its series page available.",
                plain=plain,
                details=details,
                action_label="View series",
                action_url=series_url,
                poster_url=poster_url,
            )
        if kind == "rejection":
            reason = (
                getattr(item, "public_rejection_reason", None)
                or item.admin_notes
                or "The series cannot currently be added."
            ).strip()
            subject = f"Update on Your TV Series Request — {title}"
            plain = f"We’re sorry, but {title} cannot currently be added.\n\n{reason}\n\nRequest reference: {item.request_id}"
            return build_transactional_email(
                to=item.requester_email,
                subject=subject,
                heading="Series request update",
                intro=f"We’re sorry, but {title} cannot currently be added. {reason}",
                plain=plain,
                details=details,
                poster_url=poster_url,
            )
        if kind == "admin_notification":
            admin_url = f"{settings.SITE_URL.rstrip('/')}/admin/series?tab=requests"
            subject = f"New TV Series Request — {title}"
            fields = [
                f"Series title: {title}",
                f"Season: {season_label}",
                f"TMDB ID: {item.tmdb_id or 'Unavailable'}",
                f"IMDb ID: {item.imdb_id or 'Unavailable'}",
                f"Language: {getattr(item, 'verified_language_name', None) or item.original_language}",
                f"Expected OTT: {item.platform or 'Not specified'}",
                f"Requester email: {item.requester_email or 'Not supplied'}",
                f"Request ID: {item.request_id}",
                f"Notes: {item.notes or 'None'}",
                f"Admin Series Requests: {admin_url}",
            ]
            return build_transactional_email(
                to=settings.ADMIN_NOTIFICATION_EMAIL,
                subject=subject,
                heading="New TV series request",
                intro=f"A viewer requested {title} ({season_label}).",
                plain="\n".join(fields),
                details=[*details, ("TMDB ID", item.tmdb_id), ("IMDb ID", item.imdb_id), ("Requester", item.requester_email), ("Notes", item.notes)],
                action_label="Open Series Requests",
                action_url=admin_url,
                poster_url=poster_url,
            )
        raise ValueError("Unknown series-request email kind")

    @staticmethod
    def _deliver(message: EmailMessage) -> None:
        deliver_email(message)

    def send(self, item: SeriesRequest, kind: str, *, respect_cooldown: bool = True) -> dict[str, Any]:
        if kind not in SERIES_EMAIL_KINDS:
            raise ValueError("Unknown series-request email kind")
        status_name = f"{kind}_email_status"
        sent_name = f"{kind}_email_sent_at"
        error_name = f"{kind}_email_last_error"
        attempt_name = f"{kind}_email_last_attempt_at"
        attempt_count_name = f"{kind}_email_attempt_count"

        if kind != "admin_notification" and not item.requester_email:
            setattr(item, status_name, "NOT_SUPPLIED")
            self.db.commit()
            return {"kind": kind, "status": "NOT_SUPPLIED", "sent": False}

        if kind == "completion":
            show = self.db.get(TVShow, item.resolved_series_id) if item.resolved_series_id else None
            if item.status != "added" or not show:
                return {"kind": kind, "status": getattr(item, status_name), "sent": False, "skipped": "series_not_added"}
        if kind == "rejection" and item.status != "rejected":
            return {"kind": kind, "status": getattr(item, status_name), "sent": False, "skipped": "request_not_rejected"}

        status = getattr(item, status_name)
        if status == "SENT":
            return {"kind": kind, "status": "SENT", "sent": False, "skipped": "already_sent"}

        now = datetime.now(timezone.utc)
        last_attempt = _aware(getattr(item, attempt_name))
        if respect_cooldown and last_attempt and last_attempt > now - self.RETRY_COOLDOWN:
            return {"kind": kind, "status": status, "sent": False, "skipped": "cooldown"}

        setattr(item, attempt_name, now)
        setattr(item, attempt_count_name, (getattr(item, attempt_count_name) or 0) + 1)

        if not self.configured(kind):
            setattr(item, status_name, "NOT_CONFIGURED")
            setattr(item, error_name, "SMTP is not configured")
            self.db.commit()
            return {"kind": kind, "status": "NOT_CONFIGURED", "sent": False}
        try:
            message = self._message(item, kind)
            self._deliver(message)
        except Exception as exc:
            setattr(item, status_name, "FAILED")
            setattr(item, error_name, _safe_error(exc))
            self.db.commit()
            return {"kind": kind, "status": "FAILED", "sent": False}
        setattr(item, status_name, "SENT")
        setattr(item, sent_name, now)
        setattr(item, error_name, None)
        self.db.commit()
        return {"kind": kind, "status": "SENT", "sent": True}


def notify_new_series_request(db: Session, item: SeriesRequest) -> bool:
    """Best-effort admin Telegram notification; never fails or rolls back caller."""
    try:
        from app.services.notification_service import NotificationService

        season_label = f"Season {item.season_number}" if item.season_number else "Full Series"
        title = getattr(item, "verified_title", None) or item.title
        lang_label = getattr(item, "verified_language_name", None) or item.original_language
        message = (
            "📺 NEW SERIES REQUEST\n"
            f"Request ID: {item.request_id}\n"
            f"Title: {title}\n"
            f"Original Title: {getattr(item, 'original_title', None) or 'Not applicable'}\n"
            f"Season: {season_label}\n"
            f"Language: {lang_label}{' (Anime)' if item.is_anime else ''}\n"
            f"Expected OTT: {item.platform or 'Not specified'}\n"
            f"TMDB ID: {item.tmdb_id or 'Pending'}\n"
            f"IMDb ID: {item.imdb_id or 'Pending'}\n"
            f"Requester Email: {item.requester_email or 'Not supplied'}\n"
            f"Requester WhatsApp/Phone: {getattr(item, 'whatsapp_phone', None) or 'Not supplied'}\n"
            f"Notes: {item.notes or 'Not supplied'}\n"
            f"External URL: {item.external_url or 'Not supplied'}\n"
            f"Status: {item.status}\n"
            f"Votes: {item.request_count}\n"
            f"Admin: {settings.SITE_URL.rstrip('/')}/admin/series?tab=requests"
        )
        return bool(
            NotificationService(db).notify(
                message,
                severity="info",
                fingerprint=f"series-request:{item.request_id}",
                channels=("telegram",),
            )
        )
    except Exception:
        return False
