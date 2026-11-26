"""Discover today's unposted movies from otttracker.in and synthesize 1000x1500 posters."""

from __future__ import annotations

import logging
from pathlib import Path

from app.mock_pinterest.config import DEFAULT_CONFIG, MockPinterestConfig
from app.mock_pinterest.gemini_creative import GeminiCreativeDirector
from app.mock_pinterest.metadata_adapter import fetch_new_movies_from_site
from app.mock_pinterest.models import PinStatus
from app.mock_pinterest.resource_guard import GPUResourceGuard
from app.mock_pinterest.storage import MockPinterestStorage

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def run_discovery_and_generation(target_ready_count: int = 8) -> list[str]:
    cfg = DEFAULT_CONFIG
    storage = MockPinterestStorage(cfg.db_path)
    guard = GPUResourceGuard(lock_dir=cfg.output_dir / "locks")
    director = GeminiCreativeDirector(config=cfg, resource_guard=guard)

    current_ready = storage.count_by_status(PinStatus.READY)
    logger.info("Current queue READY count: %d (target: >= %d)", current_ready, target_ready_count)

    # 1. Fetch newly added unposted movies
    discovered_movies = fetch_new_movies_from_site(
        base_url="https://otttracker.in",
        storage=storage,
        limit=20,
    )
    logger.info("Discovered %d new unposted movies from otttracker.in", len(discovered_movies))

    generated_pin_ids = []

    for movie in discovered_movies:
        if storage.count_by_status(PinStatus.READY) >= target_ready_count:
            logger.info("Queue reached target READY count of %d", target_ready_count)
            break

        pin_type = movie.determine_pin_type()

        # Check deduplication
        if storage.is_duplicate(movie.movie_id, pin_type, movie.streaming_platform, movie.destination_url):
            logger.info("Movie %s (ID %d) already in queue, skipping", movie.official_title, movie.movie_id)
            continue

        logger.info("Generating curated 1000x1500 pin for %s (ID %d)...", movie.official_title, movie.movie_id)
        pin = director.create_curated_pin(
            movie=movie,
            pin_type=pin_type,
            destination_url=movie.destination_url,
        )

        storage.save_pin(pin)
        storage.register_duplicate(pin)
        generated_pin_ids.append(pin.pin_id)
        logger.info("Saved READY pin: %s | Image: %s", pin.pin_title, pin.image_path)

    final_ready = storage.count_by_status(PinStatus.READY)
    logger.info("Queue maintenance complete. Total READY pins in SQLite: %d", final_ready)
    return generated_pin_ids


if __name__ == "__main__":
    pins = run_discovery_and_generation(target_ready_count=8)
    print(f"Generated {len(pins)} new READY pins.")
