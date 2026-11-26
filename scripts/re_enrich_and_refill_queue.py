"""Re-enrich unposted movies and refill the queue with high-fidelity Gemini metadata and posters."""

import json
import logging
import os
import sqlite3
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Ensure repo root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from app.mock_pinterest.config import DEFAULT_CONFIG, MockPinterestConfig
from app.mock_pinterest.gemini_creative import GeminiCreativeDirector
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    VerifiedMovieMetadata,
    fetch_new_movies_from_site,
    parse_public_movie_payload,
)
from app.mock_pinterest.models import MockPin, PinStatus, PinType
from app.mock_pinterest.storage import MockPinterestStorage

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("re_enrich")

def main():
    config = MockPinterestConfig()
    storage = MockPinterestStorage(config.db_path)
    adapter = ReadOnlyMetadataAdapter()
    director = GeminiCreativeDirector(config=config)

    conn = storage.get_connection()
    c = conn.cursor()

    # 1. Forensic Cleanup: Identify mock-published pins (pnt_...) that were never posted live
    c.execute("SELECT pin_id, movie_id, movie_title FROM pins WHERE pinterest_pin_id LIKE 'pnt_%'")
    mock_pins = c.fetchall()
    mock_movie_ids = [r["movie_id"] for r in mock_pins]
    logger.info("Found %d mock-published pins to reset and re-enrich: %s", len(mock_movie_ids), mock_movie_ids)

    # Remove mock publication history
    c.execute("DELETE FROM publication_history WHERE pinterest_pin_id LIKE 'pnt_%'")
    # Delete mock duplicate keys
    for r in mock_pins:
        c.execute("DELETE FROM duplicate_keys WHERE pin_id=?", (r["pin_id"],))
    # Delete the mock pin records from pins so they can be re-created fresh
    c.execute("DELETE FROM pins WHERE pinterest_pin_id LIKE 'pnt_%'")
    conn.commit()

    logger.info("Cleared mock published records. Live published pins remaining: %d", storage.count_by_status(PinStatus.PUBLISHED))

    # 2. Re-enrich the 6 reset movies with full detail API
    re_enriched_pins: list[MockPin] = []
    for mid in mock_movie_ids:
        detail_url = f"https://otttracker.in/api/v1/movies/{mid}/detail"
        canon_url = f"https://otttracker.in/movies/{mid}"
        try:
            req = urllib.request.Request(detail_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            
            raw_payload = parse_public_movie_payload(data, canon_url, fallback_id=mid)
            if not raw_payload:
                logger.warning("Failed to parse raw payload for movie %d", mid)
                continue

            val_res = adapter.validate_movie(raw_payload)
            if not val_res.is_valid or not val_res.record:
                logger.warning("Movie %d validation rejected: %s", mid, val_res.reasons)
                continue

            rec = val_res.record
            pin_type = rec.determine_pin_type()

            # Generate Gemini creative brief
            brief = director.generate_creative_brief(rec, pin_type)

            # Synthesize 1000 x 1500 promotional poster
            img_path, w, h, _ = director.synthesize_promotional_poster(
                movie=rec,
                pin_type=pin_type,
                brief=brief,
            )

            pin = MockPin(
                pin_id=f"pin_{rec.movie_id}_{int(time.time())}_{len(re_enriched_pins)}",
                movie_id=rec.movie_id,
                movie_title=rec.official_title,
                pin_type=pin_type,
                template=pin_type.value,
                platform=rec.streaming_platform,
                pin_title=brief.pin_title,
                pin_description=brief.pin_description,
                destination_url=rec.destination_url,
                image_path=img_path,
                image_width=w,
                image_height=h,
                status=PinStatus.READY,
            )
            storage.save_pin(pin)
            storage.register_duplicate(pin)
            re_enriched_pins.append(pin)
            logger.info("Successfully re-enriched and saved READY pin: Movie %d ('%s') on %s", rec.movie_id, rec.official_title, rec.streaming_platform)
        except Exception as exc:
            logger.error("Error re-enriching movie %d: %s", mid, exc)

    logger.info("Re-enriched %d pins into READY state.", len(re_enriched_pins))

    # 3. Discover additional unposted movies from site until READY >= 12
    current_ready = storage.count_by_status(PinStatus.READY)
    logger.info("Current READY count: %d. Discovering additional candidates...", current_ready)
    
    needed_additional = max(12 - current_ready, 6)
    discovered = fetch_new_movies_from_site(storage=storage, limit=needed_additional * 2, adapter=adapter)
    logger.info("Discovered %d new unposted movies from site.", len(discovered))

    added_count = 0
    for rec in discovered:
        if storage.count_by_status(PinStatus.READY) >= 12:
            break
        
        pin_type = rec.determine_pin_type()
        if storage.is_duplicate(rec.movie_id, pin_type, rec.streaming_platform, rec.destination_url):
            continue

        try:
            brief = director.generate_creative_brief(rec, pin_type)
            img_path, w, h, _ = director.synthesize_promotional_poster(
                movie=rec,
                pin_type=pin_type,
                brief=brief,
            )
            pin = MockPin(
                pin_id=f"pin_{rec.movie_id}_{int(time.time())}_{added_count}",
                movie_id=rec.movie_id,
                movie_title=rec.official_title,
                pin_type=pin_type,
                template=pin_type.value,
                platform=rec.streaming_platform,
                pin_title=brief.pin_title,
                pin_description=brief.pin_description,
                destination_url=rec.destination_url,
                image_path=img_path,
                image_width=w,
                image_height=h,
                status=PinStatus.READY,
            )
            storage.save_pin(pin)
            storage.register_duplicate(pin)
            added_count += 1
            logger.info("Added new discovered READY pin: Movie %d ('%s') on %s", rec.movie_id, rec.official_title, rec.streaming_platform)
        except Exception as exc:
            logger.error("Error processing discovered movie %d: %s", rec.movie_id, exc)

    print("\n" + "=" * 60)
    print("RE-ENRICHMENT & REFILL SUMMARY")
    print("=" * 60)
    print(f"READY pins in queue: {storage.count_by_status(PinStatus.READY)}")
    print(f"PUBLISHED pins in queue: {storage.count_by_status(PinStatus.PUBLISHED)}")
    for p in storage.get_pins_by_status(PinStatus.READY):
        print(f"\n[READY Pin ID: {p.pin_id} | Movie: {p.movie_id} - '{p.movie_title}']")
        print(f"Platform: {p.platform}")
        print(f"Title: {p.pin_title}")
        print(f"Description: {p.pin_description[:200]}...")
        print(f"Destination: {p.destination_url}")
        print(f"Image: {p.image_path} ({p.image_width}x{p.image_height})")

if __name__ == "__main__":
    main()
