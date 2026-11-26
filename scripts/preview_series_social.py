"""Preview and verify series social publishing payloads (Pinterest & Instagram).

Runs completely offline/dry-run without requiring live OAuth tokens or external network calls.
"""

from __future__ import annotations

import argparse
import json
import sys

from app.database.connection import SessionLocal
from app.services.series_social import (
    ensure_series_social_tables,
    generate_series_social_previews,
    get_shared_daily_social_allowance,
)


def main():
    parser = argparse.ArgumentParser(description="Preview TV Series Social Publishing")
    parser.add_argument(
        "--platform",
        choices=["pinterest", "instagram", "all"],
        default="all",
        help="Target social platform (default: all)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Number of series candidates to preview per platform (default: 5)",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="Persist preview records in series_social_posts table with status=PREVIEW",
    )
    args = parser.parse_args()

    db = SessionLocal()
    try:
        ensure_series_social_tables(db)
        print("=================================================================")
        print("           OTTTRACKER SERIES SOCIAL PUBLISHING PREVIEW           ")
        print("=================================================================")

        previews = generate_series_social_previews(
            db,
            platform=args.platform,
            limit=args.limit,
            save_db=args.save,
        )

        for plat_name, pdata in previews["platforms"].items():
            allowance = pdata["daily_allowance"]
            print(f"\n[{plat_name.upper()}] Daily Posting Cap Status:")
            print(f"  Daily Limit              : {allowance['daily_cap']}")
            print(f"  Movies Published Today   : {allowance['movie_published_today']}")
            print(f"  Series Published Today   : {allowance['series_published_today']}")
            print(f"  Total Published Today    : {allowance['total_published_today']}")
            print(f"  Remaining Daily Allowance: {allowance['remaining_allowance']}")
            print(f"  Candidate Series Found   : {pdata['candidate_count']}")
            if args.save:
                print(f"  Saved to DB as PREVIEW   : {pdata['saved_records']}")

            print(f"\n--- {plat_name.upper()} Sample Post Previews ---")
            for idx, c in enumerate(pdata["candidates"], 1):
                anime_label = " [ANIME]" if c["is_anime"] else ""
                print(f"\n  #{idx}. {c['name']}{anime_label} ({c['language_name']})")
                print(f"      Streaming On : {c['ott_platform']}")
                print(f"      Canonical URL: {c['canonical_url']}")
                print(f"      Poster URL   : {c['poster_url']}")
                if plat_name == "pinterest":
                    print(f"      Pin Title    : {c['pin_title']}")
                    print(f"      Pin Board    : {c['board_name']}")
                    print(f"      Description  : {c['pin_description']}")
                else:
                    print("      Instagram Caption:")
                    indented_caption = "\n".join("        " + line for line in c["caption"].splitlines())
                    print(indented_caption)

        print("\n=================================================================")
        print("                   PREVIEW RUN COMPLETED CLEANLY                 ")
        print("=================================================================")
    finally:
        db.close()


if __name__ == "__main__":
    main()
