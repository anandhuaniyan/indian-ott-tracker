#!/usr/bin/env python3
"""Sync OTTTracker catalog with ott_movies_log.json.

Matches tracked feature films against OTTTracker's database using normalized keys:
(lowercase title + release year + language).
Inserts missing feature films and updates outdated OTT platform, release date,
streaming status, or audio languages, logging all modifications to sync_audit.log.

Targets the live PostgreSQL database (indian_ott_postgres on port 5433)
and synchronizes the local SQLite database (ott_tracker.db) simultaneously.
Strictly filters out episodic TV shows and web series (feature films only).
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config.settings import settings
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.models.language import Language
from app.models.movie_metadata import AlternativeTitle
from app.services.languages import LANGUAGE_CONFIG, normalize_language_code
from app.services.ott_providers import normalize_platform

LOG_FILE = PROJECT_ROOT / "ott_movies_log.json"
AUDIT_LOG = PROJECT_ROOT / "sync_audit.log"
RELOAD_MARKER = PROJECT_ROOT / "data" / ".last_synced"

# Blacklist of disallowed web series / TV shows
EXCLUDED_TITLES = {
    "teen tigada",
    "mr & mrs office",
    "mr and mrs office",
    "campus diaries",
    "manglik",
    "pushpaka vimanam",
    "student of the year: after dark",
    "student of the year after dark",
    "the altruists",
}


def is_feature_film(entry: dict) -> bool:
    """Enforce strict filter for feature films, excluding web series and TV shows."""
    title = (entry.get("title") or "").strip().lower()
    for excl in EXCLUDED_TITLES:
        if excl in title:
            return False

    content_type = (
        entry.get("type")
        or entry.get("content_type")
        or entry.get("media_type")
        or ""
    ).lower()
    if content_type in {"series", "tv", "tv_show", "web_series", "mini_series", "show", "reality_show", "docuseries"}:
        return False

    # Check TMDB endpoint / media type indicators
    if entry.get("tmdb_type") in {"tv", "tv_show", "series"} or entry.get("is_tv") is True:
        return False

    # Episode or season count checks
    if (entry.get("episode_count") or 0) > 1 or (entry.get("number_of_episodes") or 0) > 1:
        return False
    if (entry.get("seasons") or 0) > 0 or (entry.get("number_of_seasons") or 0) > 0:
        return False

    # Title & overview regex for episodic indicators
    overview = (entry.get("overview") or "").lower()
    if re.search(r"\b(season\s*\d+|s\d+\b|web\s*series|mini\s*series|tv\s*series|episodes?|docuseries)\b", title):
        return False
    if re.search(r"\b(web\s*series|mini\s*series|tv\s*series|original\s*series|season\s*\d+)\b", overview):
        return False

    return True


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


def get_target_engines():
    """Discover active databases: live Postgres container and local SQLite."""
    engines = []

    # 1. Live Postgres Container (exposed on host port 5433)
    pg_user = os.environ.get("POSTGRES_USER", "ott_user")
    pg_pass = os.environ.get("POSTGRES_PASSWORD", "JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD")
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
        engines.append(("SQLite (Local Workspace)", sq_engine))
    except Exception as e:
        log_audit(f"[WARN] Local SQLite connection failed: {e}")

    return engines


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
}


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


def log_audit(message: str) -> None:
    """Append entry to sync_audit.log and print to stdout."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    formatted = f"[{timestamp}] {message}"
    print(formatted)
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(formatted + "\n")


def trigger_local_reload() -> None:
    """Trigger local build/reload step."""
    RELOAD_MARKER.parent.mkdir(parents=True, exist_ok=True)
    with open(RELOAD_MARKER, "w", encoding="utf-8") as f:
        f.write(f"synced_at={datetime.now(timezone.utc).isoformat()}\n")
    log_audit("[TRIGGER] Local site reload triggered (updated data/.last_synced)")


def load_movies_log() -> list[dict]:
    """Load or create ott_movies_log.json, enforcing feature film filtering."""
    if not LOG_FILE.exists():
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)
        log_audit("[INIT] Created empty ott_movies_log.json")
        return []
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                filtered = [m for m in data if is_feature_film(m)]
                if len(filtered) != len(data):
                    with open(LOG_FILE, "w", encoding="utf-8") as fw:
                        json.dump(filtered, fw, indent=2)
                    log_audit(f"[CLEAN] Filtered out {len(data) - len(filtered)} non-feature entries from {LOG_FILE.name}")
                return filtered
            return []
    except Exception as e:
        log_audit(f"[ERROR] Failed to read {LOG_FILE}: {e}")
        return []


def clean_excluded_titles(db, db_label: str) -> int:
    """Remove any blacklisted series from movies, ott_availability, and movie_languages."""
    from sqlalchemy import text
    deleted_count = 0
    for title in EXCLUDED_TITLES:
        matches = db.query(Movie).filter(Movie.title.ilike(f"%{title}%")).all()
        for m in matches:
            # Delete any restrictive tables first
            try:
                db.execute(text("DELETE FROM content_safety_audits WHERE movie_id = :id"), {"id": m.id})
                db.execute(text("DELETE FROM movie_languages WHERE movie_id = :id"), {"id": m.id})
                db.execute(text("DELETE FROM movie_genres WHERE movie_id = :id"), {"id": m.id})
                db.execute(text("DELETE FROM ott_availability WHERE movie_id = :id"), {"id": m.id})
            except Exception:
                pass
            m.languages.clear()
            m.genres.clear()
            db.delete(m)
            deleted_count += 1
            log_audit(f"[{db_label}] [PURGE] Removed excluded non-feature entry: \"{m.title}\" (ID {m.id})")
    if deleted_count > 0:
        db.commit()
    return deleted_count


def merge_cult_duplicate(db, db_label: str) -> None:
    """Canonicalize #Cult / Cult in Postgres so there is only one canonical record 'Cult'."""
    cult_candidates = db.query(Movie).filter(
        Movie.original_language == "te",
        Movie.title.in_(["#Cult", "Cult"])
    ).all()

    if not cult_candidates:
        return

    # If both exist or if only #Cult exists, canonicalize to a single Movie with title 'Cult'
    if len(cult_candidates) > 1:
        # Keep the one with official TMDB ID or smallest ID
        primary = min(cult_candidates, key=lambda m: m.id)
        duplicates = [m for m in cult_candidates if m.id != primary.id]
        for dup in duplicates:
            # Transfer availabilities
            for av in dup.ott_availabilities:
                existing = [a for a in primary.ott_availabilities if a.provider == av.provider and a.country == av.country]
                if not existing:
                    av.movie_id = primary.id
                else:
                    db.delete(av)
            # Transfer languages
            for lang in dup.languages:
                if lang not in primary.languages:
                    primary.languages.append(lang)
            db.delete(dup)
            log_audit(f"[{db_label}] [MERGE] Merged duplicate Cult record (ID {dup.id}) into canonical (ID {primary.id})")
        canonical = primary
    else:
        canonical = cult_candidates[0]

    # Ensure canonical title is 'Cult'
    if canonical.title != "Cult":
        old_title = canonical.title
        canonical.title = "Cult"
        canonical.original_title = "Cult"
        canonical.updated_at = datetime.now(timezone.utc)
        log_audit(f"[{db_label}] [CANONICALIZE] Renamed '{old_title}' (ID {canonical.id}) to canonical 'Cult'")

    db.commit()


def sync_database(engine, db_label: str, movies_input: list[dict]) -> dict:
    """Perform synchronization against a single target database."""
    Session = sessionmaker(bind=engine)
    db = Session()
    stats = {"inserted": 0, "updated": 0, "unchanged": 0}

    try:
        clean_excluded_titles(db, db_label)
        merge_cult_duplicate(db, db_label)
        needed_codes = set()
        for entry in movies_input:
            for al in entry.get("audio_languages", []):
                if al:
                    needed_codes.add(al.lower().strip())
            l = entry.get("language") or entry.get("original_language")
            if l:
                needed_codes.add(l.lower().strip())
        lang_map = ensure_languages(db, needed_codes)

        # Index existing movies by normalized key: title_year_lang, title_lang, and tmdb_id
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

            # Fallback index without year (title_lang)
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

            # Platform(s) extraction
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
                # INSERT missing feature film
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

                # Audio languages
                for al_code in audio_langs:
                    if al_code in lang_map:
                        new_movie.languages.append(lang_map[al_code])
                if not new_movie.languages and lang in lang_map:
                    new_movie.languages.append(lang_map[lang])

                # OTT Availabilities for each platform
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
                # CHECK AND UPDATE existing movie
                modifications = []

                # Ensure canonical title matches (e.g. Cult, Law and Order, Aadarsha Kutumbam)
                if title == "Cult" and existing_movie.title == "#Cult":
                    existing_movie.title = "Cult"
                    existing_movie.original_title = "Cult"
                    modifications.append("title: '#Cult' -> 'Cult'")
                elif title in {"Law and Order", "Aadarsha Kutumbam"} and existing_movie.title != title:
                    old_t = existing_movie.title
                    existing_movie.title = title
                    existing_movie.original_title = title
                    modifications.append(f"title: '{old_t}' -> '{title}'")

                # Manage OTT availabilities across all specified platforms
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
                        # Check date
                        if ott_date and existing_avail.ott_release_date != ott_date:
                            old_d = existing_avail.ott_release_date
                            existing_avail.ott_release_date = ott_date
                            existing_avail.updated_at = now_utc
                            modifications.append(f"{platform_name}.ott_release_date: '{old_d}' -> '{ott_date}'")
                        # Check status
                        if streaming_status and (existing_avail.status or "").lower() != streaming_status.lower():
                            old_st = existing_avail.status
                            existing_avail.status = streaming_status
                            existing_avail.release_state = streaming_status.upper()
                            existing_avail.updated_at = now_utc
                            modifications.append(f"{platform_name}.status: '{old_st}' -> '{streaming_status}'")

                # Audio Languages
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

        db.commit()
    except Exception as e:
        db.rollback()
        log_audit(f"[{db_label}] [ERROR] Sync failed: {e}")
        raise
    finally:
        db.close()

    return stats


def sync_otttracker(movies_input: list[dict] | None = None) -> dict:
    """Run full sync between movies log and all active databases (Postgres live & SQLite)."""
    if movies_input is None:
        movies_input = load_movies_log()

    target_engines = get_target_engines()
    combined_stats = {"inserted": 0, "updated": 0, "unchanged": 0}

    for label, engine in target_engines:
        log_audit(f"[TARGET] Synchronizing with {label}...")
        res = sync_database(engine, label, movies_input)
        combined_stats["inserted"] += res["inserted"]
        combined_stats["updated"] += res["updated"]
        combined_stats["unchanged"] += res["unchanged"]

    if combined_stats["inserted"] > 0 or combined_stats["updated"] > 0:
        trigger_local_reload()

    log_audit(
        f"[SUMMARY] Total Sync Results across {len(target_engines)} database(s): "
        f"{combined_stats['inserted']} inserted, {combined_stats['updated']} updated, "
        f"{combined_stats['unchanged']} unchanged."
    )
    return combined_stats


if __name__ == "__main__":
    sync_otttracker()
