"""Mock Pinterest offline automation module for Phase 1B."""

from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.models import (
    MockMovie,
    MockPin,
    PinStatus,
    PinType,
)
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.ai_generator import LocalAIImageGenerator, GenerationMetrics
from app.mock_pinterest.duplicate_prevention import MockDuplicateDetector
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.client import (
    MockPinterestClient,
    MockPinterestAPIError,
    MockPinterestTimeoutError,
)
from app.mock_pinterest.scheduler import MockSingaporeScheduler
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    VerifiedMovieMetadata,
    fetch_new_movies_from_site,
)
from app.mock_pinterest.gemini_creative import (
    CreativeBrief,
    GeminiCreativeDirector,
)
from app.mock_pinterest.playwright_adapter import PlaywrightPublishingAdapter

__all__ = [
    "MockPinterestConfig",
    "MockMovie",
    "MockPin",
    "PinStatus",
    "PinType",
    "MockPinImageGenerator",
    "LocalAIImageGenerator",
    "GenerationMetrics",
    "MockDuplicateDetector",
    "MockPinterestStorage",
    "MockPinterestClient",
    "MockPinterestAPIError",
    "MockPinterestTimeoutError",
    "MockSingaporeScheduler",
    "MockPinterestAutomationService",
    "ReadOnlyMetadataAdapter",
    "VerifiedMovieMetadata",
    "fetch_new_movies_from_site",
    "CreativeBrief",
    "GeminiCreativeDirector",
    "PlaywrightPublishingAdapter",
]

