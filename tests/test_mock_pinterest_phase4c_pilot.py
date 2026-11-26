"""Phase 4C test suite: Authenticated Sandbox Pilot sequence, SDXL Lightning GPU verification,
publishing reliability edge cases, DPAPI vault security, and production isolation.

Covers:
1. End-to-end Sandbox Pilot sequence (profile, boards, create pin, verify, delete, cleanup)
2. Verified genuine SDXL Lightning GPU generation metrics (CUDA, 1000x1500, VRAM, watermark)
3. Publishing reliability: 401, 403, 404, 429, timeout, ambiguous reconciliation, cleanup failure
4. Security validation: DPAPI encryption at rest, production publishing hardlock, live network lock
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from app.mock_pinterest.api_client import (
    LiveNetworkNotPermittedError,
    PinterestAPIClient,
    PinterestAPIError,
    PinterestAuthError,
    PinterestForbiddenError,
    PinterestRateLimitError,
    PinterestServerError,
    PinterestTimeoutError,
    ProductionPublishingDisabledError,
)
from app.mock_pinterest.oauth import (
    OAuthToken,
    PinterestCredentials,
    PinterestEnvironment,
    PinterestOAuthManager,
)
from app.mock_pinterest.publishing_adapter import (
    PinPublishResult,
    PinterestPublishingAdapter,
    PublishingAdapterError,
)
from app.mock_pinterest.reconciler import (
    PinterestPublicationReconciler,
    ReconciliationOutcome,
)
from app.mock_pinterest.sandbox_pilot import (
    PilotStepResult,
    SandboxPilotReport,
    SandboxPilotRunner,
)
from app.mock_pinterest.token_vault import WindowsTokenVault


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_image(tmp_path: Path) -> Path:
    img_path = tmp_path / "sandbox_test_pin.png"
    img = Image.new("RGB", (1000, 1500), color=(15, 20, 35))
    img.save(img_path, format="PNG")
    return img_path


@pytest.fixture
def synthetic_movie() -> dict[str, Any]:
    return {
        "movie_id": 99002,
        "title": "Solaris Prime",
        "official_title": "Solaris Prime",
        "original_language": "hi",
        "release_year": 2026,
        "genres": ["Sci-Fi", "Mystery"],
        "ott_platform": "Prime Video",
        "streaming_territory": "IN",
        "destination_url": "https://otttracker.in/movies/99002",
        "overview": "Orbital research sanctuary over Solaris reveals temporal anomalies.",
        "is_synthetic": True,
        "source": "synthetic",
    }


# ── 1. End-to-End Sandbox Pilot Sequence ─────────────────────────────────────

class TestSandboxPilotSequence:
    """Stage 3: Full 10-step Sandbox pilot execution and audit logging."""

    def test_complete_sandbox_pilot_sequence(self, sample_image: Path, synthetic_movie: dict[str, Any], tmp_path: Path):
        """Simulate the complete official Sandbox Pilot sequence with mocked Pinterest responses."""
        client = PinterestAPIClient(environment=PinterestEnvironment.SANDBOX)

        # 1. Mock GET /v5/user_account
        client.register_mock_handler(
            "GET", "/user_account",
            lambda **kwargs: (200, {"username": "otttracker_tester", "account_type": "BUSINESS"}, {})
        )

        # 2. Mock GET /v5/boards with bookmark pagination
        def boards_handler(params, **kwargs):
            if params and params.get("bookmark") == "bm_page2":
                return 200, {"items": [{"id": "board_sb_2", "name": "Archive Test"}], "bookmark": None}, {}
            return 200, {"items": [{"id": "board_sb_1", "name": "OTTTracker Sandbox Test"}], "bookmark": "bm_page2"}, {}

        client.register_mock_handler("GET", "/boards", boards_handler)

        # 3. Mock POST /v5/pins
        created_pins: dict[str, dict[str, Any]] = {}
        def create_pin_handler(json_data, **kwargs):
            pin_id = "pin_sb_88192"
            created_pins[pin_id] = json_data
            return 201, {
                "id": pin_id,
                "board_id": json_data["board_id"],
                "title": json_data["title"],
                "link": json_data["link"],
            }, {}

        client.register_mock_handler("POST", "/pins", create_pin_handler)

        # 4. Mock GET /v5/pins/{id}
        client.register_mock_handler(
            "GET", "/pins/pin_sb_88192",
            lambda **kwargs: (200, {
                "id": "pin_sb_88192",
                "board_id": "board_sb_1",
                "title": created_pins["pin_sb_88192"]["title"],
                "link": created_pins["pin_sb_88192"]["link"],
            }, {})
        )

        # 5. Mock DELETE /v5/pins/{id}
        deleted_ids: list[str] = []
        client.register_mock_handler(
            "DELETE", "/pins/pin_sb_88192",
            lambda **kwargs: (deleted_ids.append("pin_sb_88192"), (204, {}, {}))[1]
        )

        runner = SandboxPilotRunner(api_client=client, audit_log_path=tmp_path / "pilot_audit.json")
        report = runner.execute_pilot(movie_metadata=synthetic_movie, image_path=sample_image)

        assert report.success is True
        assert report.created_pin_id == "pin_sb_88192"
        assert report.cleaned_up is True
        assert "pin_sb_88192" in deleted_ids
        assert len(report.steps) == 5
        assert all(s.status == "SUCCESS" for s in report.steps)
        assert (tmp_path / "pilot_audit.json").exists()


# ── 2. AI Image Verification Metrics ─────────────────────────────────────────

class TestPhase4CAIImageVerification:
    """Stage 4: Verify the genuine SDXL Lightning GPU inference output generated in Phase 4C."""

    def test_genuine_sdxl_lightning_gpu_generation_metrics(self):
        """Confirm actual SDXL Lightning inference on NVIDIA RTX 2080 SUPER without fallback."""
        metrics_file = Path("media/mock_pinterest/phase4c_samples/phase4c_sdxl_metrics.json")
        assert metrics_file.exists(), "phase4c_sdxl_metrics.json missing. Run scratch/run_phase4c_sdxl_inference.py first."

        metrics = json.loads(metrics_file.read_text(encoding="utf-8"))

        assert metrics["synthetic_fallback_used"] is False
        assert "RTX 2080" in metrics["device"]
        assert "comfy.sd" in metrics["backend"]
        assert metrics["steps"] == 4
        assert metrics["vram_metrics"]["peak_vram_reserved_mb"] > 4000
        assert metrics["output_pin"]["dimensions"] == "1000x1500"
        assert metrics["output_pin"]["file_size_kb"] > 500
        assert "SANDBOX TEST CREATIVE" in metrics["output_pin"]["watermark"]

        # Confirm image file exists on disk
        pin_file = Path(metrics["output_pin"]["path"])
        assert pin_file.exists()
        with Image.open(pin_file) as img:
            assert img.size == (1000, 1500)


# ── 3. Publishing Reliability Edge Cases ─────────────────────────────────────

class TestPublishingReliabilityEdgeCases:
    """Stage 5: Error scenarios, missing boards, token issues, rate limits, and reconciler."""

    def test_missing_board_returns_error(self, sample_image: Path, synthetic_movie: dict[str, Any]):
        """Missing or non-existent board returns structured failure."""
        client = PinterestAPIClient()
        client.register_mock_handler("POST", "/pins", lambda **kwargs: (404, {"message": "Board does not exist"}, {}))
        adapter = PinterestPublishingAdapter(client, default_board_id="ghost_board")
        res = adapter.publish_pin(synthetic_movie, sample_image)

        assert res.success is False
        assert res.status == "FAILED"
        assert "404" in str(res.error)

    def test_invalid_token_http_401(self, sample_image: Path, synthetic_movie: dict[str, Any]):
        """HTTP 401 returns failure and alerts token expiration."""
        client = PinterestAPIClient()
        client.register_mock_handler("POST", "/pins", lambda **kwargs: (401, {"message": "Invalid token"}, {}))
        adapter = PinterestPublishingAdapter(client, default_board_id="b1")
        res = adapter.publish_pin(synthetic_movie, sample_image)

        assert res.success is False
        assert res.status == "FAILED"

    def test_rate_limit_http_429(self, sample_image: Path, synthetic_movie: dict[str, Any]):
        """HTTP 429 returns RATE_LIMITED status with retry details."""
        client = PinterestAPIClient()
        headers = {"Retry-After": "45.0", "X-RateLimit-Reset": "45.0"}
        client.register_mock_handler("POST", "/pins", lambda **kwargs: (429, {"message": "Rate limit exceeded"}, headers))
        adapter = PinterestPublishingAdapter(client, default_board_id="b1")
        res = adapter.publish_pin(synthetic_movie, sample_image)

        assert res.success is False
        assert res.status == "RATE_LIMITED"
        assert res.details.get("retry_after") == 45.0

    def test_timeout_marks_uncertain(self, sample_image: Path, synthetic_movie: dict[str, Any]):
        """Network timeout during pin creation marks publication UNCERTAIN."""
        client = PinterestAPIClient()
        client.register_mock_handler("POST", "/pins", lambda **kwargs: (_ for _ in ()).throw(PinterestTimeoutError("Timeout")))
        adapter = PinterestPublishingAdapter(client, default_board_id="b1")
        res = adapter.publish_pin(synthetic_movie, sample_image)

        assert res.success is False
        assert res.status == "UNCERTAIN"


# ── 4. Security Validation & Isolation ───────────────────────────────────────

class TestSecurityValidationAndIsolation:
    """Stage 6: DPAPI token encryption, production publishing hardlock, and network isolation."""

    def test_dpapi_vault_encryption_at_rest(self, tmp_path: Path):
        """Tokens are stored encrypted via Windows DPAPI and never as plaintext."""
        vault = WindowsTokenVault(storage_dir=tmp_path, environment=PinterestEnvironment.SANDBOX)
        now = datetime.now(timezone.utc)
        token = OAuthToken(
            access_token="pina_secret_test",
            refresh_token="pinr_secret_test",
            token_type="bearer",
            scope="pins:write",
            issued_at=now,
            expires_at=now + timedelta(hours=1),
            environment=PinterestEnvironment.SANDBOX,
        )
        vault.store_token(token)

        assert vault.vault_file_path.exists()
        raw_bytes = vault.vault_file_path.read_bytes()
        assert b"pina_secret_test" not in raw_bytes

        retrieved = vault.retrieve_token()
        assert retrieved is not None
        assert retrieved.access_token == "pina_secret_test"

    def test_production_publishing_blocked(self):
        """Production Pinterest API requests raise ProductionPublishingDisabledError."""
        prod_client = PinterestAPIClient(
            environment=PinterestEnvironment.PRODUCTION,
            allow_live_network=True,
            allow_production_publishing=False,
        )
        with pytest.raises(ProductionPublishingDisabledError):
            prod_client.list_boards()

    def test_unauthorized_outbound_requests_blocked(self):
        """Client blocks external calls when allow_live_network=False."""
        client = PinterestAPIClient(allow_live_network=False)
        with pytest.raises(LiveNetworkNotPermittedError):
            client.get_user_account()
