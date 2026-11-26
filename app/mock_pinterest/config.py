"""Configuration parameters for offline mock Pinterest automation."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import timedelta, timezone
from pathlib import Path


# Singapore is UTC+8 (no daylight saving time)
SINGAPORE_TZ = timezone(timedelta(hours=8), name="SGT")


@dataclass
class PinterestEnvironmentConfig:
    """Environment configuration strictly segregating Sandbox vs Production."""
    environment: str = "SANDBOX"  # "SANDBOX" or "PRODUCTION"
    client_id: str = ""
    client_secret: str = ""
    redirect_uri: str = "https://otttracker.in/auth/pinterest/callback"
    default_board_id: str = "sandbox_default_board"
    language_board_map: dict[str, str] = field(default_factory=dict)
    allow_live_network: bool = False
    production_publishing_enabled: bool = False  # Strict fail-safe: permanently False in dev

    @property
    def is_sandbox(self) -> bool:
        return self.environment.upper() == "SANDBOX"

    @property
    def is_production(self) -> bool:
        return self.environment.upper() == "PRODUCTION"

    @property
    def api_base_url(self) -> str:
        if self.is_production:
            return "https://api.pinterest.com/v5"
        return "https://api-sandbox.pinterest.com/v5"

    @property
    def queue_db_path(self) -> Path:
        env_suffix = self.environment.lower()
        return Path(f"data/mock_pinterest/{env_suffix}_queue.db")

    @property
    def audit_log_path(self) -> Path:
        env_suffix = self.environment.lower()
        return Path(f"media/mock_pinterest/logs/{env_suffix}_api_audit.jsonl")

    @property
    def allowed_domains(self) -> list[str]:
        if self.is_production:
            return ["api.pinterest.com"]
        return ["api-sandbox.pinterest.com"]

    @classmethod
    def load_from_env(cls, target_env: str = "SANDBOX") -> PinterestEnvironmentConfig:
        """Load credentials from environment variables for specified environment."""
        target = target_env.upper()
        prefix = f"PINTEREST_{target}_"
        return cls(
            environment=target,
            client_id=os.environ.get(f"{prefix}CLIENT_ID", ""),
            client_secret=os.environ.get(f"{prefix}CLIENT_SECRET", ""),
            redirect_uri=os.environ.get(
                f"{prefix}REDIRECT_URI", "https://otttracker.in/auth/pinterest/callback"
            ),
            default_board_id=os.environ.get(f"{prefix}DEFAULT_BOARD_ID", f"{target.lower()}_board"),
            allow_live_network=os.environ.get(f"{prefix}ALLOW_LIVE_NETWORK", "false").lower() == "true",
            production_publishing_enabled=False,  # Hardlocked
        )


@dataclass
class MockPinterestConfig:
    """Settings for mock Pinterest image generation and publication schedule."""

    # Dimensions: 1000 x 1500 px (standard 2:3 Pinterest vertical aspect ratio)
    image_width: int = 1000
    image_height: int = 1500

    # Batch and queue settings
    batch_size: int = 20
    refill_threshold: int = 25

    # Scheduling settings (Singapore Time - UTC+8)
    publication_interval_hours: int = 2
    max_publications_per_slot: int = 20
    max_publications_per_day: int = 240
    inter_pin_delay_min: float = 60.0
    inter_pin_delay_max: float = 90.0
    site_poll_interval_seconds: float = 900.0  # 15 minutes

    # Storage directory for mock images
    output_dir: Path = field(
        default_factory=lambda: Path("media/mock_pinterest").resolve()
    )

    # SQLite persistent storage
    db_path: Path = field(
        default_factory=lambda: Path("data/mock_pinterest/queue.db").resolve()
    )

    # Concurrency and lease settings
    lease_duration_seconds: float = 30.0
    generation_lock_timeout_seconds: float = 60.0

    # Mock API parameters
    api_timeout_seconds: float = 5.0
    api_max_retries: int = 3
    api_retry_backoff: float = 0.1  # Fast for tests/offline

    # Boards mock configuration
    default_board_id: str = "mock_board_ott_releases"
    default_board_name: str = "OTT Releases & Streaming Alerts"

    # Publishing transport and dual-stack switcher ("MOCK", "PLAYWRIGHT", "REST_API")
    transport: str = field(
        default_factory=lambda: os.environ.get("PINTEREST_TRANSPORT", "MOCK").upper()
    )
    allow_production_publishing: bool = field(
        default_factory=lambda: os.environ.get("ALLOW_PRODUCTION_PUBLISHING", "false").lower() == "true"
    )

    # Playwright browser automation configuration
    playwright_profile_dir: Path = field(
        default_factory=lambda: Path(
            os.environ.get(
                "PINTEREST_PLAYWRIGHT_PROFILE",
                r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile",
            )
        )
    )
    playwright_chrome_path: str = field(
        default_factory=lambda: os.environ.get(
            "PINTEREST_CHROME_PATH",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        )
    )
    playwright_target_board: str = field(
        default_factory=lambda: os.environ.get(
            "PINTEREST_TARGET_BOARD",
            "OTT Releases & Streaming Updates",
        )
    )


DEFAULT_CONFIG = MockPinterestConfig()

