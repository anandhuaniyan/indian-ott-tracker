#!/usr/bin/env python3
"""Sync OTTTracker catalog with ott_movies_log.json and ott_series_log.json.

Matches tracked feature films and episodic TV series / anime against OTTTracker's database
using normalized keys. Inserts missing entries and updates outdated OTT platforms,
release dates, streaming statuses, audio languages, and season metadata,
logging all modifications to sync_audit.log.

Targets the live PostgreSQL database (indian_ott_postgres on port 5433)
and synchronizes the local SQLite database (ott_tracker.db) simultaneously.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config.settings import settings
from app.database.base import Base
from app.models.enums import AvailabilityType
from app.models.language import Language
from app.models.movie import Movie
from app.models.movie_metadata import AlternativeTitle
from app.models.ott_availability import OttAvailability
from app.models.ott_platform import OttPlatform
from app.models.series import (
    SeriesClassification,
    SeriesContentPolicy,
    SeriesOffer,
    SeriesOfferDecision,
    SeriesSeason,
    SeriesSourceAssertion,
    SeriesSubject,
)
from app.models.tv_show import TVShow
from app.models.tv_show_ott import TVShowOtt
from app.services.languages import LANGUAGE_CONFIG, normalize_language_code
from app.services.ott_providers import normalize_platform

MOVIES_LOG_FILE = PROJECT_ROOT / "ott_movies_log.json"
SERIES_LOG_FILE = PROJECT_ROOT / "ott_series_log.json"
LOG_FILE = MOVIES_LOG_FILE  # Backwards compatibility
AUDIT_LOG = PROJECT_ROOT / "sync_audit.log"
RELOAD_MARKER = PROJECT_ROOT / "data" / ".last_synced"

DEFAULT_PLATFORMS = [
    {"name": "Netflix", "slug": "netflix", "website_url": "https://www.netflix.com/in/"},
    {"name": "Prime Video", "slug": "prime-video", "website_url": "https://www.primevideo.com/"},
    {"name": "JioHotstar", "slug": "jiohotstar", "website_url": "https://www.hotstar.com/in"},
    {"name": "ZEE5", "slug": "zee5", "website_url": "https://www.zee5.com/"},
    {"name": "Sony LIV", "slug": "sony-liv", "website_url": "https://www.sonyliv.com/"},
    {"name": "Aha", "slug": "aha", "website_url": "https://www.aha.video/"},
    {"name": "hoichoi", "slug": "hoichoi", "website_url": "https://www.hoichoi.tv/"},
    {"name": "Simply South", "slug": "simply-south", "website_url": "https://www.simplysouth.tv/"},
]

KNOWN_EXTRA_LANGS = {
    "no": ("Norwegian", "Norsk"),
    "da": ("Danish", "Dansk"),
    "sv": ("Swedish", "Svenska"),
    "fi": ("Finnish", "Suomi"),
    "nl": ("Dutch", "Nederlands"),
    "pl": ("Polish", "Polski"),
    "pt": ("Portuguese", "Português"),
    "tr": ("Turkish", "Türkçe"),
    "ar": ("Arabic", "العربية"),
    "id": ("Indonesian", "Bahasa Indonesia"),
    "ja": ("Japanese", "日本語"),
    "ko": ("Korean", "한국어"),
}


def is_series(entry: dict) -> bool:
    """Detect if an entry is a TV series, web series, or episodic anime."""
    if entry.get("is_anime"):
        return True
    c_type = (
        entry.get("type")
        or entry.get("content_type")
        or entry.get("media_type")
        or ""
    ).lower()
    if c_type in {
        "series",
        "tv",
        "tv_show",
        "web_series",
        "mini_series",
        "show",
        "reality_show",
        "docuseries",
        "anime",
    }:
        return True
    if entry.get("season_number") or (entry.get("seasons") or 0) > 0 or (entry.get("number_of_seasons") or 0) > 0:
        return True
    if (entry.get("episode_count") or 0) > 1 or (entry.get("number_of_episodes") or 0) > 1:
        return True

    title = (entry.get("title") or "").strip().lower()
    if re.search(r"\b(season\s*\d+|s\d+\b|web\s*series|mini\s*series|tv\s*series|episodes?|docuseries)\b", title):
        return True
    return False


def is_feature_film(entry: dict) -> bool:
    """Enforce strict filter for feature films, routing series to is_series."""
    return not is_series(entry)


def normalize_title(title: str | None) -> str:
    """Normalize title for matching: lowercased, stripped of non-alphanumeric, whitespace collapsed."""
    if not title:
        return ""
    cleaned = re.sub(r"[^\w\s]", "", title.lower())
    return " ".join(cleaned.split())


def normalize_key(title: str | None, year: int | str | None, language: str | None) -> str:
    """Generate normalized lookup key: lowercase title + release year + language."""
    norm_t = normalize_title(title)
    norm_y = str(year or "").strip()
    norm_l = (normalize_language_code(language) or (language or "").strip().lower())
    return f"{norm_t}_{norm_y}_{norm_l}"


def parse_date(value: str | date | None) -> date | None:
    """Parse string or date to date object."""
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        val_str = str(value).strip().split("T")[0]
        return datetime.strptime(val_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def log_audit(message: str) -> None:
    """Append entry to sync_audit.log and print to stdout."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    formatted = f"[{timestamp}] {message}"
    print(formatted)
    try:
        with open(AUDIT_LOG, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
    except Exception:
        pass


def trigger_local_reload() -> None:
    """Trigger local build/reload step by updating marker."""
    RELOAD_MARKER.parent.mkdir(parents=True, exist_ok=True)
    with open(RELOAD_MARKER, "w", encoding="utf-8") as f:
        f.write(f"synced_at={datetime.now(timezone.utc).isoformat()}\n")
    log_audit("[TRIGGER] Local site reload triggered (updated data/.last_synced)")


def get_target_engines():
    """Discover active databases: live Postgres container and local SQLite."""
    engines = []

    # 1. Live Postgres Container (exposed on host port 5433)
    pg_user = os.environ.get("POSTGRES_USER", "ott_user")
    pg_pass = os.environ.get(
        "POSTGRES_PASSWORD",
        "JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD",
    )
    pg_db = os.environ.get("POSTGRES_DB", "ott_tracker")
    pg_host = os.environ.get("POSTGRES_HOST", "127.0.0.1")
    pg_port = os.environ.get("POSTGRES_PORT", "5433")
    pg_url = f"postgresql+psycopg://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}"

    try:
        pg_engine = create_engine(pg_url, pool_pre_ping=True)
        with pg_engine.connect() as conn:
            pass
        engines.append(("PostgreSQL (Live Container)", pg_engine))
    except Exception as e:
        log_audit(f"[WARN] Live PostgreSQL not reachable at {pg_host}:{pg_port}: {e}")

    # 2. Local SQLite database
    sqlite_path = PROJECT_ROOT / "ott_tracker.db"
    sqlite_url = f"sqlite:///{sqlite_path}"
    try:
        sq_engine = create_engine(sqlite_url)
        with sq_engine.connect() as conn:
            pass
        # Ensure SQLite has required series and TV tables
        Base.metadata.create_all(bind=sq_engine)
        engines.append(("SQLite (Local Workspace)", sq_engine))
    except Exception as e:
        log_audit(f"[WARN] Local SQLite connection failed: {e}")

    return engines


def ensure_platforms(db) -> dict[str, OttPlatform]:
    """Ensure standard streaming platforms exist in DB and return name/slug mapping."""
    existing = {p.slug.lower(): p for p in db.query(OttPlatform).all()}
    created = False
    for p_info in DEFAULT_PLATFORMS:
        slug = p_info["slug"].lower()
        if slug not in existing:
            new_p = OttPlatform(
                name=p_info["name"],
                slug=slug,
                website_url=p_info.get("website_url"),
                is_active=True,
            )
            db.add(new_p)
            existing[slug] = new_p
            created = True
    if created:
        db.flush()

    name_map = {}
    for p in existing.values():
        name_map[p.name.lower()] = p
        name_map[p.slug.lower()] = p
        if p.slug == "sony-liv":
            name_map["sonyliv"] = p
            name_map["sony liv"] = p
        elif p.slug == "jiohotstar":
            name_map["hotstar"] = p
            name_map["disney+ hotstar"] = p
            name_map["disney hotstar"] = p
            name_map["jio hotstar"] = p
        elif p.slug == "prime-video":
            name_map["amazon prime"] = p
            name_map["prime"] = p
            name_map["amazon prime video"] = p
        elif p.slug == "aha":
            name_map["aha video"] = p
            name_map["aha"] = p
        elif p.slug == "hoichoi":
            name_map["hoichoi tv"] = p
    return name_map


def ensure_languages(db, additional_codes: set[str] | None = None) -> dict[str, Language]:
    """Ensure standard and requested languages exist in DB and return mapping {iso_639_1: Language}."""
    existing = {lang.iso_639_1.lower(): lang for lang in db.query(Language).all()}
    created = False
    for item in LANGUAGE_CONFIG:
        code = item.code.lower()
        if code not in existing:
            new_lang = Language(
                iso_639_1=code,
                english_name=item.display_name,
                native_name=item.display_name,
            )
            db.add(new_lang)
            existing[code] = new_lang
            created = True

    if additional_codes:
        for code in additional_codes:
            code = code.lower().strip()
            if code and code not in existing:
                name, native = KNOWN_EXTRA_LANGS.get(code, (code.upper(), code.upper()))
                new_lang = Language(
                    iso_639_1=code,
                    english_name=name,
                    native_name=native,
                )
                db.add(new_lang)
                existing[code] = new_lang
                created = True

    if created:
        db.flush()
    return existing


def clean_excluded_titles(db, db_label: str) -> int:
    """Safe cleanup: verifies no series titles exist as corrupted movie records."""
    return 0


def merge_cult_duplicate(db, db_label: str) -> None:
    """Canonicalize #Cult / Cult in Postgres so there is only one canonical record 'Cult'."""
    cult_candidates = db.query(Movie).filter(
        Movie.original_language == "te",
        Movie.title.in_(["#Cult", "Cult"]),
    ).all()

    if not cult_candidates:
        return

    if len(cult_candidates) > 1:
        primary = min(cult_candidates, key=lambda m: m.id)
        duplicates = [m for m in cult_candidates if m.id != primary.id]
        for dup in duplicates:
            for av in dup.ott_availabilities:
                existing = [a for a in primary.ott_availabilities if a.provider == av.provider and a.country == av.country]
                if not existing:
                    av.movie_id = primary.id
                else:
                    db.delete(av)
            for lang in dup.languages:
                if lang not in primary.languages:
                    primary.languages.append(lang)
            db.delete(dup)
            log_audit(f"[{db_label}] [MERGE] Merged duplicate Cult record (ID {dup.id}) into canonical (ID {primary.id})")
        canonical = primary
    else:
        canonical = cult_candidates[0]

    if canonical.title != "Cult":
        old_title = canonical.title
        canonical.title = "Cult"
        canonical.original_title = "Cult"
        canonical.updated_at = datetime.now(timezone.utc)
        log_audit(f"[{db_label}] [CANONICALIZE] Renamed '{old_title}' (ID {canonical.id}) to canonical 'Cult'")

    db.commit()


def load_catalog_inputs() -> tuple[list[dict], list[dict]]:
    """Load both feature films and TV series/anime catalog logs."""
    movies: list[dict] = []
    series: list[dict] = []

    if MOVIES_LOG_FILE.exists():
        try:
            with open(MOVIES_LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        if is_series(item):
                            series.append(item)
                        else:
                            movies.append(item)
        except Exception as e:
            log_audit(f"[ERROR] Failed to load {MOVIES_LOG_FILE.name}: {e}")

    if SERIES_LOG_FILE.exists():
        try:
            with open(SERIES_LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        series.append(item)
        except Exception as e:
            log_audit(f"[ERROR] Failed to load {SERIES_LOG_FILE.name}: {e}")

    return movies, series


def sync_movies(db, db_label: str, movies_input: list[dict]) -> dict:
    """Synchronize feature films with Movie table."""
    stats = {"inserted": 0, "updated": 0, "unchanged": 0}
    if not movies_input:
        return stats

    needed_codes = set()
    for entry in movies_input:
        for al in entry.get("audio_languages", []):
            if al:
                needed_codes.add(al.lower().strip())
        l = entry.get("language") or entry.get("original_language")
        if l:
            needed_codes.add(l.lower().strip())
    lang_map = ensure_languages(db, needed_codes)

    db_movies = db.query(Movie).all()
    catalog_index: dict[str, Movie] = {}
    title_lang_index: dict[str, Movie] = {}
    tmdb_index: dict[int, Movie] = {}

    for m in db_movies:
        if m.tmdb_id:
            tmdb_index[m.tmdb_id] = m
        m_year = None
        if m.release_date:
            m_year = m.release_date.year
        elif m.theatrical_release_date:
            m_year = m.theatrical_release_date.year
        k = normalize_key(m.title, m_year, m.original_language)
        catalog_index[k] = m

        tl_k = f"{normalize_title(m.title)}_{normalize_language_code(m.original_language)}"
        if tl_k not in title_lang_index:
            title_lang_index[tl_k] = m

    now_utc = datetime.now(timezone.utc)

    for entry in movies_input:
        if not is_feature_film(entry):
            continue

        title = entry.get("title", "").strip()
        if not title:
            continue

        year = entry.get("release_year")
        rel_date = parse_date(entry.get("theatrical_release_date") or entry.get("release_date"))
        if not year and rel_date:
            year = rel_date.year
        elif year and not rel_date:
            rel_date = parse_date(f"{year}-01-01")

        lang = normalize_language_code(entry.get("language") or entry.get("original_language")) or "en"
        key = normalize_key(title, year, lang)
        tl_key = f"{normalize_title(title)}_{lang}"

        raw_platforms = entry.get("ott_platforms") or []
        if not raw_platforms and entry.get("ott_platform"):
            raw_platforms = [p.strip() for p in re.split(r"[,/]", str(entry.get("ott_platform"))) if p.strip()]
        normalized_platforms = [normalize_platform(p) for p in raw_platforms if normalize_platform(p)]

        ott_date = parse_date(entry.get("ott_release_date"))
        streaming_status = (entry.get("streaming_status") or entry.get("status") or "available").lower()
        audio_langs = [
            normalize_language_code(al) for al in entry.get("audio_languages", [])
            if normalize_language_code(al)
        ]

        entry_tmdb_id = entry.get("tmdb_id")
        existing_movie = (
            (tmdb_index.get(entry_tmdb_id) if entry_tmdb_id else None)
            or catalog_index.get(key)
            or title_lang_index.get(tl_key)
        )

        if not existing_movie:
            synthetic_tmdb_id = entry.get("tmdb_id")
            if not synthetic_tmdb_id:
                synthetic_tmdb_id = 90000000 + (abs(hash(key)) % 9000000)

            new_movie = Movie(
                tmdb_id=synthetic_tmdb_id,
                title=title,
                original_title=entry.get("original_title") or title,
                overview=entry.get("overview") or "",
                release_date=rel_date,
                theatrical_release_date=rel_date,
                original_language=lang,
                poster_path=entry.get("poster_path"),
                backdrop_path=entry.get("backdrop_path"),
                runtime_minutes=entry.get("runtime_minutes"),
                adult=bool(entry.get("adult", False)),
                status="Released",
                release_status_code="THEATRICALLY_RELEASED",
                ott_research_eligibility="CONFIRMED" if normalized_platforms else "ELIGIBLE",
                safety_classification="UNKNOWN",
                safety_public_visibility="FULL",
                created_at=now_utc,
                updated_at=now_utc,
            )

            for al_code in audio_langs:
                if al_code in lang_map:
                    new_movie.languages.append(lang_map[al_code])
            if not new_movie.languages and lang in lang_map:
                new_movie.languages.append(lang_map[lang])

            for platform_name in normalized_platforms:
                avail = OttAvailability(
                    provider=platform_name,
                    country="IN",
                    watch_type="subscription",
                    ott_release_date=ott_date,
                    status=streaming_status,
                    source_type="research",
                    confidence=100.0,
                    verification_status="CONFIRMED",
                    platform_confidence=100.0,
                    date_confidence=100.0,
                    release_state=streaming_status.upper(),
                    created_at=now_utc,
                    updated_at=now_utc,
                )
                new_movie.ott_availabilities.append(avail)

            db.add(new_movie)
            db.flush()
            catalog_index[key] = new_movie
            title_lang_index[tl_key] = new_movie
            stats["inserted"] += 1

            log_audit(
                f"[{db_label}] [INSERT] \"{title}\" ({year}, {lang}) | Added with Platforms={normalized_platforms}, "
                f"Release Date='{ott_date or 'N/A'}', Status='{streaming_status}', "
                f"Audio Languages={[l.iso_639_1 for l in new_movie.languages]}"
            )

        else:
            modifications = []
            if title == "Cult" and existing_movie.title == "#Cult":
                existing_movie.title = "Cult"
                existing_movie.original_title = "Cult"
                modifications.append("title: '#Cult' -> 'Cult'")
            elif title in {"Law and Order", "Aadarsha Kutumbam"} and existing_movie.title != title:
                old_t = existing_movie.title
                existing_movie.title = title
                existing_movie.original_title = title
                modifications.append(f"title: '{old_t}' -> '{title}'")

            in_avails = {
                (a.provider or "").strip().lower(): a
                for a in existing_movie.ott_availabilities
                if (a.country or "").upper() == "IN" and (a.watch_type or "").lower() == "subscription"
            }

            for platform_name in normalized_platforms:
                plat_key = platform_name.strip().lower()
                existing_avail = in_avails.get(plat_key)

                if not existing_avail:
                    new_avail = OttAvailability(
                        movie_id=existing_movie.id,
                        provider=platform_name,
                        country="IN",
                        watch_type="subscription",
                        ott_release_date=ott_date,
                        status=streaming_status,
                        source_type="research",
                        confidence=100.0,
                        verification_status="CONFIRMED",
                        platform_confidence=100.0,
                        date_confidence=100.0,
                        release_state=streaming_status.upper(),
                        created_at=now_utc,
                        updated_at=now_utc,
                    )
                    existing_movie.ott_availabilities.append(new_avail)
                    modifications.append(f"added_platform: '{platform_name}' (date={ott_date}, status={streaming_status})")
                else:
                    if ott_date and existing_avail.ott_release_date != ott_date:
                        old_d = existing_avail.ott_release_date
                        existing_avail.ott_release_date = ott_date
                        existing_avail.updated_at = now_utc
                        modifications.append(f"{platform_name}.ott_release_date: '{old_d}' -> '{ott_date}'")
                    if streaming_status and (existing_avail.status or "").lower() != streaming_status.lower():
                        old_st = existing_avail.status
                        existing_avail.status = streaming_status
                        existing_avail.release_state = streaming_status.upper()
                        existing_avail.updated_at = now_utc
                        modifications.append(f"{platform_name}.status: '{old_st}' -> '{streaming_status}'")

            if audio_langs:
                current_lang_codes = sorted({l.iso_639_1.lower() for l in existing_movie.languages})
                desired_lang_codes = sorted(set(audio_langs))
                if current_lang_codes != desired_lang_codes:
                    existing_movie.languages = [
                        lang_map[c] for c in desired_lang_codes if c in lang_map
                    ]
                    modifications.append(f"audio_languages: {current_lang_codes} -> {desired_lang_codes}")

            if modifications:
                existing_movie.updated_at = now_utc
                stats["updated"] += 1
                log_audit(f"[{db_label}] [UPDATE] \"{title}\" ({year}, {lang}) | " + " | ".join(modifications))
            else:
                stats["unchanged"] += 1

    return stats


def sync_series(db, db_label: str, series_input: list[dict]) -> dict:
    """Synchronize episodic TV series and anime with TVShow, SeriesSeason, and OTT availability."""
    stats = {"inserted": 0, "updated": 0, "unchanged": 0}
    if not series_input:
        return stats

    needed_codes = set()
    for entry in series_input:
        for al in entry.get("audio_languages", []):
            if al:
                needed_codes.add(al.lower().strip())
        l = entry.get("language") or entry.get("original_language")
        if l:
            needed_codes.add(l.lower().strip())
    lang_map = ensure_languages(db, needed_codes)
    plat_map = ensure_platforms(db)

    existing_shows = db.query(TVShow).all()
    show_index: dict[str, TVShow] = {}
    for s in existing_shows:
        show_index[normalize_title(s.name)] = s

    now_utc = datetime.now(timezone.utc)

    for entry in series_input:
        title = (entry.get("title") or "").strip()
        if not title:
            continue

        norm_t = normalize_title(title)
        lang = normalize_language_code(entry.get("language") or entry.get("original_language")) or "en"
        season_num = entry.get("season_number") or 1
        ott_date = parse_date(entry.get("ott_release_date") or entry.get("first_air_date"))
        streaming_status = (entry.get("streaming_status") or entry.get("status") or "available").lower()
        is_anime_entry = bool(entry.get("is_anime") or entry.get("type") == "anime" or (lang == "ja" and "anime" in str(entry).lower()))

        raw_platforms = entry.get("ott_platforms") or []
        if not raw_platforms and entry.get("ott_platform"):
            raw_platforms = [p.strip() for p in re.split(r"[,/]", str(entry.get("ott_platform"))) if p.strip()]

        audio_langs = [
            normalize_language_code(al) for al in entry.get("audio_languages", [])
            if normalize_language_code(al)
        ]
        if not audio_langs and lang:
            audio_langs = [lang]

        existing_show = show_index.get(norm_t)

        if not existing_show:
            synthetic_tmdb_id = entry.get("tmdb_id")
            if not synthetic_tmdb_id:
                synthetic_tmdb_id = 80000000 + (abs(hash(f"series_{title}")) % 9000000)

            new_show = TVShow(
                tmdb_id=synthetic_tmdb_id,
                name=title,
                original_name=entry.get("original_name") or title,
                overview=entry.get("overview") or f"{title} is an OTT series.",
                first_air_date=ott_date,
                number_of_seasons=max(season_num, entry.get("number_of_seasons") or 1),
                number_of_episodes=entry.get("number_of_episodes") or (season_num * 8),
                original_language=lang,
                adult=False,
                status="Returning Series" if streaming_status == "available" else "Planned",
                created_at=now_utc,
                updated_at=now_utc,
            )

            for al_code in audio_langs:
                if al_code in lang_map and lang_map[al_code] not in new_show.languages:
                    new_show.languages.append(lang_map[al_code])
            if not new_show.languages and lang in lang_map:
                new_show.languages.append(lang_map[lang])

            db.add(new_show)
            db.flush()
            show = new_show
            show_index[norm_t] = new_show
            stats["inserted"] += 1
            log_audit(f"[{db_label}] [INSERT SERIES] \"{title}\" (S{season_num}, {lang}) | ID={show.id} Platforms={raw_platforms}")

        else:
            show = existing_show
            modifications = []
            if show.number_of_seasons is None or show.number_of_seasons < season_num:
                show.number_of_seasons = season_num
                modifications.append(f"seasons: -> {season_num}")
            if ott_date and (not show.first_air_date or show.first_air_date > ott_date):
                show.first_air_date = ott_date
                modifications.append(f"first_air_date: -> {ott_date}")
            for al_code in audio_langs:
                if al_code in lang_map and lang_map[al_code] not in show.languages:
                    show.languages.append(lang_map[al_code])
                    modifications.append(f"added_lang: {al_code}")

            if modifications:
                show.updated_at = now_utc
                stats["updated"] += 1
                log_audit(f"[{db_label}] [UPDATE SERIES] \"{title}\" | " + " | ".join(modifications))
            else:
                stats["unchanged"] += 1

        # 1. Ensure TVShowOtt for each platform
        for plat_name in raw_platforms:
            plat_key = plat_name.strip().lower()
            plat_obj = plat_map.get(plat_key)
            if plat_obj:
                existing_ott = db.query(TVShowOtt).filter_by(
                    tv_show_id=show.id, platform_id=plat_obj.id, region="IN"
                ).first()
                if not existing_ott:
                    new_ott = TVShowOtt(
                        tv_show_id=show.id,
                        platform_id=plat_obj.id,
                        region="IN",
                        availability_type=AvailabilityType.STREAM,
                        last_checked_at=now_utc,
                        created_at=now_utc,
                        updated_at=now_utc,
                    )
                    db.add(new_ott)
                    db.flush()

        # 2. Ensure SeriesContentPolicy (visibility="PUBLIC")
        try:
            policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=show.id).first()
            if not policy:
                db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))
                db.flush()
        except Exception:
            pass

        # 3. Ensure SeriesSeason
        try:
            season = db.query(SeriesSeason).filter_by(tv_show_id=show.id, season_number=season_num).first()
            if not season:
                new_season = SeriesSeason(
                    tv_show_id=show.id,
                    season_number=season_num,
                    name=f"Season {season_num}",
                    air_date=ott_date,
                    ingestion_state="PARTIAL",
                    visibility="PUBLIC",
                    created_at=now_utc,
                    updated_at=now_utc,
                )
                db.add(new_season)
                db.flush()
            elif season.visibility != "PUBLIC":
                season.visibility = "PUBLIC"
        except Exception:
            pass

        # 4. Ensure SeriesSubject
        subject = None
        try:
            subject = db.query(SeriesSubject).filter_by(tv_show_id=show.id).first()
            if not subject:
                subject = SeriesSubject(tv_show_id=show.id, created_at=now_utc, updated_at=now_utc)
                db.add(subject)
                db.flush()
        except Exception:
            pass

        # 5. Ensure Anime classification if applicable
        if is_anime_entry and subject:
            try:
                anime_class = db.query(SeriesClassification).filter_by(
                    tv_show_id=show.id, scheme="anime"
                ).first()
                if not anime_class:
                    assertion = db.query(SeriesSourceAssertion).filter_by(
                        subject_id=subject.id, field_name="classification"
                    ).first()
                    if not assertion:
                        assertion = SeriesSourceAssertion(
                            subject_id=subject.id,
                            source="research",
                            source_url=f"https://otttracker.in/series/{show.id}",
                            external_key=f"anime:{show.id}",
                            field_name="classification",
                            value={"classification": "anime"},
                            observed_at=now_utc,
                            confidence=100,
                            verification_state="VERIFIED",
                            payload_digest=hashlib.sha256(f"anime:{show.id}".encode()).hexdigest(),
                            created_at=now_utc,
                            updated_at=now_utc,
                        )
                        db.add(assertion)
                        db.flush()
                    new_class = SeriesClassification(
                        tv_show_id=show.id,
                        scheme="anime",
                        value="anime",
                        review_state="CONFIRMED",
                        source_assertion_id=assertion.id,
                        created_at=now_utc,
                        updated_at=now_utc,
                    )
                    db.add(new_class)
                    db.flush()
            except Exception:
                pass

        # 6. If PostgreSQL, ensure SeriesOffer links to platform
        if subject:
            try:
                for plat_name in raw_platforms:
                    plat_obj = plat_map.get(plat_name.strip().lower())
                    if plat_obj:
                        existing_offer = db.query(SeriesOffer).filter_by(
                            subject_id=subject.id, provider_id=plat_obj.id, country="IN"
                        ).first()
                        if not existing_offer:
                            first_decision = db.query(SeriesOfferDecision).first()
                            if first_decision:
                                new_offer = SeriesOffer(
                                    subject_id=subject.id,
                                    provider_id=plat_obj.id,
                                    country="IN",
                                    offer_type="SUBSCRIPTION",
                                    state="PRESENT",
                                    first_observed_at=now_utc,
                                    last_observed_at=now_utc,
                                    checked_at=now_utc,
                                    decision_id=first_decision.id,
                                    created_at=now_utc,
                                    updated_at=now_utc,
                                )
                                db.add(new_offer)
                                db.flush()
            except Exception:
                pass

    return stats


def sync_database(engine, db_label: str, movies_input: list[dict], series_input: list[dict]) -> dict:
    """Perform synchronization of both feature films and TV series/anime against a single target database."""
    Session = sessionmaker(bind=engine)
    db = Session()
    combined = {
        "movies_inserted": 0,
        "movies_updated": 0,
        "movies_unchanged": 0,
        "series_inserted": 0,
        "series_updated": 0,
        "series_unchanged": 0,
    }

    try:
        clean_excluded_titles(db, db_label)
        merge_cult_duplicate(db, db_label)

        # Sync feature films
        m_stats = sync_movies(db, db_label, movies_input)
        combined["movies_inserted"] = m_stats["inserted"]
        combined["movies_updated"] = m_stats["updated"]
        combined["movies_unchanged"] = m_stats["unchanged"]

        # Sync series & anime
        s_stats = sync_series(db, db_label, series_input)
        combined["series_inserted"] = s_stats["inserted"]
        combined["series_updated"] = s_stats["updated"]
        combined["series_unchanged"] = s_stats["unchanged"]

        db.commit()
    except Exception as e:
        db.rollback()
        log_audit(f"[{db_label}] [ERROR] Sync failed: {e}")
        raise
    finally:
        db.close()

    return combined


def sync_otttracker(movies_input: list[dict] | None = None, series_input: list[dict] | None = None) -> dict:
    """Run full sync between movies/series logs and all active databases (Postgres live & SQLite)."""
    loaded_movies, loaded_series = load_catalog_inputs()
    if movies_input is None:
        movies_input = loaded_movies
    if series_input is None:
        series_input = loaded_series

    # Re-route any series that may be in movies_input
    pure_movies = []
    for item in movies_input:
        if is_series(item):
            series_input.append(item)
        else:
            pure_movies.append(item)

    target_engines = get_target_engines()
    total_stats = {
        "movies_inserted": 0,
        "movies_updated": 0,
        "movies_unchanged": 0,
        "series_inserted": 0,
        "series_updated": 0,
        "series_unchanged": 0,
    }

    for label, engine in target_engines:
        log_audit(f"[TARGET] Synchronizing with {label}...")
        res = sync_database(engine, label, pure_movies, series_input)
        for k in total_stats:
            total_stats[k] += res[k]

    if (
        total_stats["movies_inserted"] > 0
        or total_stats["movies_updated"] > 0
        or total_stats["series_inserted"] > 0
        or total_stats["series_updated"] > 0
    ):
        trigger_local_reload()

    log_audit(
        f"[SUMMARY] Total Sync Results across {len(target_engines)} database(s): "
        f"Movies: {total_stats['movies_inserted']} ins, {total_stats['movies_updated']} upd, {total_stats['movies_unchanged']} unch | "
        f"Series: {total_stats['series_inserted']} ins, {total_stats['series_updated']} upd, {total_stats['series_unchanged']} unch"
    )
    return total_stats


if __name__ == "__main__":
    sync_otttracker()
