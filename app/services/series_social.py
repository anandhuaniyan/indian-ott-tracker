"""Series social publishing service for Pinterest and Instagram.

Provides bounded, deduplicated social candidate selection, caption formatting,
canonical link generation, and shared daily posting cap enforcement with movies.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import and_, case, func, or_
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.genre import Genre
from app.models.instagram import InstagramPost
from app.models.ott_platform import OttPlatform
from app.models.pinterest import PinterestBoard, PinterestPin
from app.models.series import (
    SeriesClassification,
    SeriesContentPolicy,
    SeriesOffer,
    SeriesSubject,
)
from app.models.series_social import SeriesSocialPost
from app.models.tv_show import TVShow
from app.services.languages import language_name

logger = logging.getLogger(__name__)

INDIAN_LANGUAGES = {"ml", "ta", "te", "hi", "kn"}
DEFAULT_DAILY_PIN_LIMIT = 15
DEFAULT_DAILY_IG_LIMIT = 15

LANGUAGE_HASHTAG_MAP = {
    "ml": ["MalayalamSeries", "Mollywood", "MalayalamOTT"],
    "ta": ["TamilSeries", "Kollywood", "TamilOTT"],
    "te": ["TeluguSeries", "Tollywood", "TeluguOTT"],
    "hi": ["HindiSeries", "Bollywood", "HindiOTT"],
    "kn": ["KannadaSeries", "Sandalwood", "KannadaOTT"],
    "ja": ["Anime", "AnimeSeries", "JapaneseAnime", "Otaku", "AnimeIndia"],
    "ko": ["Kdrama", "KoreanDrama", "KSeries"],
    "en": ["TVSeries", "BingeWatch", "EnglishSeries"],
}

BOARD_LANGUAGE_MAP = {
    "ml": "Malayalam Movies & OTT",
    "ta": "Tamil Movies & OTT",
    "te": "Telugu Movies & OTT",
    "hi": "Hindi Movies & OTT",
    "kn": "Kannada Movies & OTT",
    "en": "English & Hollywood Movies",
    "ja": "International Cinema & Anime",
    "ko": "International Cinema & Anime",
    "intl": "International Cinema & Anime",
}


def _now_in_site_zone() -> datetime:
    tz_name = getattr(settings, "SITE_TIMEZONE", "Asia/Singapore") or "Asia/Singapore"
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("Asia/Singapore")
    return datetime.now(timezone.utc).astimezone(tz)


def ensure_series_social_tables(db: Session) -> None:
    """Ensure series social tables exist in the database."""
    from app.database.base import Base

    Base.metadata.create_all(bind=db.get_bind(), tables=[SeriesSocialPost.__table__])


def get_shared_daily_social_allowance(
    db: Session,
    platform: str = "pinterest",
    daily_cap: int | None = None,
) -> dict[str, Any]:
    """Calculate combined daily publishing count and remaining quota for movies + series.

    Strictly preserves platform daily posting caps so total combined daily posts
    never exceed platform thresholds.
    """
    ensure_series_social_tables(db)
    target_platform = platform.lower()
    cap = daily_cap or (
        DEFAULT_DAILY_PIN_LIMIT if target_platform == "pinterest" else DEFAULT_DAILY_IG_LIMIT
    )

    start_of_day = _now_in_site_zone().replace(hour=0, minute=0, second=0, microsecond=0)

    # 1. Count movie posts published today
    if target_platform == "pinterest":
        movie_published = (
            db.query(PinterestPin)
            .filter(PinterestPin.published_at >= start_of_day)
            .count()
        )
    elif target_platform == "instagram":
        movie_published = (
            db.query(InstagramPost)
            .filter(InstagramPost.published_at >= start_of_day)
            .count()
        )
    else:
        movie_published = 0

    # 2. Count series posts published today
    series_published = (
        db.query(SeriesSocialPost)
        .filter(
            SeriesSocialPost.platform == target_platform,
            SeriesSocialPost.published_at >= start_of_day,
            SeriesSocialPost.status == "PUBLISHED",
        )
        .count()
    )

    total_published = movie_published + series_published
    remaining = max(0, cap - total_published)

    return {
        "platform": target_platform,
        "daily_cap": cap,
        "movie_published_today": movie_published,
        "series_published_today": series_published,
        "total_published_today": total_published,
        "remaining_allowance": remaining,
    }


def get_series_ott_info(show: TVShow, db: Session) -> tuple[str, str | None]:
    """Get the primary active Indian OTT streaming platform and release date for a series."""
    subj = db.query(SeriesSubject).filter_by(tv_show_id=show.id).first()
    if not subj:
        return ("OTT", None)

    offer = (
        db.query(SeriesOffer, OttPlatform)
        .join(OttPlatform, OttPlatform.id == SeriesOffer.provider_id)
        .filter(
            SeriesOffer.subject_id == subj.id,
            SeriesOffer.country == "IN",
            SeriesOffer.state == "PRESENT",
        )
        .order_by(SeriesOffer.id)
        .first()
    )
    if offer:
        plat = offer[1]
        offer_row = offer[0]
        date_str = (
            offer_row.effective_start.strftime("%B %d, %Y")
            if offer_row.effective_start
            else None
        )
        return (plat.name, date_str)

    return ("OTT", None)


def get_series_hashtags(
    show: TVShow,
    ott_platform: str,
    is_anime: bool = False,
) -> list[str]:
    """Generate curated, clean hashtags for Instagram and Pinterest series posts."""
    tags: list[str] = []

    # 1. Cleaned Title Tag
    clean_title = re.sub(r"[^\w]", "", show.name or "")
    if clean_title:
        tags.append(clean_title)

    # 2. Language & Regional Cinema Tags
    lang = (show.original_language or "").lower()
    if is_anime or lang == "ja":
        tags.extend(LANGUAGE_HASHTAG_MAP.get("ja", ["Anime", "AnimeSeries"]))
    elif lang in LANGUAGE_HASHTAG_MAP:
        tags.extend(LANGUAGE_HASHTAG_MAP[lang])
    else:
        tags.append("TVSeries")

    # 3. OTT Platform Tag
    clean_platform = re.sub(r"[^\w]", "", ott_platform or "OTT")
    if clean_platform and clean_platform.lower() != "ott":
        tags.append(clean_platform)

    # 4. Global Discovery Tags
    tags.extend(["IndianOTT", "OTTTracker", "StreamingNow"])

    # Deduplicate while preserving order and prefix with #
    seen = set()
    result = []
    for t in tags:
        lower = t.lower()
        if lower not in seen:
            seen.add(lower)
            result.append(f"#{t}")

    return result


def format_series_caption(
    show: TVShow,
    ott_platform: str,
    canonical_base: str = "https://otttracker.in",
    is_anime: bool = False,
) -> str:
    """Format an engaging, clean Instagram caption for a series release."""
    year = show.first_air_date.year if show.first_air_date else None
    year_str = f" ({year})" if year else ""
    lang_full = language_name(show.original_language)

    genres = [g.name for g in show.genres] if show.genres else []
    genre_str = ", ".join(genres[:4]) if genres else "Drama"

    caption_lines = [
        f"📺 {show.name}{year_str}",
        "",
        f"📌 Language: {lang_full}",
        f"🎭 Genres: {genre_str}",
    ]

    if show.number_of_seasons:
        ep_info = (
            f" ({show.number_of_episodes} Episodes)"
            if show.number_of_episodes
            else ""
        )
        caption_lines.append(f"🎬 Seasons: {show.number_of_seasons}{ep_info}")

    caption_lines.append(f"✨ Available on: {ott_platform}")
    caption_lines.append("")

    if show.overview:
        overview_clean = show.overview.strip()
        if len(overview_clean) > 220:
            overview_clean = overview_clean[:217] + "..."
        caption_lines.append(f'"{overview_clean}"')
        caption_lines.append("")

    canonical_url = f"{canonical_base.rstrip('/')}/series/{show.id}"
    caption_lines.append("Track verified episode releases & streaming updates:")
    caption_lines.append(f"👉 {canonical_url}")
    caption_lines.append("")

    hashtags = get_series_hashtags(show, ott_platform, is_anime=is_anime)
    caption_lines.append(" ".join(hashtags))

    return "\n".join(caption_lines)


def format_series_pin(
    show: TVShow,
    ott_platform: str,
    canonical_base: str = "https://otttracker.in",
    is_anime: bool = False,
) -> dict[str, str]:
    """Format Pinterest pin title, description, and board metadata for a series."""
    year = show.first_air_date.year if show.first_air_date else None
    year_str = f" ({year})" if year else ""
    lang_full = language_name(show.original_language)

    if is_anime:
        pin_title = f"{show.name}{year_str} — Watch Anime on {ott_platform} | OTTTracker"
        board_name = "International Cinema & Anime"
    else:
        pin_title = f"{show.name}{year_str} — Watch on {ott_platform} | OTTTracker"
        board_name = BOARD_LANGUAGE_MAP.get(
            (show.original_language or "").lower(),
            "OTT Releases & Streaming Updates",
        )

    pin_desc = (
        f"Stream {show.name} in {lang_full} on {ott_platform}. "
        f"Verified episode release dates, season guides, and streaming availability on OTTTracker."
    )

    canonical_url = f"{canonical_base.rstrip('/')}/series/{show.id}"

    return {
        "pin_title": pin_title[:100],
        "pin_description": pin_desc[:500],
        "destination_url": canonical_url,
        "board_name": board_name,
    }


def select_series_social_candidates(
    db: Session,
    platform: str = "instagram",
    limit: int = 10,
    include_pending: bool = False,
    enforce_daily_cap: bool = True,
) -> list[dict[str, Any]]:
    """Select high-signal, public series candidates eligible for social publishing.

    Selection Criteria:
      - Public visibility policy (PUBLIC)
      - Non-adult (adult == False)
      - Valid poster URL
      - Active Indian OTT offer (country == 'IN', state == 'PRESENT')
      - Deduplicated: not yet published on target platform
      - Prioritizes Indian regional languages (ml, ta, te, hi, kn) and anime (ja)
      - Bounded by shared daily posting cap
    """
    ensure_series_social_tables(db)
    target_platform = platform.lower()

    # Shared daily cap check
    allowance = get_shared_daily_social_allowance(db, platform=target_platform)
    remaining_allowance = allowance["remaining_allowance"]
    effective_limit = min(limit, remaining_allowance) if enforce_daily_cap else limit

    if effective_limit <= 0:
        logger.info(
            "Shared daily %s cap reached (%d/%d). No series candidates selected.",
            target_platform,
            allowance["total_published_today"],
            allowance["daily_cap"],
        )
        return []

    # Deduplication subquery
    posted_statuses = ["PUBLISHED"] if include_pending else ["PUBLISHED", "READY_FOR_REVIEW"]
    already_posted_show_ids = db.query(SeriesSocialPost.tv_show_id).filter(
        SeriesSocialPost.platform == target_platform,
        SeriesSocialPost.status.in_(posted_statuses),
    )

    # Anime classification lookup
    anime_show_ids = {
        row[0]
        for row in db.query(SeriesClassification.tv_show_id).filter(
            SeriesClassification.scheme == "anime",
            SeriesClassification.value == "anime",
            SeriesClassification.review_state == "CONFIRMED",
        ).all()
    }

    # Query public series with active OTT offer in IN
    query = (
        db.query(TVShow)
        .join(SeriesContentPolicy, SeriesContentPolicy.tv_show_id == TVShow.id)
        .join(SeriesSubject, SeriesSubject.tv_show_id == TVShow.id)
        .join(SeriesOffer, SeriesOffer.subject_id == SeriesSubject.id)
        .filter(
            SeriesContentPolicy.visibility == "PUBLIC",
            TVShow.adult.is_(False),
            TVShow.poster_path.isnot(None),
            TVShow.poster_path != "",
            SeriesOffer.country == "IN",
            SeriesOffer.state == "PRESENT",
            ~TVShow.id.in_(already_posted_show_ids),
        )
        .distinct()
    )

    shows = query.all()

    # Prioritization:
    # Tier 1: Indian Regional (ml, ta, te, hi, kn)
    # Tier 2: Anime (ja or anime classification)
    # Tier 3: Global hits (ko, en)
    # Tier 4: Other
    def priority_key(s: TVShow) -> tuple[int, float]:
        lang = (s.original_language or "").lower()
        is_anime = s.id in anime_show_ids or lang == "ja"
        tier = 4
        if lang in INDIAN_LANGUAGES:
            tier = 1
        elif is_anime:
            tier = 2
        elif lang in ("ko", "en"):
            tier = 3
        pop = s.popularity or 0.0
        return (tier, -pop)

    sorted_shows = sorted(shows, key=priority_key)[:effective_limit]

    candidates = []
    canonical_base = getattr(settings, "SITE_URL", "https://otttracker.in") or "https://otttracker.in"

    for show in sorted_shows:
        ott_platform, release_date = get_series_ott_info(show, db)
        is_anime = show.id in anime_show_ids or (show.original_language or "").lower() == "ja"

        caption = format_series_caption(
            show,
            ott_platform=ott_platform,
            canonical_base=canonical_base,
            is_anime=is_anime,
        )
        pin_meta = format_series_pin(
            show,
            ott_platform=ott_platform,
            canonical_base=canonical_base,
            is_anime=is_anime,
        )
        hashtags = get_series_hashtags(show, ott_platform, is_anime=is_anime)

        poster_url = (
            f"https://image.tmdb.org/t/p/w780{show.poster_path}"
            if show.poster_path and show.poster_path.startswith("/")
            else show.poster_path
        )

        candidates.append(
            {
                "show_id": show.id,
                "name": show.name,
                "original_language": show.original_language,
                "language_name": language_name(show.original_language),
                "is_anime": is_anime,
                "ott_platform": ott_platform,
                "ott_release_date": release_date,
                "poster_url": poster_url,
                "canonical_url": f"{canonical_base.rstrip('/')}/series/{show.id}",
                "caption": caption,
                "pin_title": pin_meta["pin_title"],
                "pin_description": pin_meta["pin_description"],
                "board_name": pin_meta["board_name"],
                "hashtags": hashtags,
            }
        )

    return candidates


def generate_series_social_previews(
    db: Session,
    platform: str = "all",
    limit: int = 5,
    save_db: bool = False,
) -> dict[str, Any]:
    """Generate dry-run social publishing previews for series without calling external APIs.

    Safe for development and CI/testing environments.
    """
    ensure_series_social_tables(db)
    target_platforms = (
        ["pinterest", "instagram"]
        if platform.lower() == "all"
        else [platform.lower()]
    )

    results: dict[str, Any] = {
        "status": "SUCCESS",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "platforms": {},
    }

    for plat in target_platforms:
        allowance = get_shared_daily_social_allowance(db, platform=plat)
        candidates = select_series_social_candidates(
            db,
            platform=plat,
            limit=limit,
            enforce_daily_cap=False,  # Preview can examine candidates without consuming quota
        )

        saved_count = 0
        if save_db:
            for c in candidates:
                exists = (
                    db.query(SeriesSocialPost)
                    .filter_by(tv_show_id=c["show_id"], platform=plat)
                    .first()
                )
                if not exists:
                    post = SeriesSocialPost(
                        tv_show_id=c["show_id"],
                        platform=plat,
                        post_type="ANIME_HIGHLIGHT" if c["is_anime"] else "SERIES_RELEASE",
                        status="PREVIEW",
                        title=c["pin_title"] if plat == "pinterest" else c["name"],
                        caption=c["pin_description"] if plat == "pinterest" else c["caption"],
                        destination_url=c["canonical_url"],
                        image_url=c["poster_url"],
                        ott_provider=c["ott_platform"],
                    )
                    db.add(post)
                    saved_count += 1
            if saved_count > 0:
                db.commit()

        results["platforms"][plat] = {
            "daily_allowance": allowance,
            "candidate_count": len(candidates),
            "saved_records": saved_count,
            "candidates": candidates,
        }

    return results


def create_series_pin_candidate(
    show: TVShow,
    db: Session,
) -> SeriesSocialPost | None:
    """Create a Pinterest candidate record for a series respecting idempotency."""
    ensure_series_social_tables(db)
    existing = (
        db.query(SeriesSocialPost)
        .filter_by(tv_show_id=show.id, platform="pinterest")
        .first()
    )
    if existing:
        return None

    ott_platform, _ = get_series_ott_info(show, db)
    is_anime = (show.original_language or "").lower() == "ja"
    pin_meta = format_series_pin(
        show,
        ott_platform=ott_platform,
        is_anime=is_anime,
    )

    poster_url = (
        f"https://image.tmdb.org/t/p/w780{show.poster_path}"
        if show.poster_path and show.poster_path.startswith("/")
        else show.poster_path
    )

    post = SeriesSocialPost(
        tv_show_id=show.id,
        platform="pinterest",
        post_type="ANIME_HIGHLIGHT" if is_anime else "SERIES_RELEASE",
        status="READY_FOR_REVIEW",
        title=pin_meta["pin_title"],
        caption=pin_meta["pin_description"],
        destination_url=pin_meta["destination_url"],
        image_url=poster_url,
        ott_provider=ott_platform,
    )
    db.add(post)
    db.commit()
    return post
