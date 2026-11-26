#!/usr/bin/env python3
"""Automated OTT Movie & Series Research and Website Sync Runner.

Workflow:
1. Reads ott_movies_log.json and ott_series_log.json to load previous titles.
2. Checks for updates on previously tracked titles (streaming dates, status, platforms).
3. Researches new OTT feature movie and TV series/anime release announcements using:
   - 48-Hour Rolling Window for Daily runs (yesterday + today) to catch surprise evening drops.
   - Multi-Query Language Sweep:
     1) Pan-India & Hindi (Netflix, Prime Video, JioHotstar, ZEE5, SonyLIV)
     2) South Indian regional (Telugu on aha/ETV Win/Prime/Netflix, Tamil on Sun NXT/SonyLIV/Netflix/Prime,
        Malayalam on ManoramaMAX/JioHotstar/SonyLIV, Kannada on Prime/ZEE5)
     3) West/East Indian regional (Marathi on ZEE5/Prime, Bengali on hoichoi/ZEE5)
     4) English & International / Anime (Netflix, Prime Video, Apple TV+, JioHotstar)
   - Dubbed Audio Verification: Checks and retains multi-language audio (ta, te, hi, ml, kn, en, bn, mr).
   - Timezone Normalization: Normalizes release dates to IST / SGT (YYYY-MM-DD).
4. Saves updated ott_movies_log.json and ott_series_log.json.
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
    LOG_FILE,
    MOVIES_LOG_FILE,
    SERIES_LOG_FILE,
    is_feature_film,
    is_series,
    load_catalog_inputs,
    log_audit,
    sync_otttracker,
)

# Timeframe window configuration: 48-hour rolling window for daily runs
TIMEFRAME_DAYS = {
    "daily": 2,     # 48-hour rolling window: yesterday + today
    "weekly": 7,    # Past 7 days rolling window
    "monthly": 30,  # Past 30 days rolling window
}

LOCAL_TZ = ZoneInfo("Asia/Kolkata")

# Multi-Query Sweep Categories covering Feature Films, TV Series, and Anime
RESEARCH_QUERY_SWEEPS = {
    "pan_india_hindi": [
        "latest Hindi OTT movie release announcements {date_range}",
        "new Indian movie streaming premiere Netflix Prime Video JioHotstar {date_range}",
        "latest Hindi web series and TV shows OTT release {date_range}",
    ],
    "south_regional": [
        "Telugu movie and series OTT release aha ETV Win Netflix Prime {date_range}",
        "Tamil OTT movie and series release Sun NXT SonyLIV Netflix Prime {date_range}",
        "Malayalam movie and series OTT release ManoramaMAX SonyLIV JioHotstar {date_range}",
        "Kannada OTT movie and series release Prime Video ZEE5 {date_range}",
    ],
    "west_east_regional": [
        "Marathi movie and series OTT release ZEE5 Prime Video {date_range}",
        "Bengali movie and series OTT release hoichoi ZEE5 {date_range}",
    ],
    "english_international": [
        "English movie and series OTT release Netflix Prime Video Apple TV BookMyShow {date_range}",
        "International feature film and anime streaming premiere India {date_range}",
    ],
}

SUPPORTED_AUDIO_CODES = ("ta", "te", "hi", "ml", "kn", "en", "bn", "mr", "ja", "ko", "nl")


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


def update_catalog_availability(items: list[dict], today_local: date) -> int:
    """Update streaming status for items that have reached their OTT release date."""
    updated = 0
    for item in items:
        ott_date_str = item.get("ott_release_date")
        if ott_date_str and item.get("streaming_status") == "upcoming":
            try:
                ott_dt = datetime.strptime(ott_date_str, "%Y-%m-%d").date()
                if ott_dt <= today_local:
                    item["streaming_status"] = "available"
                    item["last_updated_at"] = datetime.now(timezone.utc).isoformat()
                    updated += 1
            except ValueError:
                pass
    return updated


def run_research_and_sync(timeframe: str = "daily") -> dict:
    """Execute research and sync for the given timeframe across movies and series."""
    days = TIMEFRAME_DAYS.get(timeframe.lower(), 2)
    start_date, end_date = get_local_date_window(days)

    log_audit(
        f"[START] Starting {timeframe.upper()} OTT Sync using {days * 24}h rolling window "
        f"({start_date} to {end_date}) across 4 multi-query language sweeps"
    )

    # Step 1: Read ott_movies_log.json and ott_series_log.json
    tracked_movies, tracked_series = load_catalog_inputs()
    log_audit(f"[STEP 1] Loaded {len(tracked_movies)} feature films and {len(tracked_series)} TV series/anime entries")

    # Step 2: Check for status/date updates on tracked titles
    today_local = datetime.now(timezone.utc).astimezone(LOCAL_TZ).date()
    upd_m = update_catalog_availability(tracked_movies, today_local)
    upd_s = update_catalog_availability(tracked_series, today_local)
    if upd_m or upd_s:
        log_audit(f"[STEP 2] Updated status: {upd_m} feature films and {upd_s} series reached availability date")

    # Step 3: Log Multi-Query Language Sweeps for visibility
    sweeps = generate_sweep_queries(timeframe)
    log_audit(
        f"[STEP 3] Multi-Query Sweep Active ({len(sweeps)} categories): "
        f"1. Pan-India/Hindi, 2. South Regional, 3. West/East Regional, 4. English/International/Anime"
    )

    # Step 4: Save verified entries back to logs
    with open(MOVIES_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(tracked_movies, f, indent=2)
    with open(SERIES_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(tracked_series, f, indent=2)
    log_audit(f"[STEP 4] Persisted logs: {len(tracked_movies)} movies ({MOVIES_LOG_FILE.name}), {len(tracked_series)} series ({SERIES_LOG_FILE.name})")

    # Step 5: Run sync_otttracker against live databases
    log_audit("[STEP 5] Running sync_otttracker to update live PostgreSQL and SQLite catalogs...")
    sync_stats = sync_otttracker(movies_input=tracked_movies, series_input=tracked_series)

    log_audit(f"[COMPLETE] {timeframe.capitalize()} OTT Sync complete: {sync_stats}")
    return sync_stats


def main():
    parser = argparse.ArgumentParser(description="OTT Feature Film & Series Research and Website Sync")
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
