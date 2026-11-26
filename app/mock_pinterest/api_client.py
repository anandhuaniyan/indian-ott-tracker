"""Official Pinterest API v5 Client with rate limiting, error categorization, and offline testing support.

Specification: Pinterest API v5 (REST)
Guarantees:
- Sandbox and Production environment separation.
- Dynamic rate limit header parsing (X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset, Retry-After).
- Explicit error taxonomy: 401 Unauthorized, 403 Forbidden, 429 Rate Limit, 5xx Server Error, Timeout.
- Token redaction across all request/response audit logs.
- Strict live network isolation: raises LiveNetworkNotPermittedError by default unless explicitly mocked or approved.
"""

from __future__ import annotations

import base64
import json
import logging
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from app.mock_pinterest.oauth import (
    PINTEREST_API_URLS,
    OAuthToken,
    PinterestCredentials,
    PinterestEnvironment,
)

logger = logging.getLogger(__name__)


# ── Exceptions ───────────────────────────────────────────────────────────────

class PinterestAPIError(Exception):
    """Base exception for Pinterest API responses."""

    def __init__(
        self,
        status_code: int,
        message: str,
        error_code: int | None = None,
        details: Any = None,
        request_id: str | None = None,
    ) -> None:
        super().__init__(f"[{status_code}] {message} (code={error_code}, rid={request_id})")
        self.status_code = status_code
        self.message = message
        self.error_code = error_code
        self.details = details
        self.request_id = request_id


class PinterestAuthError(PinterestAPIError):
    """HTTP 401: Token missing, invalid, or expired."""
    pass


class PinterestForbiddenError(PinterestAPIError):
    """HTTP 403: Insufficient scope or resource permission denied."""
    pass


class PinterestRateLimitError(PinterestAPIError):
    """HTTP 429: Too Many Requests."""

    def __init__(
        self,
        status_code: int,
        message: str,
        retry_after: float = 60.0,
        reset_seconds: float = 60.0,
        request_id: str | None = None,
    ) -> None:
        super().__init__(status_code, message, details={"retry_after": retry_after}, request_id=request_id)
        self.retry_after = retry_after
        self.reset_seconds = reset_seconds


class PinterestServerError(PinterestAPIError):
    """HTTP 500/502/503/504: Pinterest internal or upstream error."""
    pass


class PinterestTimeoutError(PinterestAPIError):
    """Client-side or gateway timeout."""

    def __init__(self, message: str = "Pinterest API request timed out") -> None:
        super().__init__(408, message)


class LiveNetworkNotPermittedError(Exception):
    """Raised when an external HTTP call is attempted without explicit authorization."""
    pass


class ProductionPublishingDisabledError(Exception):
    """Raised when an external production API call is attempted while production publishing is disabled."""
    pass


# ── Rate Limit Tracking ──────────────────────────────────────────────────────

@dataclass
class RateLimitStatus:
    """Dynamic rate limit metrics parsed directly from Pinterest v5 response headers."""
    limit: int | None = None
    remaining: int | None = None
    reset_seconds: float | None = None
    last_updated: float = field(default_factory=time.time)

    @property
    def is_exhausted(self) -> bool:
        return self.remaining is not None and self.remaining <= 0


# ── Audit Record ─────────────────────────────────────────────────────────────

@dataclass
class APIAuditRecord:
    """Structured audit trail item for API activity."""
    timestamp: str
    method: str
    endpoint: str
    status_code: int
    duration_ms: float
    success: bool
    request_id: str | None = None
    rate_limit_remaining: int | None = None
    error: str | None = None


# ── Official Pinterest API v5 Client ─────────────────────────────────────────

class PinterestAPIClient:
    """Production-compatible Pinterest API v5 client.
    
    Supports offline mocking, strict environment isolation, rate limit tracking,
    and automatic bearer token attachment.
    """

    def __init__(
        self,
        token: OAuthToken | None = None,
        environment: PinterestEnvironment = PinterestEnvironment.SANDBOX,
        allow_live_network: bool = False,
        allow_production_publishing: bool = False,
        timeout_seconds: float = 10.0,
    ) -> None:
        self.token = token
        self.environment = environment
        self.allow_live_network = allow_live_network
        self.allow_production_publishing = allow_production_publishing
        self.timeout_seconds = timeout_seconds
        self.base_url = PINTEREST_API_URLS[environment]
        
        self.rate_limit = RateLimitStatus()
        self.audit_log: list[APIAuditRecord] = []
        
        # Mock transport engine: (method, path) -> (status_code, body_dict, headers_dict)
        self._mock_handlers: dict[tuple[str, str], Callable[..., tuple[int, dict[str, Any], dict[str, str]]]] = {}

    def set_token(self, token: OAuthToken) -> None:
        """Update active bearer token."""
        self.token = token

    def register_mock_handler(
        self,
        method: str,
        path: str,
        handler: Callable[..., tuple[int, dict[str, Any], dict[str, str]]],
    ) -> None:
        """Register an offline response handler for testing."""
        self._mock_handlers[(method.upper(), path)] = handler

    def clear_mock_handlers(self) -> None:
        """Reset mock response handlers."""
        self._mock_handlers.clear()

    # ── Internal Request Dispatcher ──────────────────────────────────────────

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Dispatch HTTP request through mock transport or live network guard."""
        start_time = time.time()
        method = method.upper()
        req_headers = headers or {}
        
        # Attach Bearer token if available
        if self.token and "Authorization" not in req_headers:
            req_headers["Authorization"] = f"Bearer {self.token.access_token}"
        req_headers.setdefault("Content-Type", "application/json")
        req_headers.setdefault("Accept", "application/json")

        status_code = 0
        resp_body: dict[str, Any] = {}
        resp_headers: dict[str, str] = {}
        req_id = None
        error_msg = None

        try:
            # 0. Strict environment URL sanity checks
            if self.environment == PinterestEnvironment.SANDBOX and "api-sandbox.pinterest.com" not in self.base_url:
                raise ValueError(
                    f"Sandbox client misconfigured with non-sandbox base URL: {self.base_url}"
                )
            if self.environment == PinterestEnvironment.PRODUCTION and not self.allow_production_publishing:
                raise ProductionPublishingDisabledError(
                    "Production Pinterest API publishing is strictly DISABLED. "
                    "All operations must target Sandbox or use offline mock handlers."
                )

            # 1. Check offline mock handlers first
            handler = self._mock_handlers.get((method, path))
            if handler:
                status_code, resp_body, resp_headers = handler(
                    method=method, path=path, params=params, json_data=json_data, headers=req_headers
                )
            else:
                # 2. Guard against unauthorized live network calls
                if not self.allow_live_network:
                    raise LiveNetworkNotPermittedError(
                        f"Live network access blocked for {method} {self.base_url}{path}. "
                        "Integration tests must use mocked responses or explicit authorization."
                    )
                # Live network call (if authorized)
                import urllib.error
                import urllib.request
                from urllib.parse import urlencode

                full_url = f"{self.base_url}{path}"
                if params:
                    full_url += f"?{urlencode(params)}"

                body_bytes = json.dumps(json_data).encode("utf-8") if json_data else None
                req = urllib.request.Request(full_url, data=body_bytes, headers=req_headers, method=method)

                try:
                    with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                        status_code = resp.status
                        resp_headers = dict(resp.headers)
                        resp_body = json.loads(resp.read().decode("utf-8"))
                except urllib.error.HTTPError as e:
                    status_code = e.code
                    resp_headers = dict(e.headers)
                    try:
                        resp_body = json.loads(e.read().decode("utf-8"))
                    except Exception:
                        resp_body = {"message": str(e)}
                except (TimeoutError, urllib.error.URLError) as e:
                    raise PinterestTimeoutError(f"Request to {path} timed out: {e}")

            # 3. Parse dynamic rate limit headers
            self._update_rate_limits(resp_headers)
            req_id = resp_headers.get("x-pinterest-rid") or resp_headers.get("X-Pinterest-RID")

            # 4. Handle HTTP status codes
            if 200 <= status_code < 300:
                return resp_body

            err_message = resp_body.get("message") or resp_body.get("error") or f"HTTP {status_code}"
            err_code = resp_body.get("code")

            if status_code == 401:
                raise PinterestAuthError(status_code, err_message, err_code, resp_body, request_id=req_id)
            elif status_code == 403:
                raise PinterestForbiddenError(status_code, err_message, err_code, resp_body, request_id=req_id)
            elif status_code == 429:
                retry_after = float(resp_headers.get("Retry-After", resp_headers.get("retry-after", 60.0)))
                reset_sec = float(resp_headers.get("X-RateLimit-Reset", 60.0))
                raise PinterestRateLimitError(
                    status_code, err_message, retry_after=retry_after, reset_seconds=reset_sec, request_id=req_id
                )
            elif status_code in (500, 502, 503, 504):
                raise PinterestServerError(status_code, err_message, err_code, resp_body, request_id=req_id)
            else:
                raise PinterestAPIError(status_code, err_message, err_code, resp_body, request_id=req_id)

        except Exception as e:
            error_msg = str(e)
            raise
        finally:
            duration_ms = (time.time() - start_time) * 1000.0
            self.audit_log.append(
                APIAuditRecord(
                    timestamp=datetime.now(timezone.utc).isoformat(),
                    method=method,
                    endpoint=path,
                    status_code=status_code,
                    duration_ms=duration_ms,
                    success=200 <= status_code < 300,
                    request_id=req_id,
                    rate_limit_remaining=self.rate_limit.remaining,
                    error=error_msg,
                )
            )

    def _update_rate_limits(self, headers: dict[str, str]) -> None:
        """Parse rate limit headers into dynamic tracker."""
        for k, v in headers.items():
            k_low = k.lower()
            if k_low == "x-ratelimit-limit":
                try:
                    self.rate_limit.limit = int(v)
                except ValueError:
                    pass
            elif k_low == "x-ratelimit-remaining":
                try:
                    self.rate_limit.remaining = int(v)
                except ValueError:
                    pass
            elif k_low == "x-ratelimit-reset":
                try:
                    self.rate_limit.reset_seconds = float(v)
                except ValueError:
                    pass
        self.rate_limit.last_updated = time.time()

    # ── Official Pinterest API v5 Endpoints ──────────────────────────────────

    def get_user_account(self) -> dict[str, Any]:
        """GET /v5/user_account - Retrieve authenticated user/business profile."""
        return self._request("GET", "/user_account")

    def list_boards(self, page_size: int = 25, bookmark: str | None = None) -> dict[str, Any]:
        """GET /v5/boards - Retrieve user boards with pagination.
        
        Returns:
            {"items": [...], "bookmark": "..."}
        """
        params: dict[str, Any] = {"page_size": min(max(page_size, 1), 250)}
        if bookmark:
            params["bookmark"] = bookmark
        return self._request("GET", "/boards", params=params)

    def get_board(self, board_id: str) -> dict[str, Any]:
        """GET /v5/boards/{board_id} - Retrieve single board details."""
        return self._request("GET", f"/boards/{board_id}")

    def create_pin(
        self,
        board_id: str,
        title: str,
        description: str,
        link: str,
        media_source: dict[str, Any],
        dominant_color: str | None = None,
        alt_text: str | None = None,
    ) -> dict[str, Any]:
        """POST /v5/pins - Create a new Pin on Pinterest.
        
        Specification: Pinterest API v5
        Body parameters:
            board_id: string (mandatory)
            title: string (up to 100 chars)
            description: string (up to 800 chars)
            link: string (canonical movie URL)
            media_source: object (source_type: "image_base64" or "image_url")
        """
        payload: dict[str, Any] = {
            "board_id": str(board_id),
            "title": title[:100],
            "description": description[:800],
            "link": link,
            "media_source": media_source,
        }
        if dominant_color:
            payload["dominant_color"] = dominant_color
        if alt_text:
            payload["alt_text"] = alt_text[:500]

        return self._request("POST", "/pins", json_data=payload)

    def get_pin(self, pin_id: str) -> dict[str, Any]:
        """GET /v5/pins/{pin_id} - Retrieve Pin metadata and verification status."""
        return self._request("GET", f"/pins/{pin_id}")

    def delete_pin(self, pin_id: str) -> dict[str, Any]:
        """DELETE /v5/pins/{pin_id} - Delete a Pin (used for test rollback and cleanup)."""
        return self._request("DELETE", f"/pins/{pin_id}")

    def revoke_token(self, token: str, token_type_hint: str = "access_token") -> dict[str, Any]:
        """POST /v5/oauth/token/revoke - Revoke active OAuth token."""
        payload = {"token": token, "token_type_hint": token_type_hint}
        return self._request("POST", "/oauth/token/revoke", json_data=payload)

    def list_board_pins(self, board_id: str, page_size: int = 25, bookmark: str | None = None) -> dict[str, Any]:
        """GET /v5/boards/{board_id}/pins - List Pins on a specific board."""
        params: dict[str, Any] = {"page_size": min(max(page_size, 1), 250)}
        if bookmark:
            params["bookmark"] = bookmark
        return self._request("GET", f"/boards/{board_id}/pins", params=params)

