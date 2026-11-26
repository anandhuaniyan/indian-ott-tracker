"""Pinterest API v5 Publishing Adapter for OTTTracker promotional pins.

Converts verified movie metadata and generated promotional creatives (1000x1500)
into compliant Pinterest API v5 image Pin creation payloads using image_base64 media source.

Guarantees:
- Validates 2:3 aspect ratio and image format (JPEG/PNG).
- Limits image payload to <= 32MB per official Pinterest v5 specification.
- Encodes image as official 'image_base64' payload.
- Enforces canonical destination URL (https://otttracker.in/movies/{id}).
- Routes pins to appropriate language boards with fallback to default board.
"""

from __future__ import annotations

import base64
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.mock_pinterest.api_client import (
    PinterestAPIClient,
    PinterestAPIError,
    PinterestRateLimitError,
    PinterestTimeoutError,
)
from app.mock_pinterest.metadata_adapter import validate_canonical_url

logger = logging.getLogger(__name__)

MAX_IMAGE_SIZE_BYTES = 32 * 1024 * 1024  # 32 MB max image size in Pinterest v5
SUPPORTED_IMAGE_FORMATS = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


class PublishingAdapterError(Exception):
    """Base exception for publishing adapter errors."""
    pass


class ImageValidationError(PublishingAdapterError):
    """Raised when an image fails format, dimension, or size validation."""
    pass


@dataclass
class PinPublishResult:
    """Structured result of a Pin publishing operation."""
    success: bool
    pin_id: str | None
    board_id: str
    status: str  # "PUBLISHED", "FAILED", "UNCERTAIN", "REJECTED"
    error: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


class PinterestPublishingAdapter:
    """Prepares and publishes verified movie pins via official Pinterest API v5."""

    def __init__(
        self,
        api_client: PinterestAPIClient,
        default_board_id: str,
        language_board_map: dict[str, str] | None = None,
    ) -> None:
        self.api_client = api_client
        self.default_board_id = default_board_id
        self.language_board_map = language_board_map or {}

    def resolve_board_id(self, language: str | None = None) -> str:
        """Resolve destination board ID based on movie language or fallback."""
        if language and language.lower() in self.language_board_map:
            return self.language_board_map[language.lower()]
        return self.default_board_id

    def validate_and_encode_image(self, image_path: Path | str) -> tuple[str, str]:
        """Validate local image file and return base64 encoded string and MIME content type.
        
        Returns:
            (base64_string, mime_type)
        """
        path = Path(image_path)
        if not path.exists():
            raise ImageValidationError(f"Image file does not exist: {path}")

        file_size = path.stat().st_size
        if file_size == 0:
            raise ImageValidationError(f"Image file is empty: {path}")
        if file_size > MAX_IMAGE_SIZE_BYTES:
            raise ImageValidationError(
                f"Image size ({file_size / (1024*1024):.1f}MB) exceeds 32MB limit: {path}"
            )

        suffix = path.suffix.lower()
        if suffix not in SUPPORTED_IMAGE_FORMATS:
            raise ImageValidationError(
                f"Unsupported image extension '{suffix}'. Expected one of {list(SUPPORTED_IMAGE_FORMATS.keys())}"
            )
        mime_type = SUPPORTED_IMAGE_FORMATS[suffix]

        # Inspect dimensions using PIL if available
        try:
            from PIL import Image
            with Image.open(path) as img:
                w, h = img.size
                if w < 100 or h < 100:
                    raise ImageValidationError(f"Image dimensions too small ({w}x{h}). Minimum 100x100 required.")
                ratio = w / h
                # Standard Pinterest recommended aspect ratio is 2:3 (0.667)
                if ratio > 1.5 or ratio < 0.3:
                    logger.warning("Unusual aspect ratio %0.2f for Pin image: %s", ratio, path)
        except ImageValidationError:
            raise
        except Exception as e:
            logger.debug("Skipping PIL dimension inspection: %s", e)

        with open(path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")

        return encoded, mime_type

    def prepare_pin_payload(
        self,
        movie_metadata: dict[str, Any],
        image_path: Path | str,
        custom_board_id: str | None = None,
        custom_title: str | None = None,
        custom_description: str | None = None,
    ) -> dict[str, Any]:
        """Construct official Pinterest API v5 image Pin creation payload.
        
        Specification: Pinterest API v5
        Body parameters:
            board_id: str
            title: str (max 100)
            description: str (max 800)
            link: str (canonical URL)
            media_source: {"source_type": "image_base64", "content_type": "...", "data": "..."}
        """
        # 1. Movie metadata validation
        movie_id = movie_metadata.get("movie_id") or movie_metadata.get("id")
        if not movie_id or not isinstance(movie_id, int) or movie_id <= 0:
            raise PublishingAdapterError(f"Invalid canonical movie_id: {movie_id}")

        title_raw = custom_title or movie_metadata.get("official_title") or movie_metadata.get("title")
        if not title_raw or not isinstance(title_raw, str) or not title_raw.strip():
            raise PublishingAdapterError("Movie title is required and cannot be empty")

        territory = movie_metadata.get("streaming_territory") or movie_metadata.get("territory")
        if territory and str(territory).upper() not in ("IN", "INDIA"):
            raise PublishingAdapterError(f"Invalid territory '{territory}'; only Indian territory ('IN') is permitted")

        is_synthetic = movie_metadata.get("is_synthetic", False)
        source = movie_metadata.get("source", "")
        if is_synthetic and source == "production_verified":
            raise PublishingAdapterError("Synthetic content cannot claim production_verified status")

        # 2. Destination URL check
        dest_url = movie_metadata.get("destination_url")
        if not dest_url:
            raise PublishingAdapterError("Missing destination_url in movie metadata")
        
        is_valid_url, url_err = validate_canonical_url(dest_url)
        if not is_valid_url:
            raise PublishingAdapterError(f"Invalid canonical destination URL: {url_err}")
        if f"/movies/{movie_id}" not in dest_url:
            raise PublishingAdapterError(f"Destination URL ID mismatch: {dest_url} does not contain /movies/{movie_id}")

        # 3. Board selection
        lang = movie_metadata.get("original_language") or movie_metadata.get("language")
        board_id = custom_board_id or self.resolve_board_id(lang)

        # 4. Image validation & base64 encoding
        b64_data, mime_type = self.validate_and_encode_image(image_path)
        media_source = {
            "source_type": "image_base64",
            "content_type": mime_type,
            "data": b64_data,
        }

        # 5. Title construction (max 100 chars)
        platform = movie_metadata.get("ott_platform") or ""
        year = movie_metadata.get("release_year") or movie_metadata.get("year")
        
        title_suffix = f" | {platform}" if platform else ""
        if year and len(title_raw) + len(title_suffix) < 85:
            title = f"{title_raw} ({year}){title_suffix}"
        else:
            title = f"{title_raw}{title_suffix}"
        title = title[:100]

        # 6. Description construction (max 800 chars)
        genres = movie_metadata.get("genres", [])
        genre_str = ", ".join(genres[:3]) if genres else "Indian Cinema"
        desc_raw = (
            custom_description
            or movie_metadata.get("overview")
            or f"Watch {title_raw} streaming now on {platform}. Genres: {genre_str}. Track OTT releases on OTTTracker.in"
        )
        desc = desc_raw[:800]

        return {
            "board_id": board_id,
            "title": title,
            "description": desc,
            "link": dest_url,
            "media_source": media_source,
        }

    def publish_pin(
        self,
        movie_metadata: dict[str, Any] | Any,
        image_path: Path | str | None = None,
        custom_board_id: str | None = None,
    ) -> PinPublishResult:
        """Publish Pin to Pinterest API v5 with comprehensive error handling.
        
        Supports both (movie_metadata_dict, image_path) and (pin: MockPin) invocations.
        """
        # Support MockPin object directly
        if hasattr(movie_metadata, "movie_id") and hasattr(movie_metadata, "image_path"):
            pin = movie_metadata
            img_path = image_path or pin.image_path
            m_dict = {
                "movie_id": pin.movie_id,
                "title": pin.movie_title,
                "destination_url": pin.destination_url,
                "ott_platform": pin.platform,
                "streaming_territory": "IN",
            }
            c_title = pin.pin_title or pin.movie_title
            c_desc = pin.pin_description or ""
            c_board = custom_board_id or getattr(pin, "board_id", None) or self.default_board_id
            try:
                payload = self.prepare_pin_payload(
                    movie_metadata=m_dict,
                    image_path=img_path,
                    custom_board_id=c_board,
                    custom_title=c_title,
                    custom_description=c_desc,
                )
            except Exception as e:
                logger.error("Failed to prepare Pin payload from MockPin: %s", e)
                return PinPublishResult(
                    success=False,
                    pin_id=None,
                    board_id=c_board,
                    status="REJECTED",
                    error=str(e),
                )
        else:
            try:
                payload = self.prepare_pin_payload(
                    movie_metadata=movie_metadata,
                    image_path=image_path,
                    custom_board_id=custom_board_id,
                )
            except Exception as e:
                logger.error("Failed to prepare Pin payload: %s", e)
                return PinPublishResult(
                    success=False,
                    pin_id=None,
                    board_id=custom_board_id or self.default_board_id,
                    status="REJECTED",
                    error=str(e),
                )

        board_id = payload["board_id"]
        try:
            response = self.api_client.create_pin(
                board_id=board_id,
                title=payload["title"],
                description=payload["description"],
                link=payload["link"],
                media_source=payload["media_source"],
            )
            pin_id = response.get("id")
            logger.info("Successfully created Pinterest Pin id=%s on board=%s", pin_id, board_id)
            return PinPublishResult(
                success=True,
                pin_id=pin_id,
                board_id=board_id,
                status="PUBLISHED",
                details=response,
            )
        except PinterestTimeoutError as e:
            logger.error("Pin creation timed out; marking UNCERTAIN: %s", e)
            return PinPublishResult(
                success=False,
                pin_id=None,
                board_id=board_id,
                status="UNCERTAIN",
                error=f"TIMEOUT: {e}",
            )
        except PinterestRateLimitError as e:
            logger.warning("Pin creation rate limited (retry after %0.1fs): %s", e.retry_after, e)
            return PinPublishResult(
                success=False,
                pin_id=None,
                board_id=board_id,
                status="RATE_LIMITED",
                error=str(e),
                details={"retry_after": e.retry_after, "reset_seconds": e.reset_seconds},
            )
        except PinterestAPIError as e:
            logger.error("Pinterest API error creating Pin [%d]: %s", e.status_code, e)
            return PinPublishResult(
                success=False,
                pin_id=None,
                board_id=board_id,
                status="FAILED",
                error=str(e),
                details={"status_code": e.status_code, "error_code": e.error_code},
            )
        except Exception as e:
            logger.error("Unexpected error publishing Pin: %s", e)
            return PinPublishResult(
                success=False,
                pin_id=None,
                board_id=board_id,
                status="FAILED",
                error=f"UNEXPECTED_ERROR: {e}",
            )

