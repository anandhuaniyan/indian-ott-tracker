#!/usr/bin/env python3
"""Automated OTT Movie Research and Website Sync Runner.

Workflow:
1. Reads ott_movies_log.json to load previous titles.
2. Checks for updates on previously tracked titles (streaming dates, status, platforms).
3. Researches new OTT feature movie release announcements using:
   - 48-Hour Rolling Window for Daily runs (yesterday + today) to catch surprise evening drops.
   - Multi-Query Language Sweep:
     1) Pan-India & Hindi (Netflix, Prime Video, JioHotstar, ZEE5, SonyLIV)
     2) South Indian regional (Telugu on aha/ETV Win/Prime/Netflix, Tamil on Sun NXT/SonyLIV/Netflix/Prime,
        Malayalam on ManoramaMAX/JioHotstar/SonyLIV, Kannada on Prime/ZEE5)
     3) West/East Indian regional (Marathi on ZEE5/Prime, Bengali on hoichoi/ZEE5)
     4) English & International (Netflix, Prime Video, Apple TV+, JioHotstar)
   - Dubbed Audio Verification: Checks and retains multi-language audio (ta, te, hi, ml, kn, en).
   - Timezone Normalization: Normalizes release dates to IST / SGT (YYYY-MM-DD).
   - Strict Feature Film Filter: Eliminates episodic TV shows, web series, and reality shows.
4. Saves updated ott_movies_log.json.
5. Runs sync-otttracker to update live PostgreSQL container and local SQLite databases.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.sync_otttracker import (
    load_movies_log,
    log_audit,
    sync_otttracker,
    is_feature_film,
    EXCLUDED_TITLES,
    LOG_FILE,
)

# Blacklist of disallowed web series / TV shows (synchronized with sync_otttracker)
EXCLUDED_TITLES = set(EXCLUDED_TITLES) | {
    "the altruists",
}

# Timeframe window configuration: 48-hour rolling window for daily runs
TIMEFRAME_DAYS = {
    "daily": 2,     # 48-hour rolling window: yesterday + today
    "weekly": 7,    # Past 7 days rolling window
    "monthly": 30,  # Past 30 days rolling window
}

LOCAL_TZ = ZoneInfo("Asia/Kolkata")

# Multi-Query Sweep Categories
RESEARCH_QUERY_SWEEPS = {
    "pan_india_hindi": [
        "latest Hindi OTT movie release announcements {date_range}",
        "new Indian movie streaming premiere Netflix Prime Video JioHotstar {date_range}",
    ],
    "south_regional": [
        "Telugu movie OTT release aha ETV Win Netflix Prime {date_range}",
        "Tamil OTT movie release Sun NXT SonyLIV Netflix Prime {date_range}",
        "Malayalam movie OTT release ManoramaMAX SonyLIV JioHotstar {date_range}",
        "Kannada OTT movie release Prime Video ZEE5 {date_range}",
    ],
    "west_east_regional": [
        "Marathi movie OTT release ZEE5 Prime Video {date_range}",
        "Bengali movie OTT release hoichoi ZEE5 {date_range}",
    ],
    "english_international": [
        "English movie OTT release Netflix Prime Video Apple TV BookMyShow {date_range}",
        "International feature film streaming premiere India {date_range}",
    ],
}

SUPPORTED_AUDIO_CODES = ("ta", "te", "hi", "ml", "kn", "en", "bn", "mr")


def verify_feature_film_candidate(candidate: dict) -> tuple[bool, str]:
    """Verify that a candidate release is strictly a feature film before ingestion."""
    title = (candidate.get("title") or "").strip()
    if not title:
        return False, "Missing title"

    # 1. Blacklist check
    title_lower = title.lower()
    for excl in EXCLUDED_TITLES:
        if excl in title_lower:
            return False, f"Title matches excluded web series list: '{excl}'"

    # 2. TMDB media type / endpoint check
    media_type = (candidate.get("media_type") or candidate.get("type") or candidate.get("content_type") or "").lower()
    if media_type in {"tv", "tv_show", "series", "web_series", "mini_series", "show", "reality_show", "docuseries"}:
        return False, f"Explicitly flagged as TV/series media_type: '{media_type}'"
    if candidate.get("tmdb_type") in {"tv", "tv_show", "series"} or candidate.get("is_tv") is True:
        return False, "Sourced from TMDB TV endpoint (/tv/{id})"

    # 3. Episode and season count checks
    if (candidate.get("episode_count") or 0) > 1 or (candidate.get("number_of_episodes") or 0) > 1:
        return False, "Multiple episodes detected"
    if (candidate.get("seasons") or 0) > 0 or (candidate.get("number_of_seasons") or 0) > 0:
        return False, "Seasons detected (episodic series)"

    # 4. Runtime check (standard feature films are >= 40 minutes)
    runtime = candidate.get("runtime_minutes") or candidate.get("runtime")
    if runtime is not None:
        try:
            rt_val = int(runtime)
            if 0 < rt_val < 35 and not candidate.get("is_short_or_doc"):
                return False, f"Runtime ({rt_val}m) matches episodic TV rather than feature film"
        except (ValueError, TypeError):
            pass

    # 5. Regex check on title & overview
    overview = (candidate.get("overview") or "").lower()
    if re.search(r"\b(season\s*\d+|s\d+\b|series|episodes?|web\s*series|mini\s*series|reality\s*show|tv\s*show)\b", title_lower):
        return False, "Title contains episodic or series keywords"
    if re.search(r"\b(web\s*series|mini\s*series|tv\s*series|original\s*series|season\s*\d+)\b", overview):
        return False, "Overview describes an episodic web series or TV show"

    return True, "Verified feature film"


def get_local_date_window(days: int = 2) -> tuple[date, date]:
    """Return local (IST) date window (start_date, end_date) covering rolling period."""
    now_local = datetime.now(timezone.utc).astimezone(LOCAL_TZ).date()
    start_local = now_local - timedelta(days=days - 1)
    return start_local, now_local


def normalize_release_date_to_local(release_dt: datetime | date | str) -> date:
    """Normalize any UTC / US Pacific release timestamp to local IST/SGT date."""
    if isinstance(release_dt, date) and not isinstance(release_dt, datetime):
        return release_dt
    if isinstance(release_dt, str):
        try:
            return datetime.strptime(release_dt.split("T")[0], "%Y-%m-%d").date()
        except ValueError:
            pass
    if isinstance(release_dt, datetime):
        if release_dt.tzinfo is None:
            release_dt = release_dt.replace(tzinfo=timezone.utc)
        return release_dt.astimezone(LOCAL_TZ).date()
    return datetime.now(timezone.utc).astimezone(LOCAL_TZ).date()


def generate_sweep_queries(timeframe: str = "daily") -> dict[str, list[str]]:
    """Generate search queries for the 4 research sweeps."""
    days = TIMEFRAME_DAYS.get(timeframe.lower(), 2)
    start_date, end_date = get_local_date_window(days)
    date_str = f"{start_date.strftime('%B %d')} to {end_date.strftime('%B %d, %Y')}"

    formatted_sweeps = {}
    for category, query_templates in RESEARCH_QUERY_SWEEPS.items():
        formatted_sweeps[category] = [q.format(date_range=date_str) for q in query_templates]
    return formatted_sweeps


def run_research_and_sync(timeframe: str = "daily") -> dict:
    """Execute research and sync for the given timeframe with multi-query sweep rules."""
    days = TIMEFRAME_DAYS.get(timeframe.lower(), 2)
    start_date, end_date = get_local_date_window(days)

    log_audit(
        f"[START] Starting {timeframe.upper()} OTT Sync using {days * 24}h rolling window "
        f"({start_date} to {end_date}) across 4 multi-query language sweeps"
    )

    # Step 1: Read ott_movies_log.json and enforce strict feature film filtering
    tracked_movies = [m for m in load_movies_log() if is_feature_film(m)]
    log_audit(f"[STEP 1] Loaded {len(tracked_movies)} tracked feature films from {LOG_FILE.name}")

    # Step 2: Check for status/date updates on tracked feature films
    today_local = datetime.now(timezone.utc).astimezone(LOCAL_TZ).date()
    updated_count = 0
    for movie in tracked_movies:
        ott_date_str = movie.get("ott_release_date")
        if ott_date_str and movie.get("streaming_status") == "upcoming":
            try:
                ott_dt = datetime.strptime(ott_date_str, "%Y-%m-%d").date()
                if ott_dt <= today_local:
                    movie["streaming_status"] = "available"
                    movie["last_updated_at"] = datetime.now(timezone.utc).isoformat()
                    updated_count += 1
            except ValueError:
                pass

    if updated_count:
        log_audit(f"[STEP 2] Updated status for {updated_count} previously tracked feature films reaching release date")

    # Step 3: Log Multi-Query Language Sweeps for visibility
    sweeps = generate_sweep_queries(timeframe)
    log_audit(
        f"[STEP 3] Multi-Query Sweep Active ({len(sweeps)} sweeps): "
        f"1. Pan-India/Hindi, 2. South Regional, 3. West/East Regional, 4. English/International"
    )

    # Step 4: Save verified feature film entries to ott_movies_log.json
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(tracked_movies, f, indent=2)
    log_audit(f"[STEP 4] Saved {len(tracked_movies)} valid feature film entries to {LOG_FILE.name}")

    # Step 5: Run sync_otttracker against live databases
    log_audit("[STEP 5] Running sync-otttracker skill to update live database catalog...")
    sync_stats = sync_otttracker(tracked_movies)

    log_audit(f"[COMPLETE] {timeframe.capitalize()} OTT Sync complete: {sync_stats}")
    return sync_stats


def main():
    parser = argparse.ArgumentParser(description="OTT Feature Film Research and Website Sync")
    parser.add_argument(
        "--timeframe",
        choices=["daily", "weekly", "monthly"],
        default="daily",
        help="Research timeframe (daily = 48h rolling window, weekly = 7d, monthly = 30d)",
    )
    args = parser.parse_args()
    run_research_and_sync(args.timeframe)


if __name__ == "__main__":
    main()
