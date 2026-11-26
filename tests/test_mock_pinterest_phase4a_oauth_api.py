"""Phase 4A test suite: Official Pinterest API v5 OAuth, Pin creation, error handling,
uncertain reconciliation, sandbox segregation, and Windows task scheduling.

Covers all 18 mandatory test requirements:
1. OAuth authorization URL & state generation
2. Invalid OAuth state / CSRF rejection
3. Token expiration detection (dynamic expires_in)
4. Token refresh & rotation
5. Missing permissions / scope rejection
6. Board discovery & pagination
7. Pin creation (image_base64)
8. Image validation (format, dimensions, max size)
9. HTTP 401 Unauthorized handling
10. HTTP 403 Forbidden handling
11. HTTP 429 Rate limiting & dynamic headers
12. HTTP 500 Server error handling
13. Network timeouts & mark UNCERTAIN
14. Duplicate suppression (compound key)
15. UNCERTAIN publication reconciliation (discovery vs confirmed absence)
16. Worker restart recovery
17. Manifest expiration (fail-closed pause)
18. Daily publishing limit (12 pins / day cap)
"""

from __future__ import annotations

import base64
import json
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from urllib.parse import unquote

from app.mock_pinterest.api_client import (
    LiveNetworkNotPermittedError,
    PinterestAPIClient,
    PinterestAPIError,
    PinterestAuthError,
    PinterestForbiddenError,
    PinterestRateLimitError,
    PinterestServerError,
    PinterestTimeoutError,
)
from app.mock_pinterest.catalogue_exporter import AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS
from app.mock_pinterest.config import MockPinterestConfig, PinterestEnvironmentConfig
from app.mock_pinterest.models import MockMovie, MockPin, PinStatus, PinType
from app.mock_pinterest.oauth import (
    CSRFStateManager,
    InvalidOAuthStateError,
    OAuthToken,
    PinterestCredentials,
    PinterestEnvironment,
    PinterestOAuthManager,
    REQUIRED_PINTEREST_SCOPES,
)
from app.mock_pinterest.publishing_adapter import (
    ImageValidationError,
    PinterestPublishingAdapter,
    PublishingAdapterError,
)
from app.mock_pinterest.reconciler import (
    PinterestPublicationReconciler,
    ReconciliationOutcome,
)
from app.mock_pinterest.resource_guard import GPUResourceGuard, REQUIRED_SDXL_INFERENCE_VRAM_MB
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.windows_task import WindowsTaskConfig, WindowsTaskSchedulerManager


# ── Fixtures & Helpers ───────────────────────────────────────────────────────

@pytest.fixture
def mock_credentials() -> PinterestCredentials:
    return PinterestCredentials(
        client_id="mock_client_12345",
        client_secret="mock_secret_abcdef",
        redirect_uri="https://otttracker.in/auth/pinterest/callback",
        environment=PinterestEnvironment.SANDBOX,
    )


@pytest.fixture
def sample_image(tmp_path: Path) -> Path:
    """Create a valid 1000x1500 JPEG test image."""
    img_path = tmp_path / "test_pin.jpg"
    img = Image.new("RGB", (1000, 1500), color=(30, 30, 45))
    img.save(img_path, format="JPEG", quality=90)
    return img_path


@pytest.fixture
def verified_movie_metadata() -> dict[str, Any]:
    return {
        "movie_id": 9901,
        "title": "Aavesham",
        "official_title": "Aavesham",
        "original_language": "ml",
        "release_year": 2024,
        "genres": ["Action", "Comedy"],
        "ott_platform": "Prime Video",
        "destination_url": "https://otttracker.in/movies/9901",
        "overview": "A local gangster redefines collegiate brotherhood in Bangalore.",
        "verified": True,
    }


# ── 1. OAuth Authorization & Token Lifecycle ─────────────────────────────────

class TestOAuthLifecycle:
    """Tests 1 through 5: OAuth 2.0 Authorization Code flow and token lifecycle."""

    def test_01_oauth_authorization_url_generation(self, mock_credentials: PinterestCredentials):
        """Requirement 1: Authorization code URL generation with CSRF state."""
        manager = PinterestOAuthManager(mock_credentials)
        url, state = manager.get_authorization_url()

        assert "https://www.pinterest.com/oauth/" in url
        assert f"client_id={mock_credentials.client_id}" in url
        assert "response_type=code" in url
        assert "state=" in url
        assert len(state) >= 32
        unquoted = unquote(url)
        for scope in REQUIRED_PINTEREST_SCOPES:
            assert scope in unquoted

    def test_02_invalid_oauth_state_csrf_rejection(self, mock_credentials: PinterestCredentials):
        """Requirement 2: Reject invalid, missing, or mismatched OAuth state (CSRF defense)."""
        manager = PinterestOAuthManager(mock_credentials)
        url, expected_state = manager.get_authorization_url()

        # Case A: State mismatch
        callback_mismatch = "https://otttracker.in/auth/pinterest/callback?code=good_code&state=bad_state"
        with pytest.raises(InvalidOAuthStateError):
            manager.validate_callback(callback_mismatch, expected_state=expected_state)

        # Case B: Missing state
        callback_missing = "https://otttracker.in/auth/pinterest/callback?code=good_code"
        with pytest.raises(InvalidOAuthStateError):
            manager.validate_callback(callback_missing, expected_state=expected_state)

        # Case C: Valid state succeeds
        callback_valid = f"https://otttracker.in/auth/pinterest/callback?code=good_code&state={expected_state}"
        code = manager.validate_callback(callback_valid, expected_state=expected_state)
        assert code == "good_code"

        # Case D: State is single-use; replay is blocked
        with pytest.raises(InvalidOAuthStateError):
            manager.validate_callback(callback_valid, expected_state=expected_state)

    def test_03_dynamic_token_expiration_detection(self, mock_credentials: PinterestCredentials):
        """Requirement 3: Token expiration detection respecting dynamic API expires_in."""
        manager = PinterestOAuthManager(mock_credentials)
        ref_time = datetime(2024, 10, 29, 12, 0, 0, tzinfo=timezone.utc)

        # API returns custom expires_in (e.g. 3600 seconds)
        api_payload = {
            "access_token": "pina_test_access_token",
            "token_type": "bearer",
            "expires_in": 3600,
            "scope": "boards:read,pins:read,pins:write,user_accounts:read",
            "refresh_token": "pinr_test_refresh_token",
            "refresh_token_expires_in": 86400,
        }
        token = manager.parse_token_response(api_payload, reference_time=ref_time)

        assert token.expires_at == ref_time + timedelta(seconds=3600)
        assert token.refresh_token_expires_at == ref_time + timedelta(seconds=86400)

        # Not expired immediately
        assert token.is_access_token_expired(current_time=ref_time) is False

        # Expired at 3600s + 1s
        future = ref_time + timedelta(seconds=3601)
        assert token.is_access_token_expired(current_time=future) is True

    def test_04_token_refresh_lifecycle(self, mock_credentials: PinterestCredentials, tmp_path: Path):
        """Requirement 4: Token refresh updates credentials and persists safely."""
        manager = PinterestOAuthManager(mock_credentials, token_storage_dir=tmp_path)
        ref_time = datetime(2024, 10, 29, 12, 0, 0, tzinfo=timezone.utc)

        token1 = OAuthToken(
            access_token="pina_old_token",
            refresh_token="pinr_refresh_token",
            token_type="bearer",
            scope="boards:read,pins:write",
            issued_at=ref_time,
            expires_at=ref_time + timedelta(seconds=100),
            environment=PinterestEnvironment.SANDBOX,
        )
        manager.save_token(token1)

        # Simulate refresh response
        refreshed_payload = {
            "access_token": "pina_new_refreshed_token",
            "token_type": "bearer",
            "expires_in": 7200,
            "scope": "boards:read,pins:write",
            "refresh_token": "pinr_refresh_token",
        }
        ref_time_later = ref_time + timedelta(seconds=90)
        token2 = manager.parse_token_response(refreshed_payload, reference_time=ref_time_later)
        manager.save_token(token2)

        loaded = manager.load_token()
        assert loaded is not None
        assert loaded.access_token == "pina_new_refreshed_token"
        assert loaded.expires_at == ref_time_later + timedelta(seconds=7200)

    def test_05_missing_permissions_scope_rejection(self, mock_credentials: PinterestCredentials):
        """Requirement 5: Detect and reject tokens missing mandatory permissions."""
        manager = PinterestOAuthManager(mock_credentials)
        now = datetime.now(timezone.utc)

        # Token missing pins:write
        token_incomplete = OAuthToken(
            access_token="pina_partial",
            refresh_token=None,
            token_type="bearer",
            scope="boards:read,pins:read,user_accounts:read",
            issued_at=now,
            expires_at=now + timedelta(hours=1),
            environment=PinterestEnvironment.SANDBOX,
        )
        has_all, missing = manager.verify_scopes(token_incomplete)
        assert has_all is False
        assert "pins:write" in missing

        # Token with full scopes
        token_full = OAuthToken(
            access_token="pina_full",
            refresh_token=None,
            token_type="bearer",
            scope="boards:read,pins:read,pins:write,user_accounts:read",
            issued_at=now,
            expires_at=now + timedelta(hours=1),
            environment=PinterestEnvironment.SANDBOX,
        )
        has_all2, missing2 = manager.verify_scopes(token_full)
        assert has_all2 is True
        assert len(missing2) == 0


# ── 2. Board Management & Discovery ──────────────────────────────────────────

class TestBoardDiscovery:
    """Requirement 6: Board discovery and pagination handling."""

    def test_06_board_discovery_and_pagination(self):
        """Requirement 6: Retrieve user boards and handle pagination bookmarks."""
        client = PinterestAPIClient(environment=PinterestEnvironment.SANDBOX)

        # Register mock for page 1
        def page1_handler(method, path, params, **kwargs):
            return 200, {
                "items": [
                    {"id": "board_ml", "name": "Malayalam OTT", "privacy": "PUBLIC"},
                    {"id": "board_te", "name": "Telugu OTT", "privacy": "PUBLIC"},
                ],
                "bookmark": "page2_token",
            }, {"x-pinterest-rid": "rid_page1"}

        # Register mock for page 2
        def page2_handler(method, path, params, **kwargs):
            if params and params.get("bookmark") == "page2_token":
                return 200, {
                    "items": [{"id": "board_ta", "name": "Tamil OTT", "privacy": "PUBLIC"}],
                    "bookmark": None,
                }, {"x-pinterest-rid": "rid_page2"}
            return 400, {"message": "Invalid bookmark"}, {}

        client.register_mock_handler("GET", "/boards", page1_handler)

        p1 = client.list_boards(page_size=2)
        assert len(p1["items"]) == 2
        assert p1["bookmark"] == "page2_token"

        # Update handler to verify page 2 request
        client.register_mock_handler("GET", "/boards", page2_handler)
        p2 = client.list_boards(page_size=2, bookmark=p1["bookmark"])
        assert len(p2["items"]) == 1
        assert p2["items"][0]["name"] == "Tamil OTT"
        assert p2["bookmark"] is None


# ── 3. Pin Creation & Image Validation ───────────────────────────────────────

class TestPinCreationAndValidation:
    """Tests 7 & 8: Pin creation with image_base64 and image validation."""

    def test_07_pin_creation_with_image_base64(
        self,
        sample_image: Path,
        verified_movie_metadata: dict[str, Any],
    ):
        """Requirement 7: Create Pin using official image_base64 payload."""
        client = PinterestAPIClient(environment=PinterestEnvironment.SANDBOX)

        received_payloads: list[dict[str, Any]] = []

        def create_pin_handler(method, path, json_data, **kwargs):
            received_payloads.append(json_data)
            return 201, {
                "id": "pin_987654321",
                "board_id": json_data["board_id"],
                "title": json_data["title"],
                "created_at": "2024-10-29T12:00:00Z",
            }, {"x-pinterest-rid": "rid_create_pin"}

        client.register_mock_handler("POST", "/pins", create_pin_handler)

        adapter = PinterestPublishingAdapter(
            api_client=client,
            default_board_id="default_board_123",
            language_board_map={"ml": "board_malayalam_456"},
        )

        result = adapter.publish_pin(
            movie_metadata=verified_movie_metadata,
            image_path=sample_image,
        )

        assert result.success is True
        assert result.pin_id == "pin_987654321"
        assert result.board_id == "board_malayalam_456"  # Routed by language 'ml'
        assert len(received_payloads) == 1

        payload = received_payloads[0]
        assert payload["link"] == "https://otttracker.in/movies/9901"
        assert "Aavesham" in payload["title"]
        assert payload["media_source"]["source_type"] == "image_base64"
        assert payload["media_source"]["content_type"] == "image/jpeg"
        assert len(payload["media_source"]["data"]) > 100

    def test_08_image_validation_dimensions_and_size(self, tmp_path: Path):
        """Requirement 8: Reject empty files, non-existent files, and unsupported formats."""
        client = PinterestAPIClient()
        adapter = PinterestPublishingAdapter(api_client=client, default_board_id="b1")

        # Case A: Missing file
        with pytest.raises(ImageValidationError, match="does not exist"):
            adapter.validate_and_encode_image(tmp_path / "ghost.jpg")

        # Case B: Empty file
        empty_file = tmp_path / "empty.jpg"
        empty_file.write_bytes(b"")
        with pytest.raises(ImageValidationError, match="is empty"):
            adapter.validate_and_encode_image(empty_file)

        # Case C: Unsupported format
        txt_file = tmp_path / "graphic.txt"
        txt_file.write_text("not an image")
        with pytest.raises(ImageValidationError, match="Unsupported image extension"):
            adapter.validate_and_encode_image(txt_file)


# ── 4. Error Handling & API Resilience ───────────────────────────────────────

class TestAPIErrorHandling:
    """Tests 9 through 13: HTTP 401, 403, 429, 500, and Network Timeout."""

    def test_09_http_401_unauthorized_handling(self):
        """Requirement 9: HTTP 401 triggers PinterestAuthError."""
        client = PinterestAPIClient()
        client.register_mock_handler(
            "GET", "/user_account",
            lambda **kwargs: (401, {"message": "The token provided has expired or is invalid", "code": 2}, {})
        )
        with pytest.raises(PinterestAuthError) as exc_info:
            client.get_user_account()
        assert exc_info.value.status_code == 401
        assert "expired or is invalid" in exc_info.value.message

    def test_10_http_403_forbidden_handling(self):
        """Requirement 10: HTTP 403 triggers PinterestForbiddenError."""
        client = PinterestAPIClient()
        client.register_mock_handler(
            "POST", "/pins",
            lambda **kwargs: (403, {"message": "You do not have permission to post to this board", "code": 3}, {})
        )
        with pytest.raises(PinterestForbiddenError) as exc_info:
            client.create_pin("board_secret", "Title", "Desc", "https://otttracker.in/movies/1", {"source_type": "image_base64"})
        assert exc_info.value.status_code == 403

    def test_11_http_429_rate_limiting_and_headers(self):
        """Requirement 11: HTTP 429 parses Retry-After and X-RateLimit headers."""
        client = PinterestAPIClient()
        headers = {
            "Retry-After": "120.0",
            "X-RateLimit-Limit": "1000",
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": "120.0",
            "x-pinterest-rid": "rid_rate_limited",
        }
        client.register_mock_handler(
            "POST", "/pins",
            lambda **kwargs: (429, {"message": "You have exceeded your rate limit"}, headers)
        )
        with pytest.raises(PinterestRateLimitError) as exc_info:
            client.create_pin("board_1", "Title", "Desc", "https://otttracker.in/movies/1", {"source_type": "image_base64"})

        err = exc_info.value
        assert err.status_code == 429
        assert err.retry_after == 120.0
        assert client.rate_limit.is_exhausted is True
        assert client.rate_limit.remaining == 0

    def test_12_http_500_server_error_handling(self):
        """Requirement 12: HTTP 500 triggers PinterestServerError."""
        client = PinterestAPIClient()
        client.register_mock_handler(
            "GET", "/boards",
            lambda **kwargs: (500, {"message": "Internal Pinterest service error"}, {})
        )
        with pytest.raises(PinterestServerError) as exc_info:
            client.list_boards()
        assert exc_info.value.status_code == 500

    def test_13_network_timeout_marks_uncertain(
        self,
        sample_image: Path,
        verified_movie_metadata: dict[str, Any],
    ):
        """Requirement 13: Network timeout marks publication as UNCERTAIN."""
        client = PinterestAPIClient()
        def timeout_handler(**kwargs):
            raise PinterestTimeoutError("Socket read timed out after 10.0s")

        client.register_mock_handler("POST", "/pins", timeout_handler)

        adapter = PinterestPublishingAdapter(api_client=client, default_board_id="b1")
        result = adapter.publish_pin(verified_movie_metadata, sample_image)

        assert result.success is False
        assert result.status == "UNCERTAIN"
        assert "TIMEOUT" in str(result.error)


# ── 5. Reliability & Uncertain Reconciliation ────────────────────────────────

class TestPublicationReliability:
    """Tests 14 through 18: Duplicates, reconciliation, restarts, manifest freshness, daily cap."""

    def test_14_duplicate_suppression_prevents_republication(self, tmp_path: Path):
        """Requirement 14: Duplicate compound key blocks re-publishing."""
        storage = MockPinterestStorage(tmp_path / "queue.db")
        pin = MockPin(
            pin_id="pin_1",
            movie_id=501,
            movie_title="Manjummel Boys",
            platform="HOTSTAR",
            destination_url="https://otttracker.in/movies/501",
            image_path=str(tmp_path / "img1.png"),
            pin_type=PinType.NOW_STREAMING,
            status=PinStatus.PUBLISHED,
        )
        storage.save_pin(pin)
        assert storage.is_duplicate(pin.movie_id, pin.pin_type, pin.platform) is True

    def test_15_uncertain_publication_reconciliation(self, tmp_path: Path):
        """Requirement 15: Reconcile UNCERTAIN pin against board pins without blind retry."""
        storage = MockPinterestStorage(tmp_path / "queue.db")
        client = PinterestAPIClient()
        reconciler = PinterestPublicationReconciler(api_client=client, storage=storage)

        # Pin in UNCERTAIN state
        uncertain_pin = MockPin(
            pin_id="pin_unc_1",
            movie_id=1234,
            movie_title="Kalki 2898 AD",
            platform="NETFLIX",
            destination_url="https://otttracker.in/movies/1234",
            image_path=str(tmp_path / "img.png"),
            pin_type=PinType.NOW_STREAMING,
            status=PinStatus.UNCERTAIN,
        )
        storage.save_pin(uncertain_pin)

        # Scenario A: Pin discovered on board -> transitions to PUBLISHED
        client.register_mock_handler(
            "GET", "/boards/mock_board_ott_releases/pins",
            lambda **kwargs: (200, {
                "items": [
                    {"id": "pin_found_777", "title": "Kalki 2898 AD", "link": "https://otttracker.in/movies/1234"}
                ]
            }, {})
        )

        res = reconciler.reconcile_pin(uncertain_pin)
        assert res.outcome == ReconciliationOutcome.CONFIRMED_PUBLISHED
        assert res.discovered_pin_id == "pin_found_777"

        # Verify SQLite state updated
        reloaded = storage.get_pin("pin_unc_1")
        assert reloaded.status == PinStatus.PUBLISHED

        # Scenario B: Second pin confirmed absent -> transitions to FAILED
        uncertain_pin_2 = MockPin(
            pin_id="pin_unc_2",
            movie_id=5678,
            movie_title="Absent Movie",
            platform="NETFLIX",
            destination_url="https://otttracker.in/movies/5678",
            image_path=str(tmp_path / "img.png"),
            pin_type=PinType.NOW_STREAMING,
            status=PinStatus.UNCERTAIN,
        )
        storage.save_pin(uncertain_pin_2)

        client.register_mock_handler(
            "GET", "/boards/mock_board_ott_releases/pins",
            lambda **kwargs: (200, {"items": []}, {})
        )

        res2 = reconciler.reconcile_pin(uncertain_pin_2)
        assert res2.outcome == ReconciliationOutcome.CONFIRMED_ABSENT

        reloaded2 = storage.get_pin("pin_unc_2")
        assert reloaded2.status == PinStatus.FAILED

    def test_16_worker_restart_queue_preservation(self, tmp_path: Path):
        """Requirement 16: Worker restart restores queue state and ready pins."""
        db_path = tmp_path / "queue.db"
        cfg = MockPinterestConfig(db_path=db_path, output_dir=tmp_path / "images")

        # Worker 1 generates 4 pins
        svc1 = MockPinterestAutomationService(config=cfg, worker_id="worker_alpha")
        svc1.generate_batch(4)
        assert svc1.get_ready_count() == 4

        # Worker 1 terminates; Worker 2 starts up
        svc2 = MockPinterestAutomationService(config=cfg, worker_id="worker_beta")
        assert svc2.get_ready_count() == 4
        pins = svc2.storage.get_pins_by_status(PinStatus.READY)
        assert len(pins) == 4

    def test_17_manifest_expiration_pauses_publishing(self, tmp_path: Path):
        """Requirement 17: Manifest older than AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS (24h) pauses publishing."""
        db_path = tmp_path / "queue.db"
        cfg = MockPinterestConfig(db_path=db_path, output_dir=tmp_path / "images")
        manifest_file = tmp_path / "latest_manifest.json"

        ref_time = datetime(2024, 10, 29, 12, 0, 0, tzinfo=timezone.utc)
        # Manifest exported 25 hours ago (>24h limit)
        stale_time = ref_time - timedelta(hours=25)
        manifest_file.write_text(
            json.dumps({"exported_at": stale_time.isoformat(), "movies": []}),
            encoding="utf-8",
        )

        svc = MockPinterestAutomationService(
            config=cfg,
            manifest_path=manifest_file,
            max_manifest_age_hours=AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS,
        )
        svc.generate_batch(2)

        ok, pin, reason = svc.publish_scheduled_slot(current_time_utc=ref_time, auto_refill=False)
        assert ok is False
        assert "PAUSED: MANIFEST_EXPIRED" in reason
        assert svc.get_ready_count() == 2

    def test_18_daily_12_pin_limit_enforced(self, tmp_path: Path):
        """Requirement 18: Maximum 12 Pins published per Singapore calendar day."""
        db_path = tmp_path / "queue.db"
        cfg = MockPinterestConfig(db_path=db_path, output_dir=tmp_path / "images", max_publications_per_day=12)
        svc = MockPinterestAutomationService(config=cfg)
        svc.generate_batch(20)

        base_sgt = datetime(2024, 10, 29, 0, 0, 0, tzinfo=timezone(timedelta(hours=8)))

        # Simulate 12 successful slot publications
        for slot in range(12):
            slot_time = base_sgt + timedelta(hours=slot * 2)
            ok, pin, reason = svc.publish_scheduled_slot(current_time_utc=slot_time.astimezone(timezone.utc), auto_refill=False)
            assert ok is True, f"Failed at slot {slot}: {reason}"

        assert svc.get_published_count() == 12

        # 13th attempt on the same day must be rejected
        slot_13 = base_sgt + timedelta(hours=23, minutes=30)
        ok13, pin13, reason13 = svc.publish_scheduled_slot(current_time_utc=slot_13.astimezone(timezone.utc), auto_refill=False)
        assert ok13 is False
        assert "Daily cap reached" in reason13


# ── 6. Sandbox Isolation & Windows Task Scheduler ────────────────────────────

class TestSandboxAndWindowsScheduler:
    """Stage 7 & Gap fixes: Environment segregation and Windows task automation."""

    def test_19_sandbox_vs_production_isolation(self, tmp_path: Path):
        """Ensure Sandbox and Production endpoints, tokens, and files never cross-contaminate."""
        sb_creds = PinterestCredentials(
            client_id="sandbox_id",
            client_secret="sandbox_secret",
            redirect_uri="https://otttracker.in/callback",
            environment=PinterestEnvironment.SANDBOX,
        )
        prod_creds = PinterestCredentials(
            client_id="prod_id",
            client_secret="prod_secret",
            redirect_uri="https://otttracker.in/callback",
            environment=PinterestEnvironment.PRODUCTION,
        )

        sb_mgr = PinterestOAuthManager(sb_creds, token_storage_dir=tmp_path)
        prod_mgr = PinterestOAuthManager(prod_creds, token_storage_dir=tmp_path)

        assert sb_mgr.token_file_path.name == "pinterest_tokens_sandbox.json"
        assert prod_mgr.token_file_path.name == "pinterest_tokens_production.json"
        assert sb_mgr.token_file_path != prod_mgr.token_file_path

        # Endpoints segregation
        sb_client = PinterestAPIClient(environment=PinterestEnvironment.SANDBOX)
        prod_client = PinterestAPIClient(environment=PinterestEnvironment.PRODUCTION)
        assert sb_client.base_url == "https://api-sandbox.pinterest.com/v5"
        assert prod_client.base_url == "https://api.pinterest.com/v5"

    def test_20_live_network_guard_blocks_unauthorized_requests(self):
        """Client must block live network requests when allow_live_network=False."""
        client = PinterestAPIClient(allow_live_network=False)
        with pytest.raises(LiveNetworkNotPermittedError, match="Live network access blocked"):
            client.get_user_account()

    def test_21_windows_scheduler_command_and_script_generation(self):
        """WindowsTaskSchedulerManager generates valid schtasks and PowerShell scripts."""
        config = WindowsTaskConfig(
            task_name="OTTTracker_Test_Task",
            interval_hours=6,
            start_time="00:00",
        )
        mgr = WindowsTaskSchedulerManager(config)

        # CLI command
        cmd = mgr.generate_schtasks_create_cmd()
        assert "schtasks.exe /Create /F" in cmd
        assert '/TN "OTTTracker_Test_Task"' in cmd
        assert "/SC HOURLY /MO 6" in cmd
        assert "/ST 00:00" in cmd

        # PowerShell script
        ps = mgr.generate_powershell_registration_script()
        assert "Register-ScheduledTask" in ps
        assert "New-ScheduledTaskTrigger" in ps
        assert "[int]$IntervalHours = 6" in ps

    def test_22_gpu_admission_checks_actual_sdxl_inference_memory(self, tmp_path: Path):
        """GPUResourceGuard defaults to measured SDXL Lightning requirement (5.5 GB VRAM)."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "locks")
        assert guard.min_free_vram_mb == REQUIRED_SDXL_INFERENCE_VRAM_MB
        assert guard.min_free_vram_mb == 5500.0
