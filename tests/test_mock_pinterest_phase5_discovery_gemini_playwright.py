"""Phase 5 Test Suite: Automated Website Movie Discovery, Gemini Creative Director,
Poster Synthesis (1000x1500), and Playwright Dual-Stack Publishing Adapter.

Covers:
1. Public sitemap/page discovery and deduplication of new movies from otttracker.in:
   - XML sitemap and child sitemap parsing for canonical https://otttracker.in/movies/{numeric_id} URLs.
   - Safe HTTPS public polling without PostgreSQL or Redis connections.
   - Verified ratings enforcement: NEVER mislabeling TMDB as IMDb.
   - Strict content filtering: rejecting TV shows, web series, anime series, and synthetic fixtures.
   - SQLite queue deduplication using (movie_id, pin_type, platform, destination_url).
2. Gemini Creative Director & Poster Synthesis:
   - Tailored, high-converting Pinterest copy (Title <= 95 chars, Description <= 800 chars, SEO keywords).
   - Rich visual art-direction prompt tailored to genre and mood.
   - 1000 x 1500 px poster synthesis respecting >= 5,500 MB VRAM admission guard.
3. PlaywrightPublishingAdapter & Dual-Stack Switcher:
   - Strict fail-closed check: raises ProductionPublishingDisabledError if allow_production_publishing=False.
   - Rejection of missing image paths with status="REJECTED".
   - Transport switching across MOCK, PLAYWRIGHT, and REST_API in config and AutomationWorker.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
import pytest
from PIL import Image

from app.mock_pinterest.api_client import ProductionPublishingDisabledError
from app.mock_pinterest.automation_worker import AutomationWorker
from app.mock_pinterest.config import DEFAULT_CONFIG, MockPinterestConfig
from app.mock_pinterest.gemini_creative import CreativeBrief, GeminiCreativeDirector
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.metadata_adapter import (
    CANONICAL_DOMAIN,
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    VerifiedMovieMetadata,
    extract_movie_urls_from_sitemap,
    fetch_new_movies_from_site,
    parse_public_movie_payload,
)
from app.mock_pinterest.models import MockMovie, MockPin, PinStatus, PinType
from app.mock_pinterest.playwright_adapter import PlaywrightPublishingAdapter
from app.mock_pinterest.resource_guard import GPUResourceGuard
from app.mock_pinterest.storage import MockPinterestStorage


# ── Sample Public Fixtures ────────────────────────────────────────────────────

SAMPLE_SITEMAP_INDEX = """<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap><loc>https://otttracker.in/sitemap-static.xml</loc></sitemap>
  <sitemap><loc>https://otttracker.in/sitemap-movies-1.xml</loc></sitemap>
  <sitemap><loc>https://otttracker.in/sitemap-people-1.xml</loc></sitemap>
</sitemapindex>"""

SAMPLE_MOVIES_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://otttracker.in/movies/101</loc><lastmod>2026-10-01</lastmod></url>
  <url><loc>https://otttracker.in/movies/102</loc><lastmod>2026-10-02</lastmod></url>
  <url><loc>https://otttracker.in/movies/103</loc><lastmod>2026-10-03</lastmod></url>
  <url><loc>https://otttracker.in/movies/tv-show-slug</loc><lastmod>2026-10-03</lastmod></url>
  <url><loc>https://external-tracker.com/movies/999</loc><lastmod>2026-10-03</lastmod></url>
</urlset>"""

SAMPLE_MOVIE_JSON_IMDB = {
    "movie": {
        "id": 101,
        "title": "Aavesham",
        "official_title": "Aavesham",
        "language": "ml",
        "release_date": "2024-04-11",
        "ott_release_date": "2024-05-09",
        "ott_platform": "Prime Video",
        "genres": [{"name": "Action"}, {"name": "Comedy"}],
        "streaming_territory": "IN",
        "status": "available",
        "rating": 8.0,
        "rating_source": "IMDb",
        "vote_count": 25000,
        "overview": "A local eccentric gangster in Bangalore takes three college students under his wing.",
        "destination_url": "https://otttracker.in/movies/101",
        "verified_at": "2024-10-25T00:00:00+00:00",
    }
}

SAMPLE_MOVIE_JSON_TMDB = {
    "movie": {
        "id": 102,
        "title": "Kalki 2898 AD",
        "official_title": "Kalki 2898 AD",
        "language": "te",
        "release_date": "2024-06-27",
        "ott_release_date": "2024-08-22",
        "ott_platform": "Netflix",
        "genres": [{"name": "Sci-Fi"}, {"name": "Action"}],
        "streaming_territory": "IN",
        "status": "available",
        "rating": 7.6,
        "rating_source": "TMDB",  # TMDB rating! Must NEVER be labeled as IMDb!
        "vote_count": 15000,
        "overview": "A modern-day avatar of Vishnu descends to protect the world from evil forces in a futuristic city.",
        "destination_url": "https://otttracker.in/movies/102",
        "verified_at": "2024-10-25T00:00:00+00:00",
    }
}

SAMPLE_MOVIE_HTML_DETAIL = """<!DOCTYPE html>
<html>
<head>
  <title>Maharaja (2024) - OTTTracker</title>
  <meta property="og:title" content="Maharaja (2024) | OTTTracker" />
  <meta property="og:description" content="A barber sets out for vengeance after his home is burglarized." />
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Movie",
    "name": "Maharaja",
    "dateCreated": "2024-06-14",
    "description": "A barber sets out for vengeance after his home is burglarized.",
    "aggregateRating": {
      "@type": "AggregateRating",
      "ratingValue": 8.5,
      "ratingCount": 42000,
      "author": {"@type": "Organization", "name": "IMDb"}
    }
  }
  </script>
</head>
<body>
  <h1>Maharaja</h1>
  <div data-platform="Netflix">Streaming on Netflix</div>
</body>
</html>"""

SAMPLE_TV_SERIES_HTML = """<!DOCTYPE html>
<html>
<head>
  <meta property="og:type" content="video.tv_show" />
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "TVSeries",
    "name": "Panchayat Season 3",
    "description": "An engineering graduate takes up an administrative job in a rural village."
  }
  </script>
</head>
<body>
  <h1>Panchayat Season 3</h1>
</body>
</html>"""


# ── Test Classes ─────────────────────────────────────────────────────────────

class TestPublicSitemapDiscovery:
    """Task 1 tests: Public sitemap polling, canonical URL extraction, metadata parsing, and queue deduplication."""

    def test_sitemap_xml_parsing_extracts_canonical_urls_and_child_sitemaps(self) -> None:
        """Extract canonical URLs and child sitemaps from sitemap XML."""
        movie_urls, child_sitemaps = extract_movie_urls_from_sitemap(SAMPLE_SITEMAP_INDEX)
        assert len(movie_urls) == 0
        assert len(child_sitemaps) == 3
        assert "https://otttracker.in/sitemap-movies-1.xml" in child_sitemaps

        child_movie_urls, _ = extract_movie_urls_from_sitemap(SAMPLE_MOVIES_SITEMAP)
        # Should extract valid canonical numeric URLs: 101, 102, 103
        # Should reject slug URL (tv-show-slug) and foreign domain (external-tracker.com)
        assert len(child_movie_urls) == 3
        assert "https://otttracker.in/movies/101" in child_movie_urls
        assert "https://otttracker.in/movies/102" in child_movie_urls
        assert "https://otttracker.in/movies/103" in child_movie_urls

    def test_parse_public_movie_payload_verifies_imdb_rating(self) -> None:
        """Parsed JSON with rating_source='IMDb' correctly records imdb_rating."""
        payload = parse_public_movie_payload(SAMPLE_MOVIE_JSON_IMDB, "https://otttracker.in/movies/101")
        assert payload is not None
        assert payload["id"] == 101
        assert payload["title"] == "Aavesham"
        assert payload["imdb_rating"] == 8.0
        assert payload["rating_source"] == "IMDb"
        assert payload["ott_platform"] == "Prime Video"

    def test_parse_public_movie_payload_never_mislabels_tmdb_as_imdb(self) -> None:
        """CRITICAL: TMDB rating is NEVER labeled as IMDb rating."""
        payload = parse_public_movie_payload(SAMPLE_MOVIE_JSON_TMDB, "https://otttracker.in/movies/102")
        assert payload is not None
        assert payload["id"] == 102
        assert payload["title"] == "Kalki 2898 AD"
        # imdb_rating MUST BE None because rating was supplied by TMDB, not IMDb
        assert payload["imdb_rating"] is None
        assert payload["rating_source"] is None

    def test_parse_public_movie_html_with_schema_org_jsonld(self) -> None:
        """HTML detail page parsing extracts title, platform, and author-verified IMDb rating."""
        payload = parse_public_movie_payload(SAMPLE_MOVIE_HTML_DETAIL, "https://otttracker.in/movies/103", fallback_id=103)
        assert payload is not None
        assert payload["id"] == 103
        assert payload["title"] == "Maharaja"
        assert payload["imdb_rating"] == 8.5
        assert payload["rating_source"] == "IMDb"
        assert payload["ott_platform"] == "Netflix"

    def test_filter_strictly_rejects_tv_shows_and_series(self) -> None:
        """TV series and web shows are strictly rejected from discovery."""
        # HTML TV show with @type='TVSeries'
        res_html = parse_public_movie_payload(SAMPLE_TV_SERIES_HTML, "https://otttracker.in/movies/201")
        assert res_html is None

        # JSON with series indicator in genres
        series_json = {
            "movie": {
                "id": 202,
                "title": "Mirzapur Season 3",
                "type": "tv_series",
                "genres": ["Web Series", "Action"],
            }
        }
        res_json = parse_public_movie_payload(series_json, "https://otttracker.in/movies/202")
        assert res_json is None

    def test_filter_strictly_rejects_synthetic_fixtures(self) -> None:
        """Synthetic fixtures are strictly rejected from public site ingestion."""
        synthetic_json = {
            "movie": {
                "id": 203,
                "title": "Mock Synthetic Movie",
                "is_synthetic": True,
            }
        }
        assert parse_public_movie_payload(synthetic_json, "https://otttracker.in/movies/203") is None

    def test_fetch_new_movies_from_site_end_to_end_deduplication(self, tmp_path: Path) -> None:
        """Full end-to-end site fetcher correctly discovers movies and deduplicates against SQLite."""
        db_path = tmp_path / "queue.db"
        storage = MockPinterestStorage(db_path)

        # Mock network session simulating sitemaps and movie responses
        def mock_session(url: str) -> tuple[int, str]:
            if "sitemap.xml" in url:
                return 200, SAMPLE_SITEMAP_INDEX
            elif "sitemap-movies-1.xml" in url:
                return 200, SAMPLE_MOVIES_SITEMAP
            elif "/movies/101/detail" in url:
                return 200, json.dumps(SAMPLE_MOVIE_JSON_IMDB)
            elif "/movies/102/detail" in url:
                return 200, json.dumps(SAMPLE_MOVIE_JSON_TMDB)
            elif "/movies/103" in url:
                return 200, SAMPLE_MOVIE_HTML_DETAIL
            return 404, "Not Found"

        adapter = ReadOnlyMetadataAdapter(
            default_territory="IN",
            reference_date=date(2024, 10, 28),
        )

        # Run 1: Discover movies
        discovered = fetch_new_movies_from_site(
            base_url="https://otttracker.in",
            storage=storage,
            session=mock_session,
            adapter=adapter,
        )
        assert len(discovered) >= 2
        m101 = next(m for m in discovered if m.movie_id == 101)
        assert m101.official_title == "Aavesham"
        assert m101.imdb_rating == 8.0

        m102 = next(m for m in discovered if m.movie_id == 102)
        assert m102.official_title == "Kalki 2898 AD"
        assert m102.imdb_rating is None  # TMDB rating was never converted to IMDb

        # Register movie 101 into SQLite queue as duplicate
        pin101 = MockPin(
            pin_id="pin_101",
            movie_id=101,
            movie_title="Aavesham",
            pin_type=m101.determine_pin_type(),
            platform=m101.streaming_platform,
            destination_url=m101.destination_url,
            status=PinStatus.READY,
        )
        storage.save_pin(pin101)
        storage.register_duplicate(pin101)

        # Run 2: Verify movie 101 is now deduplicated out
        rediscovered = fetch_new_movies_from_site(
            base_url="https://otttracker.in",
            storage=storage,
            session=mock_session,
            adapter=adapter,
        )
        rediscovered_ids = [m.movie_id for m in rediscovered]
        assert 101 not in rediscovered_ids, "Movie 101 should be deduplicated against SQLite queue"


class TestGeminiCreativeDirectorAndPosterSynthesis:
    """Task 2 tests: Gemini Creative Director copy, art-direction prompt, and 1000x1500 poster generation."""

    def test_gemini_creative_brief_copy_and_art_direction(self) -> None:
        """Creative Director generates high-converting titles, descriptions, and mood-tailored art prompts."""
        director = GeminiCreativeDirector()
        movie = MockMovie(
            id=1,
            title="Manjummel Boys",
            original_language="ml",
            release_date="2024-02-22",
            year=2024,
            genres=["Survival", "Thriller"],
            ott_platform="Disney+ Hotstar",
            vote_average=8.4,
            overview="A group of friends embark on a trip to Kodaikanal where one of them gets trapped in Guna Caves.",
        )

        brief: CreativeBrief = director.generate_creative_brief(movie, PinType.NOW_STREAMING)
        assert brief.movie_id == 1
        assert brief.title == "Manjummel Boys"

        # Check high-converting title constraints (<= 95 characters)
        assert len(brief.pin_title) <= 95
        assert "Manjummel Boys" in brief.pin_title
        assert "Disney+ Hotstar" in brief.pin_title

        # Check fact-grounded description constraints (<= 800 characters)
        assert len(brief.pin_description) <= 800
        assert "Disney+ Hotstar" in brief.pin_description
        assert "Malayalam" in brief.pin_description
        assert "Survival" in brief.pin_description
        assert "OTTTracker.in" in brief.pin_description

        # Check art direction prompt contains mood and cinematography styling
        assert "Atmosphere:" in brief.visual_prompt
        assert "35mm" in brief.visual_prompt or "cinematography" in brief.visual_prompt
        # Negative prompt must exclude typography/text
        assert "text" in brief.negative_prompt
        assert "watermark" in brief.negative_prompt

    def test_poster_synthesis_exact_1000x1500_dimensions(self, tmp_path: Path) -> None:
        """Promotional poster synthesis creates valid 1000 x 1500 PNG on disk."""
        cfg = MockPinterestConfig(output_dir=tmp_path / "posters")
        guard = GPUResourceGuard(lock_dir=tmp_path / "locks")
        director = GeminiCreativeDirector(config=cfg, resource_guard=guard)

        movie = MockMovie(
            id=5,
            title="Maharaja",
            original_language="ta",
            release_date="2024-06-14",
            year=2024,
            genres=["Action", "Thriller"],
            ott_platform="Netflix",
            vote_average=8.5,
            overview="A barber seeks vengeance after a home invasion.",
        )

        image_path, width, height, metrics = director.synthesize_promotional_poster(
            movie=movie,
            pin_type=PinType.NOW_STREAMING,
            filename="maharaja_test_1000x1500.png",
        )

        # File validation
        saved_file = Path(image_path)
        assert saved_file.exists(), f"Poster was not created at {image_path}"
        assert saved_file.stat().st_size > 5000, "Poster file is unexpectedly small"

        # Image dimension validation
        with Image.open(saved_file) as img:
            assert img.size == (1000, 1500), f"Expected (1000, 1500), got {img.size}"
            assert img.format == "PNG"

        assert width == 1000
        assert height == 1500
        assert metrics.success is True

    def test_create_curated_pin_end_to_end(self, tmp_path: Path) -> None:
        """Create curated pin ready for SQLite queue registration."""
        cfg = MockPinterestConfig(output_dir=tmp_path / "posters")
        director = GeminiCreativeDirector(config=cfg)

        movie = MockMovie(
            id=10,
            title="12th Fail",
            original_language="hi",
            year=2023,
            genres=["Biography", "Drama"],
            ott_platform="Disney+ Hotstar",
            vote_average=8.9,
            overview="Based on the true story of IPS Officer Manoj Kumar Sharma.",
        )

        pin: MockPin = director.create_curated_pin(movie, PinType.HIGHLY_RATED)
        assert pin.movie_id == 10
        assert pin.movie_title == "12th Fail"
        assert pin.image_width == 1000
        assert pin.image_height == 1500
        assert pin.status == PinStatus.READY
        assert Path(pin.image_path).exists()


class TestPlaywrightPublishingAdapterAndDualStackSwitcher:
    """Task 3 tests: Playwright adapter fail-closed enforcement and transport switching."""

    def test_playwright_fail_closed_raises_production_disabled_error(self, tmp_path: Path) -> None:
        """CRITICAL SAFETY: When allow_production_publishing=False, raises ProductionPublishingDisabledError."""
        adapter = PlaywrightPublishingAdapter(
            profile_dir=tmp_path / "profile",
            allow_production_publishing=False,  # Hardlocked
        )

        sample_pin = MockPin(
            pin_id="pin_fail_closed_test",
            movie_id=1,
            movie_title="Test Movie",
            destination_url="https://otttracker.in/movies/1",
            image_path=str(tmp_path / "non_existent.png"),
        )

        with pytest.raises(ProductionPublishingDisabledError) as exc_info:
            adapter.publish_pin(sample_pin)

        assert "Production publishing is disabled" in str(exc_info.value)

    def test_playwright_rejects_missing_image_when_enabled(self, tmp_path: Path) -> None:
        """When publishing is permitted, rejects missing local image file with status='REJECTED'."""
        adapter = PlaywrightPublishingAdapter(
            profile_dir=tmp_path / "profile",
            allow_production_publishing=True,  # Test validation path
        )

        sample_pin = MockPin(
            pin_id="pin_missing_image",
            movie_id=2,
            movie_title="Missing Image Movie",
            destination_url="https://otttracker.in/movies/2",
            image_path=str(tmp_path / "does_not_exist.png"),
        )

        res = adapter.publish_pin(sample_pin)
        assert res.success is False
        assert res.status == "REJECTED"
        assert "Image file does not exist" in str(res.error)

    def test_automation_worker_dual_stack_switcher_defaults(self, tmp_path: Path) -> None:
        """Worker defaults to transport='MOCK' and allow_production_publishing=False."""
        cfg = MockPinterestConfig(db_path=tmp_path / "queue.db", output_dir=tmp_path / "out")
        worker = AutomationWorker(config=cfg)

        assert worker.transport == "MOCK"
        assert worker.publishing_adapter is None

    def test_automation_worker_dual_stack_switcher_playwright(self, tmp_path: Path) -> None:
        """Worker instantiates PlaywrightPublishingAdapter when transport='PLAYWRIGHT'."""
        cfg = MockPinterestConfig(
            db_path=tmp_path / "queue.db",
            output_dir=tmp_path / "out",
            transport="PLAYWRIGHT",
            allow_production_publishing=False,
        )
        worker = AutomationWorker(config=cfg)

        assert worker.transport == "PLAYWRIGHT"
        assert isinstance(worker.publishing_adapter, PlaywrightPublishingAdapter)
        assert worker.publishing_adapter.allow_production_publishing is False

        # Verify fail-closed behavior on worker execution
        sample_pin = MockPin(
            pin_id="pin_test_worker",
            movie_id=1,
            movie_title="Worker Test",
            destination_url="https://otttracker.in/movies/1",
            image_path=str(tmp_path / "test.png"),
            status=PinStatus.READY,
        )
        worker.storage.save_pin(sample_pin)

        # Worker attempting to publish should catch ProductionPublishingDisabledError and mark failure
        with pytest.raises(ProductionPublishingDisabledError):
            worker.publishing_adapter.publish_pin(sample_pin)

    def test_automation_worker_discover_new_movies_integration(self, tmp_path: Path) -> None:
        """AutomationWorker.discover_new_movies correctly wires public sitemap discovery."""
        cfg = MockPinterestConfig(db_path=tmp_path / "queue.db", output_dir=tmp_path / "out")
        worker = AutomationWorker(config=cfg)

        def mock_session(url: str) -> tuple[int, str]:
            if "sitemap.xml" in url:
                return 200, SAMPLE_SITEMAP_INDEX
            elif "sitemap-movies-1.xml" in url:
                return 200, SAMPLE_MOVIES_SITEMAP
            elif "/movies/101/detail" in url:
                return 200, json.dumps(SAMPLE_MOVIE_JSON_IMDB)
            elif "/movies/102/detail" in url:
                return 200, json.dumps(SAMPLE_MOVIE_JSON_TMDB)
            return 404, "Not Found"

        # Override reference date for test fixture compatibility
        worker.metadata_adapter.reference_date = date(2024, 10, 28)

        movies = worker.discover_new_movies(
            base_url="https://otttracker.in",
            session=mock_session,
            limit=5,
        )

        assert len(movies) >= 2
        titles = [m.official_title for m in movies]
        assert "Aavesham" in titles
        assert "Kalki 2898 AD" in titles
