"""Series request validation, catalog deduplication, and serialization helpers."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.operations import SeriesRequest
from app.models.series import SeriesAlias, SeriesSeason, SeriesSubject
from app.models.tv_show import TVShow
from app.repositories import series_repository as repo
from app.services.languages import (
    INDIAN_ORIGINAL_LANGUAGE_CODES,
    language_name,
    normalize_language_code,
)

SERIES_REQUEST_STATUSES = ("pending", "approved", "added", "rejected")
OPEN_SERIES_REQUEST_STATUSES = ("pending", "approved")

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
    return {
        "id": item.id,
        "request_id": item.request_id,
        "title": item.title,
        "original_language": item.original_language,
        "language_name": lang_display,
        "is_anime": bool(item.is_anime),
        "season_number": item.season_number,
        "platform": item.platform,
        "external_url": item.external_url,
        "tmdb_id": item.tmdb_id,
        "imdb_id": item.imdb_id,
        "notes": item.notes,
        "requester_email": item.requester_email,
        "user_id": item.user_id,
        "request_count": item.request_count,
        "status": item.status,
        "admin_notes": item.admin_notes,
        "resolved_series_id": item.resolved_series_id,
        "resolved_series": resolved_series,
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
        "original_language": item.original_language,
        "language_name": lang_display,
        "is_anime": bool(item.is_anime),
        "season_number": item.season_number,
        "platform": item.platform,
        "request_count": item.request_count,
        "status": item.status,
        "created_at": item.created_at,
    }


def notify_new_series_request(db: Session, item: SeriesRequest) -> None:
    """Best-effort admin Telegram notification; never fails or rolls back caller."""
    try:
        from app.services.notification_service import NotificationService

        season_label = f"Season {item.season_number}" if item.season_number else "Full Series"
        message = (
            "📺 NEW SERIES REQUEST\n"
            f"Request ID: {item.request_id}\n"
            f"Title: {item.title}\n"
            f"Season: {season_label}\n"
            f"Language: {item.original_language}{' (Anime)' if item.is_anime else ''}\n"
            f"Expected OTT: {item.platform or 'Not specified'}\n"
            f"TMDB ID: {item.tmdb_id or 'Not supplied'}\n"
            f"External URL: {item.external_url or 'Not supplied'}\n"
            f"Votes: {item.request_count}\n"
            f"Admin: {settings.SITE_URL.rstrip('/')}/admin/series?tab=requests"
        )
        NotificationService(db).notify(
            message,
            severity="info",
            fingerprint=f"series-request:{item.request_id}",
            channels=("telegram",),
        )
    except Exception:
        pass
