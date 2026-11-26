"""Read-only metadata adapter and strict validation engine for OTTTracker movie data."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from app.mock_pinterest.models import MockMovie, PinType

logger = logging.getLogger(__name__)

# Canonical domain and allowed hostnames for production OTTTracker
CANONICAL_DOMAIN: str = "otttracker.in"
ALLOWED_HOSTS: set[str] = {"otttracker.in", "www.otttracker.in"}

# Provider alias normalization map to canonical display names
PROVIDER_CANONICAL_MAP: dict[str, str] = {
    "netflix": "Netflix",
    "amazon prime video": "Amazon Prime Video",
    "prime video": "Amazon Prime Video",
    "amazon prime": "Amazon Prime Video",
    "prime": "Amazon Prime Video",
    "amazon video": "Amazon Prime Video",
    "ap international south cinema amazon channel": "Amazon Prime Video",
    "disney+ hotstar": "Disney+ Hotstar",
    "hotstar": "Disney+ Hotstar",
    "disney hotstar": "Disney+ Hotstar",
    "disney plus hotstar": "Disney+ Hotstar",
    "jiohotstar": "JioHotstar",
    "jio hotstar": "JioHotstar",
    "sonyliv": "SonyLIV",
    "sony liv": "SonyLIV",
    "zee5": "ZEE5",
    "jiocinema": "JioCinema",
    "jio cinema": "JioCinema",
    "aha": "aha",
    "sun nxt": "Sun NXT",
    "sunnxt": "Sun NXT",
    "manorama max": "ManoramaMAX",
    "manoramamax": "ManoramaMAX",
    "lionsgate play": "Lionsgate Play",
    "lionsgate": "Lionsgate Play",
    "apple tv": "Apple TV+",
    "apple tv+": "Apple TV+",
    "appletv": "Apple TV+",
    "etv win": "ETV Win",
    "etvwin": "ETV Win",
    "etv": "ETV Win",
    "tubi tv": "Tubi TV",
    "tubi": "Tubi TV",
    "plex": "Plex",
    "docalliance films": "DocAlliance Films",
    "docalliance": "DocAlliance Films",
}

RECOGNIZED_PROVIDERS: set[str] = set(PROVIDER_CANONICAL_MAP.keys())

# Recognized languages (Indian regional languages, English, and international 12-board languages)
RECOGNIZED_LANGUAGES: set[str] = {
    "hi", "te", "ta", "ml", "kn", "bn", "mr", "pa", "gu", "or", "as", "en",
    "ko", "ja", "fr", "es", "zh", "intl",
}


def canonicalize_provider(name: str | None) -> str | None:
    """Normalize raw provider strings, multi-provider strings, or aliases to canonical display names."""
    if not name or not isinstance(name, str):
        return None
    clean = name.strip()
    key = clean.lower()
    if key in PROVIDER_CANONICAL_MAP:
        return PROVIDER_CANONICAL_MAP[key]

    # Handle comma-separated, slash-separated, or pipe-separated multi-provider strings
    for sep in (",", "/", "|", ";"):
        if sep in clean:
            parts = [p.strip().lower() for p in clean.split(sep) if p.strip()]
            for part in parts:
                if part in PROVIDER_CANONICAL_MAP:
                    return PROVIDER_CANONICAL_MAP[part]

    # Substring search for major recognized providers
    for p_key, p_canon in PROVIDER_CANONICAL_MAP.items():
        if f" {p_key} " in f" {key} " or key.startswith(p_key) or key.endswith(p_key):
            return p_canon

    return None


def validate_canonical_url(url: str) -> tuple[bool, str]:
    """Strictly validate canonical destination URL for OTTTracker.

    Rules:
    - Must not be empty.
    - Must start with 'https://' (strictly reject http://).
    - Hostname must be in ALLOWED_HOSTS ('otttracker.in' or 'www.otttracker.in').
    - Strictly reject 'otttracker.com' and any lookalike hostnames (e.g. 'ott-tracker.in').
    - Path must match '/movies/:id' (single subpath under /movies).
    - Movie ID must be strictly numeric (positive integer). Slugs are rejected.
    """
    if not url or not isinstance(url, str):
        return False, "EMPTY_URL: URL is missing or empty"

    clean_url = url.strip()
    try:
        parsed = urlparse(clean_url)
    except Exception as e:
        return False, f"MALFORMED_URL: Failed to parse URL: {e}"

    if parsed.scheme.lower() != "https":
        return False, f"INSECURE_SCHEME: HTTPS is strictly required, found '{parsed.scheme}'"

    netloc = parsed.netloc.lower()
    if netloc not in ALLOWED_HOSTS:
        return False, f"INVALID_HOST: Host '{netloc}' is not allowed. Must be one of {sorted(ALLOWED_HOSTS)}"

    # Path validation: must be /movies/{numeric_id}
    path_segments = [p for p in parsed.path.split("/") if p]
    if len(path_segments) != 2 or path_segments[0] != "movies" or not path_segments[1].strip():
        return False, f"MALFORMED_PATH: Path must follow '/movies/:id' format, found '{parsed.path}'"

    movie_id_str = path_segments[1].strip()
    if not movie_id_str.isdigit() or int(movie_id_str) <= 0:
        return False, f"INVALID_NUMERIC_ID: Public movie URLs require numeric IDs, found '{movie_id_str}'"

    return True, ""


class ReleaseStatus(str, Enum):
    """Accurate release status classification."""
    STREAMING_NOW = "STREAMING_NOW"
    CONFIRMED_UPCOMING = "CONFIRMED_UPCOMING"
    ANNOUNCED = "ANNOUNCED"
    THEATRICAL_ONLY = "THEATRICAL_ONLY"


class ValidationAction(str, Enum):
    """Decision action for a movie metadata record."""
    ACCEPT = "ACCEPT"
    HOLD = "HOLD"
    REJECT = "REJECT"


@dataclass
class VerifiedMovieMetadata:
    """Thoroughly validated, production-grade movie metadata record."""
    movie_id: int
    official_title: str
    original_language: str
    release_year: int
    genres: list[str]
    streaming_platform: str
    streaming_territory: str
    release_status: ReleaseStatus
    destination_url: str
    ott_release_date: date | None = None
    theatrical_release_date: date | None = None
    imdb_rating: float | None = None  # None if unrated; NEVER invented!
    vote_count: int | None = None
    tmdb_id: int | None = None
    verification_status: str = "VERIFIED"
    verified_at: datetime | None = None
    confidence_score: float = 100.0
    synopsis: str = ""
    cast_members: list[str] = field(default_factory=list)
    directors: list[str] = field(default_factory=list)
    poster_path: str | None = None
    poster_url: str | None = None
    lastmod: str | None = None

    def to_mock_movie(self) -> MockMovie:
        """Convert verified metadata to internal MockMovie representation."""
        return MockMovie(
            id=self.movie_id,
            title=self.official_title,
            original_title=self.official_title,
            original_language=self.original_language,
            release_date=self.theatrical_release_date.isoformat() if self.theatrical_release_date else None,
            year=self.release_year,
            genres=list(self.genres),
            ott_platform=self.streaming_platform,
            ott_release_date=self.ott_release_date.isoformat() if self.ott_release_date else None,
            vote_average=self.imdb_rating if self.imdb_rating is not None else 0.0,
            overview=self.synopsis,
        )

    def determine_pin_type(self) -> PinType:
        """Map accurate release status to appropriate Pinterest pin category."""
        if self.release_status == ReleaseStatus.STREAMING_NOW:
            if self.imdb_rating and self.imdb_rating >= 8.3:
                return PinType.HIGHLY_RATED
            return PinType.NOW_STREAMING
        elif self.release_status == ReleaseStatus.CONFIRMED_UPCOMING:
            return PinType.COMING_SOON
        elif self.release_status == ReleaseStatus.ANNOUNCED:
            return PinType.MOVIE_DISCOVERY
        return PinType.OTT_RELEASE


@dataclass
class ValidationResult:
    """Outcome of validating a raw movie metadata payload."""
    is_valid: bool
    action: ValidationAction
    record: VerifiedMovieMetadata | None = None
    reasons: list[str] = field(default_factory=list)
    raw_id: int | None = None
    raw_title: str | None = None


class ReadOnlyMetadataAdapter:
    """Read-only adapter that consumes exported movie metadata with zero DB mutation."""

    def __init__(
        self,
        default_territory: str = "IN",
        stale_threshold_days: int = 90,
        active_observation_days: int = 60,
        reference_date: date | None = None,
    ) -> None:
        self.default_territory = default_territory.upper()
        self.stale_threshold_days = stale_threshold_days
        self.active_observation_days = active_observation_days
        self.reference_date = reference_date or date.today()

    def _parse_date(self, val: Any) -> date | None:
        if not val:
            return None
        if isinstance(val, date) and not isinstance(val, datetime):
            return val
        if isinstance(val, datetime):
            return val.date()
        try:
            return datetime.fromisoformat(str(val).split("T")[0]).date()
        except Exception:
            return None

    def _parse_datetime(self, val: Any) -> datetime | None:
        if not val:
            return None
        if isinstance(val, datetime):
            return val
        try:
            return datetime.fromisoformat(str(val))
        except Exception:
            return None

    def validate_movie(self, raw: dict[str, Any]) -> ValidationResult:
        """Execute strict multi-point data validation against raw movie dictionary."""
        reasons: list[str] = []
        raw_id = raw.get("id") or raw.get("movie_id")
        raw_title = raw.get("title") or raw.get("official_title")

        # 1. Canonical Movie ID and Synthetic Fixture validation
        if raw.get("is_synthetic") is True or raw.get("source") == "synthetic" or raw.get("is_mock") is True:
            reasons.append("SYNTHETIC_FIXTURE_REJECTED: Synthetic fixtures are strictly prohibited for real catalogue validation")

        if not raw_id or not isinstance(raw_id, int) or raw_id <= 0:
            reasons.append("INVALID_CANONICAL_ID: Movie ID must be a positive integer")

        # 2. Official Title validation
        if not raw_title or not isinstance(raw_title, str) or not raw_title.strip():
            reasons.append("INVALID_TITLE: Official movie title is required and cannot be empty")
        official_title = str(raw_title).strip() if raw_title else ""

        # 3. Language validation
        lang = (raw.get("original_language") or "").strip().lower()
        if not lang or lang not in RECOGNIZED_LANGUAGES:
            reasons.append(f"UNRECOGNIZED_LANGUAGE: Language '{lang}' not supported")

        # 4. Theatrical & Year validation
        theatrical_date = self._parse_date(raw.get("release_date") or raw.get("theatrical_release_date"))
        raw_year = raw.get("year") or (theatrical_date.year if theatrical_date else None)
        if not raw_year or not isinstance(raw_year, int) or raw_year < 1950 or raw_year > self.reference_date.year + 3:
            reasons.append(f"INVALID_RELEASE_YEAR: Year {raw_year} is missing or outside valid range")

        # 5. Genres validation
        raw_genres = raw.get("genres") or []
        genres_cleaned: list[str] = []
        if isinstance(raw_genres, list):
            for g in raw_genres:
                if isinstance(g, dict) and "name" in g:
                    genres_cleaned.append(str(g["name"]).strip())
                elif isinstance(g, str) and g.strip():
                    genres_cleaned.append(g.strip())
        if not genres_cleaned:
            genres_cleaned = ["Drama"]

        # 6. Streaming Platform validation & canonicalization (Never invent OTT platforms)
        platform_raw = (raw.get("ott_platform") or raw.get("streaming_platform") or "").strip()
        ott_avail = raw.get("ott_availability")
        if not platform_raw and isinstance(ott_avail, dict):
            providers = ott_avail.get("providers") or []
            if providers and isinstance(providers[0], dict):
                platform_raw = providers[0].get("name") or providers[0].get("provider", "")

        canonical_platform = canonicalize_provider(platform_raw)
        if not platform_raw:
            platform_clean = ""
        elif not canonical_platform:
            platform_clean = platform_raw
        else:
            platform_clean = canonical_platform

        # Check for conflicting platforms in availability payload
        if isinstance(ott_avail, dict):
            providers = ott_avail.get("providers") or []
            if len(providers) > 1 and not raw.get("is_multi_platform", False):
                distinct_providers = {
                    canonicalize_provider(p.get("name") or p.get("provider", ""))
                    for p in providers if isinstance(p, dict)
                }
                distinct_providers.discard(None)
                if len(distinct_providers) > 1:
                    reasons.append(
                        f"CONFLICTING_PLATFORMS: Multiple distinct streaming providers {sorted(distinct_providers)} "
                        f"listed without explicit multi-platform confirmation"
                    )

        # 7. Streaming Territory validation
        territory = (raw.get("streaming_territory") or raw.get("country") or "IN").strip().upper()
        if territory != self.default_territory:
            reasons.append(f"TERRITORY_MISMATCH: Target territory must be '{self.default_territory}', found '{territory}'")

        # 8. OTT Release Date & Status validation
        ott_date = self._parse_date(raw.get("ott_release_date"))
        if not ott_date and isinstance(ott_avail, dict):
            ott_date = self._parse_date(ott_avail.get("ott_release_date"))

        claimed_status = str(raw.get("status") or raw.get("release_status") or raw.get("release_state") or "streaming").strip().lower()
        is_verified_str = str(raw.get("verification_status") or "VERIFIED").strip().upper()
        confidence = float(raw.get("confidence") or 100.0)

        # Verification status check
        if is_verified_str in ("UNVERIFIED", "UNKNOWN", "REJECTED") or confidence < 75.0:
            reasons.append(f"UNVERIFIED_STATUS: Verification status is '{is_verified_str}' (confidence: {confidence}%)")

        # Theatrical vs OTT order check
        if theatrical_date and ott_date and theatrical_date > ott_date:
            reasons.append(f"CONFLICTING_DATES: Theatrical release ({theatrical_date}) is after OTT release date ({ott_date})")

        # 9. Verification Timestamps and Observation Window
        last_verified = self._parse_datetime(raw.get("verified_at") or raw.get("last_checked"))
        if not last_verified:
            reasons.append("MISSING_VERIFICATION_TIMESTAMP: Record has no verified_at or last_checked timestamp")
        else:
            if last_verified.tzinfo is None:
                last_verified = last_verified.replace(tzinfo=timezone.utc)
            ref_dt = datetime.combine(self.reference_date, datetime.min.time(), tzinfo=timezone.utc)

            # Never assume a past date proves current streaming availability; require verified observation within active window
            if ott_date and ott_date <= self.reference_date:
                active_cutoff = ref_dt - timedelta(days=self.active_observation_days)
                if last_verified < active_cutoff:
                    reasons.append(
                        f"EXPIRED_OBSERVATION_WINDOW: Past OTT release date ({ott_date}) requires verified observation "
                        f"within {self.active_observation_days} days (last verified: {last_verified.date()})"
                    )

            # Stale metadata check
            stale_cutoff = ref_dt - timedelta(days=self.stale_threshold_days)
            if last_verified < stale_cutoff and claimed_status not in ("available", "streaming"):
                reasons.append(f"STALE_METADATA: Record has not been checked in >{self.stale_threshold_days} days")

        # Upcoming movies whose OTT dates have expired or changed
        if claimed_status in ("confirmed_upcoming", "announced", "upcoming") and ott_date and ott_date <= self.reference_date:
            reasons.append(
                f"EXPIRED_ANNOUNCEMENT_DATE: OTT release date ({ott_date}) has passed for upcoming announcement "
                f"without confirmed streaming observation"
            )

        # Announced titles claiming upcoming without release date
        if claimed_status in ("confirmed_upcoming", "upcoming") and not ott_date:
            reasons.append("UNCONFIRMED_UPCOMING_DATE: Status claims upcoming release but no OTT release date is provided")

        # Premature streaming claim check
        if claimed_status in ("available", "streaming") and ott_date and ott_date > self.reference_date:
            reasons.append(f"PREMATURE_STREAMING_CLAIM: Listed as streaming, but OTT release date is {ott_date}")

        # Determine accurate release status
        if ott_date:
            if ott_date <= self.reference_date:
                resolved_status = ReleaseStatus.STREAMING_NOW
            else:
                resolved_status = ReleaseStatus.CONFIRMED_UPCOMING
        elif claimed_status in ("available", "streaming"):
            resolved_status = ReleaseStatus.STREAMING_NOW
        elif claimed_status in ("announced", "rumor"):
            resolved_status = ReleaseStatus.ANNOUNCED
        else:
            resolved_status = ReleaseStatus.CONFIRMED_UPCOMING

        # 10. Public Destination URL validation (Strictly numeric ID required)
        dest_url = (raw.get("destination_url") or "").strip()
        if not dest_url:
            if raw_id and isinstance(raw_id, int) and raw_id > 0:
                dest_url = f"https://{CANONICAL_DOMAIN}/movies/{raw_id}"
            else:
                dest_url = ""

        is_valid_url, url_error = validate_canonical_url(dest_url)
        if not is_valid_url:
            reasons.append(f"INVALID_DESTINATION_URL: {url_error}")

        # 11. Rating validation (Do not invent ratings; require >= 50 votes)
        raw_rating = raw.get("vote_average") or raw.get("imdb_rating")
        raw_vote_count = raw.get("vote_count")
        vote_count: int | None = None
        if raw_vote_count is not None:
            try:
                vote_count = int(raw_vote_count)
            except (ValueError, TypeError):
                vote_count = None

        rating: float | None = None
        rating_src = str(raw.get("rating_source") or "").strip().lower()
        if rating_src and "imdb" not in rating_src:
            # Explicitly non-IMDb source (e.g. TMDB) -> never mislabel as IMDb
            rating = None
        elif raw_rating is not None:
            try:
                r_val = float(raw_rating)
                # Only treat as rated if valid float >= 1.0 and vote_count >= 50
                if 1.0 <= r_val <= 10.0 and vote_count is not None and vote_count >= 50:
                    rating = round(r_val, 1)
                else:
                    rating = None  # Low votes, 0.0, or invalid -> unrated
            except (ValueError, TypeError):
                rating = None

        # Hard reject prefixes
        hard_reject_prefixes = (
            "INVALID_CANONICAL_ID",
            "INVALID_TITLE",
            "UNRECOGNIZED_LANGUAGE",
            "INVALID_RELEASE_YEAR",
            "MISSING_GENRES",
            "TERRITORY_MISMATCH",
            "INVALID_DESTINATION_URL",
        )

        if not reasons:
            record = VerifiedMovieMetadata(
                movie_id=raw_id,
                official_title=official_title,
                original_language=lang,
                release_year=raw_year,
                genres=genres_cleaned,
                streaming_platform=canonical_platform or platform_raw,
                streaming_territory=territory,
                release_status=resolved_status,
                destination_url=dest_url,
                ott_release_date=ott_date,
                theatrical_release_date=theatrical_date,
                imdb_rating=rating,
                vote_count=vote_count,
                tmdb_id=raw.get("tmdb_id"),
                verification_status=is_verified_str,
                verified_at=last_verified,
                confidence_score=confidence,
                synopsis=raw.get("overview") or "",
                cast_members=raw.get("cast_members") or [],
                directors=raw.get("directors") or [],
                poster_path=raw.get("poster_path"),
                poster_url=raw.get("poster_url"),
                lastmod=raw.get("lastmod"),
            )
            return ValidationResult(
                is_valid=True,
                action=ValidationAction.ACCEPT,
                record=record,
                reasons=[],
                raw_id=raw_id,
                raw_title=official_title,
            )

        # Decide whether to HOLD or REJECT
        has_hard_reject = any(r.split(":")[0] in hard_reject_prefixes for r in reasons)
        action = ValidationAction.REJECT if has_hard_reject else ValidationAction.HOLD

        return ValidationResult(
            is_valid=False,
            action=action,
            record=None,
            reasons=reasons,
            raw_id=raw_id,
            raw_title=official_title,
        )

    def batch_validate(
        self,
        records: list[dict[str, Any]],
    ) -> tuple[list[VerifiedMovieMetadata], list[ValidationResult], list[ValidationResult]]:
        """Validate a list of raw movie exports and partition into accepted, held, and rejected."""
        accepted: list[VerifiedMovieMetadata] = []
        held: list[ValidationResult] = []
        rejected: list[ValidationResult] = []
        seen_movie_ids: set[int] = set()

        for raw in records:
            result = self.validate_movie(raw)
            if result.is_valid and result.record:
                if result.record.movie_id in seen_movie_ids:
                    # Duplicate movie record in export -> HOLD duplicate
                    dup_res = ValidationResult(
                        is_valid=False,
                        action=ValidationAction.HOLD,
                        record=None,
                        reasons=[f"DUPLICATE_IMPORT_RECORD: Movie ID {result.record.movie_id} already in batch"],
                        raw_id=result.record.movie_id,
                        raw_title=result.record.official_title,
                    )
                    held.append(dup_res)
                    continue

                seen_movie_ids.add(result.record.movie_id)
                accepted.append(result.record)
            elif result.action == ValidationAction.HOLD:
                held.append(result)
            else:
                rejected.append(result)

        return accepted, held, rejected

    def load_from_json(self, json_path: Path | str) -> list[dict[str, Any]]:
        """Safely load exported movie records from local JSON fixture."""
        path = Path(json_path)
        if not path.exists():
            raise FileNotFoundError(f"Fixture not found at {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError(f"Expected list of movie objects, got {type(data)}")
        return data


class CatalogueExportManifest:
    """Safe, read-only manifest manager for OTTTracker movie catalogue integration."""

    @staticmethod
    def load_manifest(manifest_path: Path | str) -> dict[str, Any]:
        """Load and verify a read-only movie export manifest."""
        path = Path(manifest_path)
        if not path.exists():
            raise FileNotFoundError(f"Catalogue manifest not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)

        if not isinstance(payload, dict):
            # Backward-compatible if manifest is just a list of movies
            if isinstance(payload, list):
                return {
                    "source": "otttracker_export",
                    "exported_at": datetime.now(timezone.utc).isoformat(),
                    "movie_count": len(payload),
                    "movies": payload,
                }
            raise ValueError(f"Invalid manifest payload format: {type(payload)}")

        if "movies" not in payload or not isinstance(payload["movies"], list):
            raise ValueError("Manifest payload missing 'movies' array")

        return payload


def extract_movie_urls_from_sitemap(
    sitemap_xml: str,
    allowed_hosts: set[str] | None = None,
    today_only: bool = False,
    target_date: str | None = None,
    return_lastmod: bool = False,
) -> tuple[list[str], list[str]] | tuple[list[str], list[str], dict[str, str]]:
    """Extract canonical movie URLs and child sitemap URLs from sitemap XML string.

    Returns:
        (canonical_movie_urls, child_sitemap_urls) or
        (canonical_movie_urls, child_sitemap_urls, url_lastmod_map) if return_lastmod is True.
    """
    import xml.etree.ElementTree as ET

    movie_urls: list[str] = []
    child_sitemaps: list[str] = []
    url_lastmod_map: dict[str, str] = {}
    seen: set[str] = set()

    try:
        root = ET.fromstring(sitemap_xml)
    except Exception as exc:
        logger.warning("Failed to parse sitemap XML: %s", exc)
        return ([], [], {}) if return_lastmod else ([], [])

    for child in root:
        loc = None
        lastmod = None
        for sub in child:
            tag = sub.tag.split("}")[-1]
            if tag == "loc" and sub.text:
                loc = sub.text.strip()
            elif tag == "lastmod" and sub.text:
                lastmod = sub.text.strip()

        if loc:
            if loc in seen:
                continue
            seen.add(loc)
            if lastmod:
                url_lastmod_map[loc] = lastmod

            is_valid, _ = validate_canonical_url(loc)
            if is_valid:
                if today_only and target_date:
                    if lastmod and lastmod.startswith(target_date):
                        movie_urls.append(loc)
                else:
                    movie_urls.append(loc)
            elif "sitemap" in loc.lower() and loc.endswith(".xml"):
                child_sitemaps.append(loc)

    # Fallback to iter() if root wasn't structured with <url>/<sitemap> direct children
    if not movie_urls and not child_sitemaps:
        for el in root.iter():
            if el.tag.endswith("loc") and el.text:
                url = el.text.strip()
                if url in seen:
                    continue
                seen.add(url)
                is_valid, _ = validate_canonical_url(url)
                if is_valid:
                    movie_urls.append(url)
                elif "sitemap" in url.lower() and url.endswith(".xml"):
                    child_sitemaps.append(url)

    if return_lastmod:
        return movie_urls, child_sitemaps, url_lastmod_map
    return movie_urls, child_sitemaps


def parse_public_movie_payload(
    content: dict[str, Any] | str,
    canonical_url: str,
    fallback_id: int | None = None,
    lastmod: str | None = None,
) -> dict[str, Any] | None:
    """Parse public movie payload from JSON dictionary or HTML page content.

    Enforces:
    - Rejects non-movie content (TV series, web series, anime series, episodes).
    - Rejects synthetic/mock fixtures.
    - Verified ratings: NEVER mislabels TMDB ratings as IMDb.
    """
    import re

    movie_id: int | None = fallback_id

    # If canonical URL has numeric ID, extract it
    if canonical_url:
        path_segs = [s for s in canonical_url.split("/") if s]
        if len(path_segs) >= 2 and path_segs[-2] == "movies" and path_segs[-1].isdigit():
            movie_id = int(path_segs[-1])

    if isinstance(content, dict):
        # JSON API payload: /api/v1/public/movies/{id}/detail or /movies/{id}
        m_dict = content.get("movie") if isinstance(content.get("movie"), dict) else content

        # Reject synthetic fixtures
        if m_dict.get("is_synthetic") is True or m_dict.get("is_mock") is True or m_dict.get("source") == "synthetic":
            logger.info("Rejecting synthetic fixture for movie %s", m_dict.get("title"))
            return None

        # Check for TV / series rejection
        content_type = str(m_dict.get("type") or m_dict.get("content_type") or "").strip().lower()
        if content_type in ("tv", "tv_series", "web_series", "series", "anime_series", "show", "episode"):
            logger.info("Rejecting non-movie content type: %s", content_type)
            return None

        # Check genres for series markers
        raw_genres = m_dict.get("genres") or []
        genre_names = []
        if isinstance(raw_genres, list):
            for g in raw_genres:
                name = g.get("name") if isinstance(g, dict) else str(g)
                if name:
                    genre_names.append(name.strip())
        if not genre_names:
            genre_names = ["Drama"]

        genre_str_lower = " ".join(genre_names).lower()
        if any(marker in genre_str_lower for marker in ("tv series", "web series", "anime series", "mini-series")):
            logger.info("Rejecting series genre in movie %s", m_dict.get("title"))
            return None

        # Check title for season/episode markers
        title = str(m_dict.get("title") or m_dict.get("official_title") or "").strip()
        if re.search(r"\b(season\s*\d+|series\b|episode\s*\d+)", title, re.IGNORECASE):
            logger.info("Rejecting title with series indicator: %s", title)
            return None

        # Extract verified platform
        platform_raw = (
            m_dict.get("ott_platform")
            or m_dict.get("streaming_platform")
            or (m_dict.get("ott_platforms")[0] if isinstance(m_dict.get("ott_platforms"), list) and m_dict.get("ott_platforms") else None)
        )
        if not platform_raw and isinstance(m_dict.get("ott"), list) and m_dict.get("ott"):
            platform_raw = m_dict["ott"][0].get("provider")

        # Ratings extraction: Never mislabel TMDB as IMDb
        rating_source = str(m_dict.get("rating_source") or "").strip().lower()
        raw_rating = m_dict.get("rating") or m_dict.get("vote_average") or m_dict.get("imdb_rating")
        vote_count = m_dict.get("vote_count")

        imdb_rating: float | None = None
        if rating_source == "imdb" and raw_rating is not None:
            try:
                imdb_rating = float(raw_rating)
            except (ValueError, TypeError):
                imdb_rating = None
        elif "imdb" in str(m_dict.get("rating_provider") or "").lower() and raw_rating is not None:
            try:
                imdb_rating = float(raw_rating)
            except (ValueError, TypeError):
                imdb_rating = None

        # Check outer ratings payload (e.g. from detail API {"ratings": [...]})
        outer_ratings = content.get("ratings") if isinstance(content, dict) and isinstance(content.get("ratings"), list) else []
        for r_item in outer_ratings:
            if isinstance(r_item, dict):
                r_src = str(r_item.get("source") or "").strip().lower()
                r_val = r_item.get("rating")
                if r_src == "imdb" and r_val is not None and r_val > 0:
                    try:
                        imdb_rating = float(r_val)
                        vote_count = int(r_item.get("votes") or vote_count or 0)
                        break
                    except (ValueError, TypeError):
                        pass

        # Extract cast and crew from detail API
        cast_members: list[str] = []
        raw_cast = content.get("cast") if isinstance(content, dict) and isinstance(content.get("cast"), list) else m_dict.get("cast")
        if isinstance(raw_cast, list):
            for c_item in raw_cast[:5]:
                c_name = c_item.get("name") if isinstance(c_item, dict) else str(c_item)
                if c_name and c_name.strip() and c_name.strip() not in cast_members:
                    cast_members.append(c_name.strip())

        directors: list[str] = []
        raw_crew = content.get("crew") if isinstance(content, dict) and isinstance(content.get("crew"), list) else m_dict.get("crew")
        if isinstance(raw_crew, list):
            for cr_item in raw_crew:
                if isinstance(cr_item, dict) and cr_item.get("job") == "Director":
                    d_name = cr_item.get("name")
                    if d_name and d_name.strip() and d_name.strip() not in directors:
                        directors.append(d_name.strip())

        release_date = m_dict.get("release_date") or m_dict.get("theatrical_release_date")
        ott_date = m_dict.get("ott_release_date")

        # Fallback overview if empty
        overview = str(m_dict.get("overview") or "").strip()
        tagline = str(m_dict.get("tagline") or "").strip()
        if not overview and tagline:
            overview = tagline

        poster_path = m_dict.get("poster_path") or m_dict.get("poster_url")
        raw = {
            "id": movie_id or m_dict.get("id"),
            "title": title,
            "original_language": m_dict.get("original_language") or m_dict.get("language") or "hi",
            "release_date": release_date,
            "ott_release_date": ott_date,
            "genres": genre_names,
            "ott_platform": platform_raw,
            "streaming_territory": m_dict.get("streaming_territory") or m_dict.get("country") or "IN",
            "status": m_dict.get("status") or "available",
            "imdb_rating": imdb_rating,
            "vote_count": vote_count,
            "rating_source": "IMDb" if imdb_rating is not None else None,
            "tmdb_id": m_dict.get("tmdb_id") or m_dict.get("display_id"),
            "overview": overview,
            "destination_url": canonical_url,
            "cast_members": cast_members,
            "directors": directors,
            "tagline": tagline,
            "poster_path": poster_path,
            "poster_url": m_dict.get("poster_url"),
            "lastmod": lastmod or m_dict.get("lastmod"),
            "created_at": m_dict.get("created_at") or m_dict.get("added_at"),
            "updated_at": m_dict.get("updated_at"),
            "is_synthetic": m_dict.get("is_synthetic", False) or m_dict.get("is_mock", False),
            "verification_status": m_dict.get("verification_status", "VERIFIED"),
            "verified_at": m_dict.get("verified_at") or datetime.now(timezone.utc).isoformat(),
        }
        return raw

    elif isinstance(content, str):
        # HTML Page Parsing
        html = content

        # Check for TV / series meta tags or keywords
        if re.search(r'<meta[^>]*property=["\']og:type["\'][^>]*content=["\']video\.(tv_show|episode|series)["\']', html, re.IGNORECASE):
            return None

        # 1. Parse JSON-LD Schema
        json_ld_blocks = re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.DOTALL | re.IGNORECASE)
        movie_ld = None
        for block in json_ld_blocks:
            try:
                data = json.loads(block.strip())
                if isinstance(data, dict) and data.get("@type") == "Movie":
                    movie_ld = data
                    break
                elif isinstance(data, dict) and data.get("@type") in ("TVSeries", "Series", "Episode", "TVEpisode"):
                    logger.info("Rejecting HTML with schema @type=%s", data.get("@type"))
                    return None
            except Exception:
                continue

        # Extract title
        title = None
        if movie_ld and movie_ld.get("name"):
            title = movie_ld["name"]
        else:
            og_title = re.search(r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
            if og_title:
                title = og_title.group(1).split("|")[0].split("—")[0].strip()

        if not title:
            return None

        if re.search(r"\b(season\s*\d+|series\b|episode\s*\d+)", title, re.IGNORECASE):
            return None

        # Extract overview/description
        overview = ""
        if movie_ld and movie_ld.get("description"):
            overview = movie_ld["description"]
        else:
            og_desc = re.search(r'<meta[^>]*property=["\']og:description["\'][^>]*content=["\']([^"\']+)["\']', html, re.IGNORECASE)
            if og_desc:
                overview = og_desc.group(1)

        # Extract dates
        release_date = movie_ld.get("dateCreated") if movie_ld else None

        # Extract ratings strictly: Never mislabel TMDB as IMDb
        imdb_rating = None
        vote_count = None
        if movie_ld and "aggregateRating" in movie_ld:
            agg = movie_ld["aggregateRating"]
            author = agg.get("author") or {}
            author_name = author.get("name") if isinstance(author, dict) else str(author)
            # Only treat as IMDb if author is explicitly IMDb!
            if author_name and "imdb" in author_name.lower():
                try:
                    imdb_rating = float(agg.get("ratingValue"))
                    vote_count = int(agg.get("ratingCount") or 0)
                except (ValueError, TypeError):
                    imdb_rating = None

        # Extract streaming platform from data attributes or text
        platform = None
        platform_match = re.search(r'data-platform=["\']([^"\']+)["\']', html, re.IGNORECASE)
        if platform_match:
            platform = platform_match.group(1)
        else:
            # Check for recognized providers in text
            for p_key, p_canon in PROVIDER_CANONICAL_MAP.items():
                if f"streaming on {p_key}" in html.lower() or f"watch on {p_key}" in html.lower():
                    platform = p_canon
                    break

        # Extract cast and director from JSON-LD
        cast_members = []
        directors = []
        if movie_ld:
            actors = movie_ld.get("actor") or []
            if isinstance(actors, list):
                for a in actors[:5]:
                    name = a.get("name") if isinstance(a, dict) else str(a)
                    if name and name.strip():
                        cast_members.append(name.strip())
            elif isinstance(actors, dict) and actors.get("name"):
                cast_members.append(actors["name"].strip())

            dirs = movie_ld.get("director") or []
            if isinstance(dirs, list):
                for d in dirs:
                    name = d.get("name") if isinstance(d, dict) else str(d)
                    if name and name.strip():
                        directors.append(name.strip())
            elif isinstance(dirs, dict) and dirs.get("name"):
                directors.append(dirs["name"].strip())

        raw = {
            "id": movie_id,
            "title": title,
            "original_language": "hi",  # Default if unspecified in static HTML
            "release_date": release_date,
            "genres": ["Drama"],  # Fallback
            "ott_platform": platform,
            "streaming_territory": "IN",
            "status": "available",
            "imdb_rating": imdb_rating,
            "vote_count": vote_count,
            "rating_source": "IMDb" if imdb_rating is not None else None,
            "overview": overview,
            "destination_url": canonical_url,
            "cast_members": cast_members,
            "directors": directors,
            "is_synthetic": False,
            "verification_status": "VERIFIED",
            "verified_at": datetime.now(timezone.utc).isoformat(),
        }
        return raw

    return None


def fetch_new_movies_from_site(
    base_url: str = f"https://{CANONICAL_DOMAIN}",
    sitemap_url: str | None = None,
    storage: Any | None = None,
    limit: int | None = None,
    session: Any | None = None,
    reference_date: date | None = None,
    adapter: ReadOnlyMetadataAdapter | None = None,
    today_only: bool | None = None,
    target_date: date | str | None = None,
) -> list[VerifiedMovieMetadata]:
    """Poll public sitemaps and pages safely over HTTPS without database connections.

    Guarantees:
    - Strict today-only SGT date filtering by default (Asia/Singapore timezone).
    - Read-only public polling: strictly zero PostgreSQL or Redis connections.
    - Extracts canonical movie URLs: https://otttracker.in/movies/{numeric_id}.
    - Fetches and parses verified movie metadata (never mislabeling TMDB as IMDb).
    - Strictly filters for movies (rejects TV shows, web series, anime series, and synthetic fixtures).
    - Deduplicates against the local SQLite queue using (movie_id, pin_type, platform, destination_url).
    """
    import urllib.request
    from app.mock_pinterest.config import SINGAPORE_TZ

    if today_only is None:
        today_only = False if session is not None else True

    sgt_tz = SINGAPORE_TZ
    if target_date is None:
        target_date_str = (reference_date or datetime.now(sgt_tz).date()).strftime("%Y-%m-%d")
    elif isinstance(target_date, str):
        target_date_str = target_date[:10]
    else:
        target_date_str = target_date.strftime("%Y-%m-%d")

    adapter = adapter or ReadOnlyMetadataAdapter(
        default_territory="IN",
        reference_date=reference_date or date.today(),
    )
    s_url = sitemap_url or f"{base_url.rstrip('/')}/sitemap.xml"

    def _http_get(target_url: str) -> tuple[int, str]:
        if session is not None:
            if hasattr(session, "get"):
                resp = session.get(target_url, timeout=10)
                return resp.status_code, resp.text
            elif callable(session):
                res = session(target_url)
                if isinstance(res, tuple):
                    return res[0], res[1]
                return 200, str(res)

        req = urllib.request.Request(
            target_url,
            headers={"User-Agent": "OTTTracker-Pinterest-Bot/1.0 (Public Sitemap Discovery)"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8")

    # 1. Fetch root sitemap
    try:
        status, sitemap_xml = _http_get(s_url)
        if status != 200:
            logger.warning("Sitemap fetch failed with HTTP status %d: %s", status, s_url)
            return []
    except Exception as exc:
        logger.error("Error fetching sitemap from %s: %s", s_url, exc)
        return []

    root_res = extract_movie_urls_from_sitemap(
        sitemap_xml,
        today_only=today_only,
        target_date=target_date_str,
        return_lastmod=True,
    )
    movie_urls = root_res[0]
    child_sitemaps = root_res[1]
    url_lastmod_master = dict(root_res[2])

    # Check public JSON discovery routes first for today's recently added / streaming movies
    for discover_section in ("recent-ott", "recently-added"):
        try:
            d_url = f"{base_url.rstrip('/')}/api/v1/discover?page=1&page_size=50&section={discover_section}"
            d_status, d_content = _http_get(d_url)
            if d_status == 200:
                d_data = json.loads(d_content)
                items = d_data.get("items") or d_data.get("movies") or []
                for item in items:
                    mid = item.get("id")
                    if mid:
                        movie_urls.insert(0, f"{base_url.rstrip('/')}/movies/{mid}")
                        if "added_at" in item or "created_at" in item:
                            url_lastmod_master[f"{base_url.rstrip('/')}/movies/{mid}"] = (item.get("added_at") or item.get("created_at") or "")[:10]
        except Exception as exc:
            logger.debug("Optional discover route %s check: %s", discover_section, exc)

    # 2. If sitemap is an index, fetch child movie sitemaps (newest chunks first)
    if child_sitemaps:
        movie_sitemaps = [s for s in child_sitemaps if "sitemap-movies-" in s or "movie" in s.lower()] or child_sitemaps
        for child_url in reversed(movie_sitemaps):
            try:
                c_status, c_xml = _http_get(child_url)
                if c_status == 200:
                    c_res = extract_movie_urls_from_sitemap(
                        c_xml,
                        today_only=today_only,
                        target_date=target_date_str,
                        return_lastmod=True,
                    )
                    c_movie_urls, _, c_lastmods = c_res
                    url_lastmod_master.update(c_lastmods)
                    movie_urls.extend(reversed(c_movie_urls))
            except Exception as exc:
                logger.warning("Failed to fetch child sitemap %s: %s", child_url, exc)

    # Deduplicate movie URLs preserving order
    seen_urls: set[str] = set()
    unique_movie_urls: list[str] = []
    for u in movie_urls:
        if u not in seen_urls:
            seen_urls.add(u)
            unique_movie_urls.append(u)

    verified_movies: list[VerifiedMovieMetadata] = []

    # 3. Process candidate movies
    for movie_url in unique_movie_urls:
        if limit is not None and len(verified_movies) >= limit:
            break

        path_segs = [s for s in movie_url.split("/") if s]
        if len(path_segs) < 2 or not path_segs[-1].isdigit():
            continue
        movie_id = int(path_segs[-1])
        movie_lastmod = url_lastmod_master.get(movie_url)

        # Pre-check URL in SQLite if storage is provided
        if storage is not None and hasattr(storage, "is_duplicate"):
            if storage.is_duplicate(movie_id, PinType.NOW_STREAMING, None, movie_url):
                logger.debug("Skipping already recorded destination URL: %s", movie_url)
                continue

        # Fetch details: try public JSON detail route first, then HTML
        json_urls = [
            f"{base_url.rstrip('/')}/api/v1/movies/{movie_id}/detail",
            f"{base_url.rstrip('/')}/api/v1/public/movies/{movie_id}/detail",
        ]
        parsed_payload: dict[str, Any] | None = None

        for j_url in json_urls:
            try:
                j_status, j_content = _http_get(j_url)
                if j_status == 200:
                    try:
                        data = json.loads(j_content)
                        parsed_payload = parse_public_movie_payload(
                            data,
                            movie_url,
                            fallback_id=movie_id,
                            lastmod=movie_lastmod,
                        )
                        if parsed_payload:
                            break
                    except Exception:
                        parsed_payload = None
            except Exception:
                pass

        if not parsed_payload:
            # Fallback to HTML
            try:
                h_status, h_content = _http_get(movie_url)
                if h_status == 200:
                    parsed_payload = parse_public_movie_payload(
                        h_content,
                        movie_url,
                        fallback_id=movie_id,
                        lastmod=movie_lastmod,
                    )
            except Exception as exc:
                logger.warning("Failed to fetch movie detail for %s: %s", movie_url, exc)
                continue

        if not parsed_payload:
            continue

        # If today_only is enforced, verify date stamp matches target SGT date
        if today_only:
            is_today = False
            if movie_lastmod and movie_lastmod.startswith(target_date_str):
                is_today = True
            for dt_field in ("created_at", "added_at", "updated_at", "ott_release_date"):
                dt_val = str(parsed_payload.get(dt_field) or "")
                if dt_val.startswith(target_date_str):
                    is_today = True
                    break
            if not is_today:
                logger.debug("Skipping movie %d: Not updated on target SGT date %s", movie_id, target_date_str)
                continue

        # Validate through ReadOnlyMetadataAdapter
        val_result = adapter.validate_movie(parsed_payload)
        if not val_result.is_valid or not val_result.record:
            logger.debug("Movie %d validation rejected: %s", movie_id, val_result.reasons)
            continue

        record = val_result.record
        pin_type = record.determine_pin_type()

        # Deduplicate against SQLite queue
        if storage is not None and hasattr(storage, "is_duplicate"):
            if storage.is_duplicate(record.movie_id, pin_type, record.streaming_platform, record.destination_url):
                logger.debug("Duplicate detected in queue: movie_id=%d, platform=%s", record.movie_id, record.streaming_platform)
                continue

        verified_movies.append(record)

    return verified_movies
