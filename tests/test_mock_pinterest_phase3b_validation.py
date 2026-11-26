"""Phase 3B automated test suite: Canonical URL validation and improved metadata rules."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
import pytest

from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.models import MockPin, MockMovie, PinStatus, PinType
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    ValidationAction,
    ValidationResult,
    VerifiedMovieMetadata,
    CatalogueExportManifest,
    canonicalize_provider,
    validate_canonical_url,
    CANONICAL_DOMAIN,
    ALLOWED_HOSTS,
)


@pytest.fixture
def adapter() -> ReadOnlyMetadataAdapter:
    # Fixed reference date: 2024-10-28
    return ReadOnlyMetadataAdapter(
        default_territory="IN",
        stale_threshold_days=90,
        active_observation_days=60,
        reference_date=date(2024, 10, 28),
    )


class TestCanonicalUrlValidation:
    """Stage 2 tests: Strict hostname, HTTPS, and path structure enforcement."""

    def test_canonical_domain_and_allowed_hosts(self) -> None:
        assert CANONICAL_DOMAIN == "otttracker.in"
        assert "otttracker.in" in ALLOWED_HOSTS
        assert "www.otttracker.in" in ALLOWED_HOSTS
        assert "otttracker.com" not in ALLOWED_HOSTS

    @pytest.mark.parametrize(
        "valid_url",
        [
            "https://otttracker.in/movies/123",
            "https://otttracker.in/movies/12472",
            "https://www.otttracker.in/movies/1",
            "https://otttracker.in/movies/42?pin_type=coming_soon",
            "https://otttracker.in/movies/99999?ref=pinterest",
        ],
    )
    def test_accepts_valid_canonical_urls(self, valid_url: str) -> None:
        is_valid, err = validate_canonical_url(valid_url)
        assert is_valid is True, f"Failed for {valid_url}: {err}"
        assert err == ""

    @pytest.mark.parametrize(
        "slug_url",
        [
            "https://otttracker.in/movies/manjummel-boys",
            "https://otttracker.in/movies/kalki-2898-ad",
            "https://otttracker.in/movies/pushpa-2-the-rule",
            "https://otttracker.in/movies/movie-123",
            "https://otttracker.in/movies/0",
            "https://otttracker.in/movies/-42",
        ],
    )
    def test_rejects_non_numeric_slug_urls(self, slug_url: str) -> None:
        is_valid, err = validate_canonical_url(slug_url)
        assert is_valid is False
        assert "INVALID_NUMERIC_ID" in err

    @pytest.mark.parametrize(
        "insecure_url",
        [
            "http://otttracker.in/movies/123",
            "http://www.otttracker.in/movies/12472",
        ],
    )
    def test_rejects_non_https_schemes(self, insecure_url: str) -> None:
        is_valid, err = validate_canonical_url(insecure_url)
        assert is_valid is False
        assert "INSECURE_SCHEME" in err

    @pytest.mark.parametrize(
        "lookalike_or_external",
        [
            "https://otttracker.com/movies/123",
            "https://www.otttracker.com/movies/123",
            "https://ott-tracker.in/movies/123",
            "https://otttracker.co/movies/123",
            "https://otttracker.org/movies/123",
            "https://otttracker.net/movies/123",
            "https://fakeotttracker.in/movies/123",
            "https://spammy-affiliate.com/movies/123",
            "https://google.com/movies/123",
        ],
    )
    def test_rejects_lookalikes_and_external_hosts(self, lookalike_or_external: str) -> None:
        is_valid, err = validate_canonical_url(lookalike_or_external)
        assert is_valid is False
        assert "INVALID_HOST" in err

    @pytest.mark.parametrize(
        "malformed_path_url",
        [
            "https://otttracker.in/movies/",
            "https://otttracker.in/movies",
            "https://otttracker.in/",
            "https://otttracker.in/series/123",
            "https://otttracker.in/movies/123/stream",
            "https://otttracker.in/movies/123/reviews/details",
            "https://otttracker.in/watch/123",
        ],
    )
    def test_rejects_malformed_paths(self, malformed_path_url: str) -> None:
        is_valid, err = validate_canonical_url(malformed_path_url)
        assert is_valid is False
        assert "MALFORMED_PATH" in err

    def test_rejects_empty_or_non_string_url(self) -> None:
        is_valid, err = validate_canonical_url("")
        assert is_valid is False
        assert "EMPTY_URL" in err

        is_valid, err = validate_canonical_url(None)  # type: ignore
        assert is_valid is False
        assert "EMPTY_URL" in err


class TestMetadataValidationRulesPhase3B:
    """Stage 3 tests: Extended metadata validation rules."""

    def test_past_release_date_within_active_observation_window_is_accepted(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 10,
            "title": "Recent Streaming Hit",
            "original_language": "ml",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Drama"],
            "ott_platform": "Disney+ Hotstar",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-04-01",
            "vote_average": 8.0,
            "vote_count": 1200,
            "verified_at": "2024-10-15T00:00:00Z",  # 13 days ago relative to 2024-10-28 (<= 60 days)
            "destination_url": "https://otttracker.in/movies/10",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is True
        assert res.action == ValidationAction.ACCEPT
        assert res.record is not None
        assert res.record.release_status == ReleaseStatus.STREAMING_NOW

    def test_past_release_date_with_expired_observation_window_is_held(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 11,
            "title": "Unverified Old Release",
            "original_language": "hi",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Action"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-02-01",
            "vote_average": 7.5,
            "vote_count": 500,
            "verified_at": "2024-06-01T00:00:00Z",  # ~150 days ago relative to 2024-10-28 (> 60 days)
            "destination_url": "https://otttracker.in/movies/11",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("EXPIRED_OBSERVATION_WINDOW" in r for r in res.reasons)

    def test_upcoming_movie_with_expired_ott_date_is_held(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 12,
            "title": "Delayed Feature",
            "original_language": "te",
            "release_date": "2024-05-01",
            "year": 2024,
            "genres": ["Action"],
            "ott_platform": "Amazon Prime Video",
            "streaming_territory": "IN",
            "status": "confirmed_upcoming",  # Claims upcoming...
            "ott_release_date": "2024-09-01",  # ...but date already passed relative to 2024-10-28
            "vote_average": 7.0,
            "vote_count": 200,
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/12",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("EXPIRED_ANNOUNCEMENT_DATE" in r for r in res.reasons)

    def test_announced_titles_without_release_date_accepted_as_discovery(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 13,
            "title": "Future Project Announced",
            "original_language": "ta",
            "release_date": "2025-05-01",
            "year": 2025,
            "genres": ["Sci-Fi"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "status": "announced",
            "ott_release_date": None,
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/13",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is True
        assert res.action == ValidationAction.ACCEPT
        assert res.record is not None
        assert res.record.release_status == ReleaseStatus.ANNOUNCED
        assert res.record.determine_pin_type() == PinType.MOVIE_DISCOVERY

    def test_confirmed_upcoming_without_release_date_is_held(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 14,
            "title": "Vague Upcoming Claim",
            "original_language": "ta",
            "release_date": "2024-10-01",
            "year": 2024,
            "genres": ["Thriller"],
            "ott_platform": "ZEE5",
            "streaming_territory": "IN",
            "status": "confirmed_upcoming",
            "ott_release_date": None,  # Missing date for confirmed upcoming
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/14",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("UNCONFIRMED_UPCOMING_DATE" in r for r in res.reasons)

    def test_conflicting_multiple_providers_held_without_multi_platform_flag(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 15,
            "title": "Conflicting Providers Film",
            "original_language": "hi",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Comedy"],
            "ott_platform": "Netflix",
            "ott_availability": {
                "providers": [
                    {"name": "Netflix"},
                    {"name": "Disney+ Hotstar"},  # Conflicting distinct provider
                ]
            },
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-10-20",
            "vote_average": 6.8,
            "vote_count": 150,
            "verified_at": "2024-10-21T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/15",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("CONFLICTING_PLATFORMS" in r for r in res.reasons)

    def test_missing_verification_timestamps_is_held(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 16,
            "title": "Untracked Timestamp Film",
            "original_language": "ml",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Crime"],
            "ott_platform": "SonyLIV",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-10-20",
            "vote_average": 7.8,
            "vote_count": 300,
            "verified_at": None,
            "last_checked": None,  # Both None
            "destination_url": "https://otttracker.in/movies/16",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("MISSING_VERIFICATION_TIMESTAMP" in r for r in res.reasons)

    def test_unreliable_rating_treated_as_unrated_never_invented(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        # Case A: Low vote count (<50 votes) -> rating becomes None
        raw_low_votes = {
            "id": 17,
            "title": "Low Votes Indie Film",
            "original_language": "ml",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Drama"],
            "ott_platform": "SonyLIV",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-10-20",
            "vote_average": 9.2,  # High score, but only 12 votes!
            "vote_count": 12,
            "verified_at": "2024-10-22T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/17",
        }
        res_low = adapter.validate_movie(raw_low_votes)
        assert res_low.is_valid is True
        assert res_low.record is not None
        assert res_low.record.imdb_rating is None  # Must NOT be 9.2!

        # Case B: vote_count is missing -> rating becomes None
        raw_no_votecount = dict(raw_low_votes, id=18, vote_count=None)
        res_no_count = adapter.validate_movie(raw_no_votecount)
        assert res_no_count.is_valid is True
        assert res_no_count.record is not None
        assert res_no_count.record.imdb_rating is None

        # Case C: vote_count >= 50 -> preserved
        raw_reliable = dict(raw_low_votes, id=19, vote_count=50, vote_average=8.1)
        res_reliable = adapter.validate_movie(raw_reliable)
        assert res_reliable.is_valid is True
        assert res_reliable.record is not None
        assert res_reliable.record.imdb_rating == 8.1


class TestProviderAliasCanonicalization:
    """Stage 3 tests: Normalizing provider variants to canonical names."""

    @pytest.mark.parametrize(
        ("input_alias", "expected_canonical"),
        [
            ("hotstar", "Disney+ Hotstar"),
            ("disney hotstar", "Disney+ Hotstar"),
            ("disney plus hotstar", "Disney+ Hotstar"),
            ("disney+ hotstar", "Disney+ Hotstar"),
            ("prime video", "Amazon Prime Video"),
            ("amazon prime video", "Amazon Prime Video"),
            ("amazon prime", "Amazon Prime Video"),
            ("prime", "Amazon Prime Video"),
            ("netflix", "Netflix"),
            ("jiocinema", "JioCinema"),
            ("jio cinema", "JioCinema"),
            ("sonyliv", "SonyLIV"),
            ("sony liv", "SonyLIV"),
            ("zee5", "ZEE5"),
            ("aha", "aha"),
            ("sun nxt", "Sun NXT"),
            ("sunnxt", "Sun NXT"),
            ("manorama max", "ManoramaMAX"),
            ("manoramamax", "ManoramaMAX"),
            ("lionsgate play", "Lionsgate Play"),
            ("lionsgate", "Lionsgate Play"),
            ("apple tv", "Apple TV+"),
            ("apple tv+", "Apple TV+"),
        ],
    )
    def test_provider_alias_mapping(self, input_alias: str, expected_canonical: str) -> None:
        assert canonicalize_provider(input_alias) == expected_canonical

    def test_adapter_canonicalizes_provider_in_accepted_record(
        self, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 20,
            "title": "Alias Test Movie",
            "original_language": "hi",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Drama"],
            "ott_platform": "hotstar",  # lowercase alias
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-10-20",
            "vote_average": 7.9,
            "vote_count": 500,
            "verified_at": "2024-10-22T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/20",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is True
        assert res.record is not None
        assert res.record.streaming_platform == "Disney+ Hotstar"  # Canonicalized!


class TestCatalogueExportManifest:
    """Stage 4 tests: Read-only catalogue integration artifact parsing."""

    def test_load_manifest_valid_structure(self, tmp_path: Path) -> None:
        manifest_file = tmp_path / "manifest.json"
        manifest_file.write_text(
            '{"source": "otttracker_export", "exported_at": "2024-10-28T00:00:00Z", "movies": [{"id": 1, "title": "Test"}]}',
            encoding="utf-8",
        )
        loaded = CatalogueExportManifest.load_manifest(manifest_file)
        assert loaded["source"] == "otttracker_export"
        assert len(loaded["movies"]) == 1

    def test_load_manifest_backward_compatible_list(self, tmp_path: Path) -> None:
        manifest_file = tmp_path / "list_manifest.json"
        manifest_file.write_text('[{"id": 1, "title": "Test"}]', encoding="utf-8")
        loaded = CatalogueExportManifest.load_manifest(manifest_file)
        assert "movies" in loaded
        assert len(loaded["movies"]) == 1

    def test_load_manifest_file_not_found(self, tmp_path: Path) -> None:
        missing_file = tmp_path / "missing.json"
        with pytest.raises(FileNotFoundError):
            CatalogueExportManifest.load_manifest(missing_file)

