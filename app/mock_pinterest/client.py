"""Mock Pinterest API client with realistic failure and timeout simulation."""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable

logger = logging.getLogger(__name__)


class FailureMode(str, Enum):
    """Simulated API failure modes."""
    NONE = "NONE"
    TIMEOUT = "TIMEOUT"
    RATE_LIMIT = "RATE_LIMIT"          # HTTP 429
    SERVER_ERROR = "SERVER_ERROR"      # HTTP 500
    BAD_GATEWAY = "BAD_GATEWAY"        # HTTP 502
    UNAUTHORIZED = "UNAUTHORIZED"      # HTTP 401
    RANDOM_FLAKY = "RANDOM_FLAKY"


class MockPinterestAPIError(Exception):
    """Custom exception simulating Pinterest API error responses."""

    def __init__(self, status_code: int, message: str, detail: str = "") -> None:
        super().__init__(f"[{status_code}] {message}: {detail}")
        self.status_code = status_code
        self.message = message
        self.detail = detail


class MockPinterestTimeoutError(Exception):
    """Custom exception simulating a network/gateway timeout."""

    def __init__(self, message: str = "Mock Pinterest request timed out after 5.0s") -> None:
        super().__init__(message)


@dataclass
class MockAPICallRecord:
    """Audit record of an API call."""
    call_id: str
    endpoint: str
    payload: dict[str, Any]
    status_code: int
    success: bool
    error: str | None = None


class MockPinterestClient:
    """Mock Pinterest API v5 client.
    
    Fully simulates Pinterest REST API endpoints completely offline with zero external network access.
    Supports controlled failure injection and timeout simulation for resilience testing.
    """

    def __init__(
        self,
        default_failure_mode: FailureMode = FailureMode.NONE,
        timeout_seconds: float = 5.0,
        max_retries: int = 3,
        retry_delay_seconds: float = 0.05,
    ) -> None:
        self.failure_mode = default_failure_mode
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.retry_delay_seconds = retry_delay_seconds

        # Temporary failure injection queue (e.g. fail next 2 calls with 429, then succeed)
        self._transient_failures: list[FailureMode] = []

        # Audit history of calls
        self.call_history: list[MockAPICallRecord] = []
        
        # In-memory storage of published mock pins
        self._published_pins: dict[str, dict[str, Any]] = {}

    def inject_transient_failures(self, modes: list[FailureMode]) -> None:
        """Queue transient failures to test retry recovery."""
        self._transient_failures.extend(modes)

    def set_failure_mode(self, mode: FailureMode) -> None:
        """Set persistent failure mode."""
        self.failure_mode = mode

    def reset(self) -> None:
        """Reset client state and call history."""
        self.failure_mode = FailureMode.NONE
        self._transient_failures.clear()
        self.call_history.clear()
        self._published_pins.clear()

    def _determine_effective_mode(self) -> FailureMode:
        """Get next failure mode, consuming transient queue first."""
        if self._transient_failures:
            return self._transient_failures.pop(0)
        return self.failure_mode

    def _simulate_network_action(self, endpoint: str, payload: dict[str, Any]) -> None:
        """Evaluate failure mode and raise simulated exceptions if triggered."""
        mode = self._determine_effective_mode()
        call_id = str(uuid.uuid4())[:8]

        if mode == FailureMode.TIMEOUT:
            rec = MockAPICallRecord(
                call_id=call_id,
                endpoint=endpoint,
                payload=payload,
                status_code=504,
                success=False,
                error="Timeout",
            )
            self.call_history.append(rec)
            raise MockPinterestTimeoutError(f"Pinterest API timeout calling {endpoint}")

        elif mode == FailureMode.RATE_LIMIT:
            rec = MockAPICallRecord(
                call_id=call_id,
                endpoint=endpoint,
                payload=payload,
                status_code=429,
                success=False,
                error="Too Many Requests: Rate limit exceeded (100 req/min)",
            )
            self.call_history.append(rec)
            raise MockPinterestAPIError(429, "Rate limit exceeded", "Wait before retrying")

        elif mode == FailureMode.SERVER_ERROR:
            rec = MockAPICallRecord(
                call_id=call_id,
                endpoint=endpoint,
                payload=payload,
                status_code=500,
                success=False,
                error="Internal Server Error: Downstream service temporarily unavailable",
            )
            self.call_history.append(rec)
            raise MockPinterestAPIError(500, "Internal Server Error", "Service unavailable")

        elif mode == FailureMode.BAD_GATEWAY:
            rec = MockAPICallRecord(
                call_id=call_id,
                endpoint=endpoint,
                payload=payload,
                status_code=502,
                success=False,
                error="Bad Gateway",
            )
            self.call_history.append(rec)
            raise MockPinterestAPIError(502, "Bad Gateway", "Gateway failed")

        elif mode == FailureMode.UNAUTHORIZED:
            rec = MockAPICallRecord(
                call_id=call_id,
                endpoint=endpoint,
                payload=payload,
                status_code=401,
                success=False,
                error="Unauthorized: Invalid Pinterest Access Token",
            )
            self.call_history.append(rec)
            raise MockPinterestAPIError(401, "Unauthorized", "Invalid token")

        # Success case
        rec = MockAPICallRecord(
            call_id=call_id,
            endpoint=endpoint,
            payload=payload,
            status_code=201 if "pins" in endpoint else 200,
            success=True,
        )
        self.call_history.append(rec)

    def execute_with_retry(
        self,
        action: Callable[[], Any],
        max_retries: int | None = None,
        retry_delay: float | None = None,
    ) -> tuple[bool, Any, str | None]:
        """Execute an action with automatic exponential backoff retry for transient errors.
        
        Returns:
            (success: bool, result: Any, error_message: str | None)
        """
        retries = self.max_retries if max_retries is None else max_retries
        delay = self.retry_delay_seconds if retry_delay is None else retry_delay
        attempts = 0
        last_error: str | None = None

        while attempts <= retries:
            try:
                attempts += 1
                result = action()
                return True, result, None
            except (MockPinterestTimeoutError, MockPinterestAPIError) as exc:
                last_error = str(exc)
                status_code = getattr(exc, "status_code", 504)
                
                # Check if error is retriable (transient 429, 5xx, or timeouts)
                is_transient = status_code in (429, 500, 502, 503, 504) or isinstance(exc, MockPinterestTimeoutError)
                if not is_transient or attempts > retries:
                    logger.error("Non-retriable or retries exhausted (%s/%s): %s", attempts, retries, exc)
                    break

                logger.warning("Retrying transient error (%s/%s) in %ss: %s", attempts, retries, delay, exc)
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            except Exception as exc:
                last_error = f"Unexpected exception: {exc}"
                logger.error("Unexpected failure: %s", exc)
                break

        return False, None, last_error

    def create_pin(
        self,
        board_id: str,
        title: str,
        description: str,
        link: str,
        image_path: str,
        alt_text: str | None = None,
    ) -> dict[str, Any]:
        """Simulate creating a Pinterest pin via POST /v5/pins."""
        payload = {
            "board_id": board_id,
            "title": title,
            "description": description,
            "link": link,
            "image_path": image_path,
            "alt_text": alt_text,
        }

        self._simulate_network_action("/v5/pins", payload)

        mock_id = f"mock_pin_{uuid.uuid4().hex[:12]}"
        response_data = {
            "id": mock_id,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "link": link,
            "title": title,
            "description": description,
            "board_id": board_id,
            "media": {"media_type": "image", "images": {"1000x1500": {"url": image_path}}},
            "url": f"https://pinterest.com/pin/{mock_id}/",
        }
        self._published_pins[mock_id] = response_data
        return response_data

    def get_published_count(self) -> int:
        """Return total successfully published pins in this mock client."""
        return len(self._published_pins)

