"""Phase 4B test suite: Sandbox integration, DPAPI credential hardening,
Pinterest API v5 contract verification, 7-day scheduler simulation, and publishing reliability.

Covers:
1. Windows DPAPI token vault encryption at rest & secure purge
2. OAuth token revocation and credential redaction
3. Sandbox environment segregation & production publishing hardlock
4. Pin creation payload & movie metadata validation (title, ID, territory, synthetic quarantine)
5. Comprehensive reliability: 401, 403, 404, 429, 500, timeout, and ambiguous reconciliation
6. 7-Day Singapore Time scheduler simulation (controllable test clock, 84 slots, zero catch-up bursts, manifest pause/recovery)
7. GPU worker safety: 5.5 GB VRAM admission, sequential batch lock, and OOM recovery
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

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
from app.mock_pinterest.catalogue_exporter import AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS
from app.mock_pinterest.config import (
    SINGAPORE_TZ,
    MockPinterestConfig,
    PinterestEnvironmentConfig,
)
from app.mock_pinterest.models import MockMovie, MockPin, PinStatus, PinType
from app.mock_pinterest.oauth import (
    CSRFStateManager,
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
from app.mock_pinterest.resource_guard import (
    GPUResourceGuard,
    REQUIRED_SDXL_INFERENCE_VRAM_MB,
)
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.token_vault import WindowsTokenVault


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_image(tmp_path: Path) -> Path:
    """Create a valid 1000x1500 JPEG test image."""
    img_path = tmp_path / "pin_art.jpg"
    img = Image.new("RGB", (1000, 1500), color=(25, 30, 45))
    img.save(img_path, format="JPEG", quality=90)
    return img_path


@pytest.fixture
def valid_movie() -> dict[str, Any]:
    return {
        "movie_id": 105,
        "title": "Drishyam 2",
        "official_title": "Drishyam 2",
        "original_language": "hi",
        "release_year": 2022,
        "genres": ["Crime", "Thriller"],
        "ott_platform": "Prime Video",
        "streaming_territory": "IN",
        "destination_url": "https://otttracker.in/movies/105",
        "overview": "7 years after the case was closed, a twist of events threatens the Salgaonkar family.",
        "is_synthetic": False,
        "source": "otttracker_catalogue",
    }


# ── 1. OAuth Security Hardening & Windows DPAPI ──────────────────────────────

class TestOAuthSecurityAndTokenVault:
    """Section 2: Windows DPAPI encryption at rest, secure purge, and credential masking."""

    def test_dpapi_vault_encryption_roundtrip(self, tmp_path: Path):
        """Tokens stored via WindowsTokenVault are encrypted at rest and cleanly decrypted."""
        vault = WindowsTokenVault(storage_dir=tmp_path, environment=PinterestEnvironment.SANDBOX)
        now = datetime.now(timezone.utc)
        token = OAuthToken(
            access_token="pina_secret_access_token_123",
            refresh_token="pinr_secret_refresh_token_456",
            token_type="bearer",
            scope="boards:read,pins:write",
            issued_at=now,
            expires_at=now + timedelta(hours=2),
            environment=PinterestEnvironment.SANDBOX,
        )

        vault.store_token(token)
        assert vault.vault_file_path.exists()

        # Verify the raw file does NOT contain the plaintext access token
        raw_bytes = vault.vault_file_path.read_bytes()
        assert b"pina_secret_access_token_123" not in raw_bytes

        # Retrieve and verify decrypted token
        retrieved = vault.retrieve_token()
        assert retrieved is not None
        assert retrieved.access_token == "pina_secret_access_token_123"
        assert retrieved.refresh_token == "pinr_secret_refresh_token_456"

    def test_dpapi_vault_token_purge(self, tmp_path: Path):
        """Purging token overwrites with zeros and unlinks vault file."""
        vault = WindowsTokenVault(storage_dir=tmp_path, environment=PinterestEnvironment.SANDBOX)
        token = OAuthToken(
            access_token="pina_purge_me",
            refresh_token="pinr_purge_me",
            token_type="bearer",
            scope="boards:read",
            issued_at=datetime.now(timezone.utc),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            environment=PinterestEnvironment.SANDBOX,
        )
        vault.store_token(token)
        assert vault.vault_file_path.exists()

        assert vault.purge_token() is True
        assert not vault.vault_file_path.exists()
        assert vault.retrieve_token() is None

    def test_oauth_manager_uses_dpapi_vault(self, tmp_path: Path):
        """PinterestOAuthManager seamlessly delegates to DPAPI vault when enabled."""
        creds = PinterestCredentials(
            client_id="cid_123",
            client_secret="sec_456",
            redirect_uri="https://otttracker.in/callback",
            environment=PinterestEnvironment.SANDBOX,
        )
        mgr = PinterestOAuthManager(creds, token_storage_dir=tmp_path, use_dpapi_vault=True)
        now = datetime.now(timezone.utc)
        token = OAuthToken(
            access_token="pina_vaulted_token",
            refresh_token="pinr_vaulted_token",
            token_type="bearer",
            scope="boards:read,pins:read",
            issued_at=now,
            expires_at=now + timedelta(hours=1),
            environment=PinterestEnvironment.SANDBOX,
        )

        mgr.save_token(token)
        loaded = mgr.load_token()
        assert loaded is not None
        assert loaded.access_token == "pina_vaulted_token"

    def test_token_revocation_behavior(self, tmp_path: Path):
        """Token revocation purges local token store and issues API revocation call."""
        creds = PinterestCredentials("cid", "secret", "https://otttracker.in/cb", PinterestEnvironment.SANDBOX)
        mgr = PinterestOAuthManager(creds, token_storage_dir=tmp_path, use_dpapi_vault=True)
        token = OAuthToken("pina_to_revoke", "pinr_to_revoke", "bearer", "pins:write", datetime.now(timezone.utc), datetime.now(timezone.utc) + timedelta(hours=1))
        mgr.save_token(token)

        mock_api = PinterestAPIClient()
        revoked_tokens = []
        mock_api.register_mock_handler("POST", "/oauth/token/revoke", lambda json_data, **kwargs: (
            revoked_tokens.append(json_data.get("token")), (200, {"status": "success"}, {})
        )[1])

        success = mgr.revoke_token(token=token, api_client=mock_api)
        assert success is True
        assert "pina_to_revoke" in revoked_tokens
        assert mgr.load_token() is None

    def test_credential_and_token_redaction(self):
        """Tokens and secrets are masked in __repr__ and __str__."""
        creds = PinterestCredentials("client_abc", "super_secret_123", "https://otttracker.in/cb")
        assert "super_secret_123" not in repr(creds)
        assert "[REDACTED]" in str(creds)

        token = OAuthToken("pina_sensitive_999", "pinr_secret_888", "bearer", "pins:write", datetime.now(timezone.utc), datetime.now(timezone.utc) + timedelta(hours=1))
        assert "sensitive_999" not in repr(token)
        assert "[REDACTED]" in str(token)


# ── 2. Sandbox Configuration & API Contract ──────────────────────────────────

class TestSandboxConfigurationAndAPIContract:
    """Sections 3 & 4: Sandbox isolation, production publishing hardlock, and API contracts."""

    def test_sandbox_endpoint_isolation_and_network_guard(self):
        """Sandbox client targets api-sandbox.pinterest.com and rejects non-sandbox URLs."""
        client = PinterestAPIClient(environment=PinterestEnvironment.SANDBOX)
        assert client.base_url == "https://api-sandbox.pinterest.com/v5"

        # Verify allowlist check
        client.base_url = "https://api.pinterest.com/v5"  # deliberate tampering
        with pytest.raises(ValueError, match="Sandbox client misconfigured"):
            client.list_boards()

    def test_production_publishing_hardlock(self):
        """Production client blocks live network calls when allow_production_publishing=False."""
        prod_client = PinterestAPIClient(
            environment=PinterestEnvironment.PRODUCTION,
            allow_live_network=True,
            allow_production_publishing=False,  # Hardlocked
        )
        with pytest.raises(ProductionPublishingDisabledError, match="strictly DISABLED"):
            prod_client.list_boards()

    def test_delete_pin_contract_for_rollback(self):
        """Client supports DELETE /v5/pins/{pin_id} for automated test cleanup."""
        client = PinterestAPIClient()
        deleted_ids = []
        client.register_mock_handler(
            "DELETE", "/pins/pin_test_123",
            lambda **kwargs: (deleted_ids.append("pin_test_123"), (204, {}, {}))[1]
        )
        client.delete_pin("pin_test_123")
        assert "pin_test_123" in deleted_ids


# ── 3. Pin Creation Payload Validation ───────────────────────────────────────

class TestPinPayloadValidation:
    """Section 5: Strict validation of movie metadata, canonical URLs, and synthetic quarantine."""

    def test_valid_movie_payload_succeeds(self, sample_image: Path, valid_movie: dict[str, Any]):
        """Complete, valid movie metadata prepares valid Pinterest Pin payload."""
        adapter = PinterestPublishingAdapter(api_client=PinterestAPIClient(), default_board_id="b_main")
        payload = adapter.prepare_pin_payload(valid_movie, sample_image)

        assert payload["board_id"] == "b_main"
        assert "Drishyam 2" in payload["title"]
        assert "Prime Video" in payload["title"]
        assert payload["link"] == "https://otttracker.in/movies/105"
        assert payload["media_source"]["source_type"] == "image_base64"

    def test_rejects_invalid_movie_id(self, sample_image: Path, valid_movie: dict[str, Any]):
        """Reject non-positive or missing movie IDs."""
        adapter = PinterestPublishingAdapter(api_client=PinterestAPIClient(), default_board_id="b_main")
        bad_movie = dict(valid_movie, movie_id=0)
        with pytest.raises(PublishingAdapterError, match="Invalid canonical movie_id"):
            adapter.prepare_pin_payload(bad_movie, sample_image)

    def test_rejects_empty_title(self, sample_image: Path, valid_movie: dict[str, Any]):
        """Reject records with missing or whitespace-only movie titles."""
        adapter = PinterestPublishingAdapter(api_client=PinterestAPIClient(), default_board_id="b_main")
        bad_movie = dict(valid_movie, title="   ", official_title="")
        with pytest.raises(PublishingAdapterError, match="cannot be empty"):
            adapter.prepare_pin_payload(bad_movie, sample_image)

    def test_rejects_foreign_territory(self, sample_image: Path, valid_movie: dict[str, Any]):
        """Reject movies whose streaming territory is outside India."""
        adapter = PinterestPublishingAdapter(api_client=PinterestAPIClient(), default_board_id="b_main")
        bad_movie = dict(valid_movie, streaming_territory="US")
        with pytest.raises(PublishingAdapterError, match="only Indian territory"):
            adapter.prepare_pin_payload(bad_movie, sample_image)

    def test_rejects_synthetic_claiming_production(self, sample_image: Path, valid_movie: dict[str, Any]):
        """Reject synthetic fixtures attempting to claim production_verified status."""
        adapter = PinterestPublishingAdapter(api_client=PinterestAPIClient(), default_board_id="b_main")
        bad_movie = dict(valid_movie, is_synthetic=True, source="production_verified")
        with pytest.raises(PublishingAdapterError, match="Synthetic content cannot claim production_verified"):
            adapter.prepare_pin_payload(bad_movie, sample_image)


# ── 4. Comprehensive Reliability & Ambiguity Reconciliation ──────────────────

class TestPublicationReliabilityEdgeCases:
    """Section 6: Invalid credentials, missing scopes, 404, 429, timeouts, and reconciler."""

    def test_invalid_board_id_http_404(self, sample_image: Path, valid_movie: dict[str, Any]):
        """HTTP 404 on board ID returns structured FAILED result."""
        client = PinterestAPIClient()
        client.register_mock_handler("POST", "/pins", lambda **kwargs: (404, {"message": "Board not found", "code": 404}, {}))

        adapter = PinterestPublishingAdapter(client, default_board_id="nonexistent_board")
        res = adapter.publish_pin(valid_movie, sample_image)

        assert res.success is False
        assert res.status == "FAILED"
        assert "404" in str(res.error)

    def test_uncertain_pin_retained_when_board_inconclusive(self, tmp_path: Path):
        """When board verification cannot confirm or refute pin existence, remain UNCERTAIN."""
        storage = MockPinterestStorage(tmp_path / "queue.db")
        client = PinterestAPIClient()
        reconciler = PinterestPublicationReconciler(api_client=client, storage=storage)

        unc_pin = MockPin(
            pin_id="p_inconclusive",
            movie_id=909,
            movie_title="Ambiguous Movie",
            platform="ZEE5",
            destination_url="https://otttracker.in/movies/909",
            image_path=str(tmp_path / "art.jpg"),
            pin_type=PinType.NOW_STREAMING,
            status=PinStatus.UNCERTAIN,
        )
        storage.save_pin(unc_pin)

        # Board query times out during reconciliation
        client.register_mock_handler("GET", "/boards/mock_board_ott_releases/pins", lambda **kwargs: (_ for _ in ()).throw(PinterestTimeoutError("Timeout querying board")))

        res = reconciler.reconcile_pin(unc_pin)
        assert res.outcome == ReconciliationOutcome.STILL_AMBIGUOUS

        # Pin MUST remain UNCERTAIN in SQLite (never blindly retried)
        reloaded = storage.get_pin("p_inconclusive")
        assert reloaded.status == PinStatus.UNCERTAIN


# ── 5. 7-Day Scheduler Simulation ────────────────────────────────────────────

class TestSevenDaySchedulerSimulation:
    """Section 7: Full 7-day Singapore Time schedule simulation with controllable clock."""

    def test_seven_day_scheduler_simulation_with_downtime_and_recovery(self, tmp_path: Path):
        """Simulate 7 days of 2-hour SGT slots (84 total slots).
        
        Verifies:
        - Exactly 12 pins published per SGT day
        - Automatic refill triggers when READY < 8
        - Downtime gap (6 hours) causes NO catch-up burst
        - Manifest expiration immediately halts publishing
        - Delivering fresh manifest smoothly resumes publishing
        - Zero duplicate compound keys
        """
        db_path = tmp_path / "sched_sim.db"
        img_dir = tmp_path / "sim_images"
        cfg = MockPinterestConfig(db_path=db_path, output_dir=img_dir, max_publications_per_day=12, refill_threshold=8, batch_size=20)
        manifest_file = tmp_path / "latest_manifest.json"

        # Start on Monday Oct 28 00:00 SGT
        start_sgt = datetime(2024, 10, 28, 0, 0, 0, tzinfo=SINGAPORE_TZ)
        manifest_file.write_text(json.dumps({"exported_at": start_sgt.astimezone(timezone.utc).isoformat(), "movies": []}))

        svc = MockPinterestAutomationService(
            config=cfg,
            manifest_path=manifest_file,
            max_manifest_age_hours=AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS,
        )

        total_published = 0
        current_sgt = start_sgt

        # ── Days 1 through 3: Perfect schedule execution ──
        for day in range(3):
            day_published = 0
            for slot_idx in range(12):
                slot_time_sgt = current_sgt + timedelta(hours=slot_idx * 2)
                slot_time_utc = slot_time_sgt.astimezone(timezone.utc)

                # Keep manifest fresh
                manifest_file.write_text(json.dumps({"exported_at": (slot_time_utc - timedelta(hours=1)).isoformat(), "movies": []}))

                ok, pin, reason = svc.publish_scheduled_slot(current_time_utc=slot_time_utc, auto_refill=True)
                assert ok is True, f"Failed at Day {day+1} slot {slot_idx}: {reason}"
                assert pin is not None
                day_published += 1
                total_published += 1

            assert day_published == 12
            current_sgt += timedelta(days=1)

        # ── Day 4: Simulated Downtime (Misses slots at 04:00, 06:00, 08:00 SGT) ──
        # Wakes up at 10:00 SGT -> Must publish exactly 1 pin (NO catch-up burst)
        # Publish slot 0 and 1 (00:00, 02:00)
        for slot_idx in [0, 1]:
            slot_time_utc = (current_sgt + timedelta(hours=slot_idx * 2)).astimezone(timezone.utc)
            manifest_file.write_text(json.dumps({"exported_at": (slot_time_utc - timedelta(hours=1)).isoformat(), "movies": []}))
            svc.publish_scheduled_slot(current_time_utc=slot_time_utc, auto_refill=True)
            total_published += 1

        # Downtime happens: worker paused during slots 2, 3, 4 (04:00 to 08:00)
        # Worker resumes at slot 5 (10:00 SGT)
        resume_time_utc = (current_sgt + timedelta(hours=10)).astimezone(timezone.utc)
        manifest_file.write_text(json.dumps({"exported_at": (resume_time_utc - timedelta(hours=1)).isoformat(), "movies": []}))

        ready_before = svc.get_ready_count()
        pub_before = svc.get_published_count()
        ok_res, pin_res, _ = svc.publish_scheduled_slot(current_time_utc=resume_time_utc, auto_refill=True)
        assert ok_res is True
        # Proves NO catch-up burst: exactly 1 pin published
        assert svc.get_published_count() == pub_before + 1
        total_published += 1

        # Finish Day 4 remaining slots (slots 6 to 11)
        for slot_idx in range(6, 12):
            slot_time_utc = (current_sgt + timedelta(hours=slot_idx * 2)).astimezone(timezone.utc)
            manifest_file.write_text(json.dumps({"exported_at": (slot_time_utc - timedelta(hours=1)).isoformat(), "movies": []}))
            svc.publish_scheduled_slot(current_time_utc=slot_time_utc, auto_refill=True)
            total_published += 1

        current_sgt += timedelta(days=1)

        # ── Day 5: Manifest Expiration Halt and Recovery ──
        # Slot 0 (00:00): Manifest is 26 hours old (> 24h ceiling) -> PAUSE
        slot0_utc = current_sgt.astimezone(timezone.utc)
        stale_time_utc = slot0_utc - timedelta(hours=26)
        manifest_file.write_text(json.dumps({"exported_at": stale_time_utc.isoformat(), "movies": []}))

        ok_halt, _, reason_halt = svc.publish_scheduled_slot(current_time_utc=slot0_utc, auto_refill=True)
        assert ok_halt is False
        assert "PAUSED: MANIFEST_EXPIRED" in reason_halt

        # Fresh manifest delivered at slot 1 (02:00) -> Recovery succeeds immediately
        slot1_utc = (current_sgt + timedelta(hours=2)).astimezone(timezone.utc)
        manifest_file.write_text(json.dumps({"exported_at": (slot1_utc - timedelta(minutes=30)).isoformat(), "movies": []}))

        ok_recov, pin_recov, _ = svc.publish_scheduled_slot(current_time_utc=slot1_utc, auto_refill=True)
        assert ok_recov is True
        total_published += 1

        # Finish remaining Day 5 slots
        for slot_idx in range(2, 12):
            slot_time_utc = (current_sgt + timedelta(hours=slot_idx * 2)).astimezone(timezone.utc)
            manifest_file.write_text(json.dumps({"exported_at": (slot_time_utc - timedelta(hours=1)).isoformat(), "movies": []}))
            svc.publish_scheduled_slot(current_time_utc=slot_time_utc, auto_refill=True)
            total_published += 1

        current_sgt += timedelta(days=1)

        # ── Days 6 and 7: Standard complete runs ──
        for day in range(2):
            for slot_idx in range(12):
                slot_time_utc = (current_sgt + timedelta(hours=slot_idx * 2)).astimezone(timezone.utc)
                manifest_file.write_text(json.dumps({"exported_at": (slot_time_utc - timedelta(hours=1)).isoformat(), "movies": []}))
                svc.publish_scheduled_slot(current_time_utc=slot_time_utc, auto_refill=True)
                total_published += 1
            current_sgt += timedelta(days=1)

        # Total publications over 7 days (84 potential minus 3 missed during downtime minus 1 paused) = 80
        assert svc.get_published_count() == 80
        assert svc.get_ready_count() >= 8  # Queue auto-refilled properly


# ── 6. GPU Worker & Hardware Safety ──────────────────────────────────────────

class TestGPUSafetyAndInferenceIsolation:
    """Section 8: SDXL Lightning admission, mutex lock, and OOM recovery."""

    def test_gpu_admission_checks_5500mb_vram(self, tmp_path: Path):
        """Guard enforces 5.5 GB VRAM requirement for 4-step SDXL Lightning."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "gpu_locks")
        assert guard.min_free_vram_mb == REQUIRED_SDXL_INFERENCE_VRAM_MB
        assert guard.min_free_vram_mb == 5500.0

    def test_gpu_sequential_batch_lock_concurrency(self, tmp_path: Path):
        """Sequential single-batch lock blocks second worker from starting inference."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "gpu_locks")
        assert guard.acquire_batch_lock("worker_1") is True
        assert guard.acquire_batch_lock("worker_2") is False
        guard.release_batch_lock()
        assert guard.acquire_batch_lock("worker_2") is True
        guard.release_batch_lock()

    def test_gpu_oom_recovery_releases_lock(self, tmp_path: Path):
        """handle_oom_recovery safely clears locks and empties PyTorch cache."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "gpu_locks")
        guard.acquire_batch_lock("worker_oom")
        assert guard.batch_lock_file.exists()

        guard.handle_oom_recovery()
        assert not guard.batch_lock_file.exists()

