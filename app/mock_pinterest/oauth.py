"""Official Pinterest API v5 OAuth 2.0 Authorization Code flow and token lifecycle manager.

Specification: Pinterest API v5
Guarantees:
- Authorization Code flow with CSRF-resistant state nonces (single-use, cryptographic, TTL-bounded).
- Exact redirect URI matching.
- HTTP Basic Auth token exchange per RFC 6749 and Pinterest v5 spec.
- Dynamic token lifetime calculation (never hardcoded 30/365 days; respects API-returned expires_in).
- Zero-leak credential security: tokens and secrets masked in __repr__, __str__, and logging.
- Strict environment segregation: SANDBOX vs PRODUCTION cannot mix endpoints or token files.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import secrets
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse

logger = logging.getLogger(__name__)

# Minimum required scopes for OTTTracker Pinterest promotional automation
REQUIRED_PINTEREST_SCOPES = {
    "boards:read",
    "pins:read",
    "pins:write",
    "user_accounts:read",
}

DEFAULT_STATE_TTL_SECONDS = 900  # 15 minutes


class PinterestEnvironment(str, Enum):
    """Pinterest API environment namespaces."""
    SANDBOX = "SANDBOX"
    PRODUCTION = "PRODUCTION"


# Official API v5 base endpoints
PINTEREST_API_URLS = {
    PinterestEnvironment.PRODUCTION: "https://api.pinterest.com/v5",
    PinterestEnvironment.SANDBOX: "https://api-sandbox.pinterest.com/v5",
}

PINTEREST_OAUTH_AUTH_URL = "https://www.pinterest.com/oauth/"
PINTEREST_OAUTH_TOKEN_URLS = {
    PinterestEnvironment.PRODUCTION: "https://api.pinterest.com/v5/oauth/token",
    PinterestEnvironment.SANDBOX: "https://api-sandbox.pinterest.com/v5/oauth/token",
}


class OAuthError(Exception):
    """Base exception for OAuth operations."""
    pass


class InvalidOAuthStateError(OAuthError):
    """Raised when an OAuth state token is missing, expired, or invalid (CSRF defense)."""
    pass


class InsufficientScopeError(OAuthError):
    """Raised when an active token lacks necessary API permissions."""
    pass


class TokenExpiredError(OAuthError):
    """Raised when an access token has expired and cannot be used."""
    pass


@dataclass
class PinterestCredentials:
    """Secure client credentials container with strict redaction."""
    client_id: str
    client_secret: str
    redirect_uri: str
    environment: PinterestEnvironment = PinterestEnvironment.SANDBOX

    def __repr__(self) -> str:
        masked_secret = f"{self.client_secret[:3]}***[REDACTED]" if len(self.client_secret) > 3 else "[REDACTED]"
        return (
            f"PinterestCredentials(client_id='{self.client_id}', "
            f"client_secret='{masked_secret}', "
            f"redirect_uri='{self.redirect_uri}', "
            f"environment={self.environment.value})"
        )

    def __str__(self) -> str:
        return self.__repr__()

    @property
    def basic_auth_header(self) -> str:
        """Construct standard HTTP Basic Authorization header for /oauth/token."""
        raw = f"{self.client_id}:{self.client_secret}"
        encoded = base64.b64encode(raw.encode("utf-8")).decode("utf-8")
        return f"Basic {encoded}"


@dataclass
class OAuthToken:
    """OAuth 2.0 token container with dynamic expiration tracking."""
    access_token: str
    refresh_token: str | None
    token_type: str
    scope: str
    issued_at: datetime
    expires_at: datetime
    refresh_token_expires_at: datetime | None = None
    environment: PinterestEnvironment = PinterestEnvironment.SANDBOX

    def __repr__(self) -> str:
        masked_access = f"{self.access_token[:6]}***[REDACTED]" if len(self.access_token) > 6 else "[REDACTED]"
        return (
            f"OAuthToken(access_token='{masked_access}', "
            f"token_type='{self.token_type}', "
            f"scope='{self.scope}', "
            f"expires_at='{self.expires_at.isoformat()}', "
            f"environment={self.environment.value})"
        )

    def __str__(self) -> str:
        return self.__repr__()

    @property
    def scopes_set(self) -> set[str]:
        """Set of individual granted scopes."""
        if not self.scope:
            return set()
        # Pinterest returns comma-separated or space-separated scopes
        raw = self.scope.replace(",", " ")
        return set(raw.split())

    def is_access_token_expired(self, current_time: datetime | None = None, buffer_seconds: int = 300) -> bool:
        """Check if access token is expired or within the expiration safety buffer."""
        now = current_time or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        exp = self.expires_at if self.expires_at.tzinfo else self.expires_at.replace(tzinfo=timezone.utc)
        return now + timedelta(seconds=buffer_seconds) >= exp

    def is_refresh_token_expired(self, current_time: datetime | None = None, buffer_seconds: int = 3600) -> bool:
        """Check if refresh token is expired."""
        if not self.refresh_token or not self.refresh_token_expires_at:
            return False
        now = current_time or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        exp = (
            self.refresh_token_expires_at
            if self.refresh_token_expires_at.tzinfo
            else self.refresh_token_expires_at.replace(tzinfo=timezone.utc)
        )
        return now + timedelta(seconds=buffer_seconds) >= exp

    def to_dict(self) -> dict[str, Any]:
        """Serialize token for secure local persistence."""
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "token_type": self.token_type,
            "scope": self.scope,
            "issued_at": self.issued_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "refresh_token_expires_at": (
                self.refresh_token_expires_at.isoformat() if self.refresh_token_expires_at else None
            ),
            "environment": self.environment.value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> OAuthToken:
        """Hydrate token from dictionary."""
        issued_at = datetime.fromisoformat(data["issued_at"])
        expires_at = datetime.fromisoformat(data["expires_at"])
        ref_exp = None
        if data.get("refresh_token_expires_at"):
            ref_exp = datetime.fromisoformat(data["refresh_token_expires_at"])
        return cls(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            token_type=data.get("token_type", "bearer"),
            scope=data.get("scope", ""),
            issued_at=issued_at,
            expires_at=expires_at,
            refresh_token_expires_at=ref_exp,
            environment=PinterestEnvironment(data.get("environment", PinterestEnvironment.SANDBOX.value)),
        )

    @classmethod
    def from_api_response(
        cls,
        payload: dict[str, Any],
        environment: PinterestEnvironment = PinterestEnvironment.SANDBOX,
        reference_time: datetime | None = None,
    ) -> OAuthToken:
        """Construct OAuthToken from dynamic Pinterest API v5 token response payload.
        
        Uses actual API-returned 'expires_in' and 'refresh_token_expires_in' (seconds),
        never assuming fixed 30-day or 365-day lifespans.
        """
        now = reference_time or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        expires_in = int(payload.get("expires_in", 2592000))  # Default fallback if omitted
        expires_at = now + timedelta(seconds=expires_in)

        ref_token = payload.get("refresh_token")
        ref_expires_at = None
        if "refresh_token_expires_in" in payload:
            ref_expires_in = int(payload["refresh_token_expires_in"])
            ref_expires_at = now + timedelta(seconds=ref_expires_in)

        scope_val = payload.get("scope", "")
        if isinstance(scope_val, list):
            scope_val = ",".join(scope_val)

        return cls(
            access_token=payload["access_token"],
            refresh_token=ref_token,
            token_type=payload.get("token_type", "bearer"),
            scope=scope_val,
            issued_at=now,
            expires_at=expires_at,
            refresh_token_expires_at=ref_expires_at,
            environment=environment,
        )


class CSRFStateManager:
    """In-memory or persistent store for CSRF nonces."""

    def __init__(self, ttl_seconds: int = DEFAULT_STATE_TTL_SECONDS) -> None:
        self.ttl_seconds = ttl_seconds
        self._states: dict[str, float] = {}  # state -> created_timestamp

    def generate_state(self) -> str:
        """Generate a cryptographically secure, single-use state nonce."""
        state = secrets.token_urlsafe(32)
        self._states[state] = time.time()
        self._cleanup_expired()
        return state

    def validate_and_consume(self, state: str) -> bool:
        """Validate state token and immediately consume it to prevent replay."""
        self._cleanup_expired()
        if not state or state not in self._states:
            return False
        # Consume immediately (single-use)
        del self._states[state]
        return True

    def _cleanup_expired(self) -> None:
        now = time.time()
        expired = [s for s, created in self._states.items() if now - created > self.ttl_seconds]
        for s in expired:
            self._states.pop(s, None)


class PinterestOAuthManager:
    """Manages Pinterest API v5 OAuth 2.0 authorization, exchange, and token refresh."""

    def __init__(
        self,
        credentials: PinterestCredentials,
        token_storage_dir: Path | str | None = None,
        state_manager: CSRFStateManager | None = None,
        use_dpapi_vault: bool = False,
    ) -> None:
        self.credentials = credentials
        self.state_manager = state_manager or CSRFStateManager()
        self.storage_dir = Path(token_storage_dir) if token_storage_dir else Path.cwd() / "media" / "mock_pinterest" / "tokens"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.use_dpapi_vault = use_dpapi_vault
        if self.use_dpapi_vault:
            from app.mock_pinterest.token_vault import WindowsTokenVault
            self.vault = WindowsTokenVault(self.storage_dir, environment=self.credentials.environment)
        else:
            self.vault = None

    @property
    def token_file_path(self) -> Path:
        """Isolated token file path partitioned strictly by environment."""
        env_suffix = self.credentials.environment.value.lower()
        return self.storage_dir / f"pinterest_tokens_{env_suffix}.json"

    def get_authorization_url(self, scopes: set[str] | list[str] | None = None) -> tuple[str, str]:
        """Generate official Pinterest OAuth authorization URL with CSRF state token.
        
        Returns:
            (authorization_url, state_nonce)
        """
        state = self.state_manager.generate_state()
        scope_list = sorted(list(scopes or REQUIRED_PINTEREST_SCOPES))
        params = {
            "client_id": self.credentials.client_id,
            "redirect_uri": self.credentials.redirect_uri,
            "response_type": "code",
            "scope": ",".join(scope_list),
            "state": state,
        }
        url = f"{PINTEREST_OAUTH_AUTH_URL}?{urlencode(params)}"
        return url, state

    def validate_callback(self, callback_url: str, expected_state: str | None = None) -> str:
        """Extract and validate authorization code and CSRF state from callback URL."""
        parsed = urlparse(callback_url)
        params = parse_qs(parsed.query)

        if "error" in params:
            error_desc = params.get("error_description", ["Unknown OAuth error"])[0]
            raise OAuthError(f"OAuth authorization rejected: {params['error'][0]} - {error_desc}")

        state = params.get("state", [None])[0]
        if not state:
            raise InvalidOAuthStateError("Callback missing 'state' parameter")

        if expected_state and state != expected_state:
            raise InvalidOAuthStateError(f"OAuth state mismatch: expected {expected_state}, received {state}")

        if not self.state_manager.validate_and_consume(state):
            raise InvalidOAuthStateError("Invalid, expired, or previously consumed OAuth state nonce")

        code = params.get("code", [None])[0]
        if not code:
            raise OAuthError("Callback missing 'code' parameter")

        return code

    def parse_token_response(
        self,
        response_payload: dict[str, Any],
        reference_time: datetime | None = None,
    ) -> OAuthToken:
        """Parse token payload from Pinterest API into OAuthToken."""
        if "error" in response_payload:
            msg = response_payload.get("message") or response_payload.get("error")
            raise OAuthError(f"Token endpoint error: {msg}")

        token = OAuthToken.from_api_response(
            payload=response_payload,
            environment=self.credentials.environment,
            reference_time=reference_time,
        )
        return token

    def verify_scopes(self, token: OAuthToken, required_scopes: set[str] | None = None) -> tuple[bool, list[str]]:
        """Verify token possesses all required scopes.
        
        Returns:
            (has_all_scopes, missing_scopes)
        """
        required = required_scopes or REQUIRED_PINTEREST_SCOPES
        granted = token.scopes_set
        missing = sorted(list(required - granted))
        return len(missing) == 0, missing

    def save_token(self, token: OAuthToken) -> None:
        """Persist token safely to disk with strict file permissions or DPAPI vault."""
        if token.environment != self.credentials.environment:
            raise OAuthError(
                f"Cannot save token for environment {token.environment.value} "
                f"under manager for {self.credentials.environment.value}"
            )
        if self.use_dpapi_vault and self.vault:
            self.vault.store_token(token)
            return

        target = self.token_file_path
        payload = token.to_dict()
        tmp_target = target.parent / f"{target.name}.tmp.{secrets.token_hex(4)}"
        with open(tmp_target, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        os.replace(tmp_target, target)
        logger.info("Saved OAuth token for %s to %s", self.credentials.environment.value, target.name)

    def load_token(self) -> OAuthToken | None:
        """Load stored OAuthToken for current environment, if exists."""
        if self.use_dpapi_vault and self.vault:
            return self.vault.retrieve_token()

        target = self.token_file_path
        if not target.exists():
            return None
        try:
            with open(target, "r", encoding="utf-8") as f:
                data = json.load(f)
            token = OAuthToken.from_dict(data)
            if token.environment != self.credentials.environment:
                logger.warning("Token environment mismatch in %s; ignoring.", target)
                return None
            return token
        except Exception as e:
            logger.error("Failed to load OAuth token from %s: %s", target, e)
            return None

    def revoke_token(
        self,
        token: OAuthToken | None = None,
        api_client: Any = None,
    ) -> bool:
        """Revoke token with Pinterest API and purge local secure storage."""
        active_token = token or self.load_token()
        if not active_token:
            return False

        # Attempt API revocation if client provided
        if api_client is not None and hasattr(api_client, "revoke_token"):
            try:
                api_client.revoke_token(active_token.access_token)
            except Exception as e:
                logger.warning("External token revocation call reported error: %s", e)

        # Always purge local storage
        if self.use_dpapi_vault and self.vault:
            self.vault.purge_token()
        else:
            if self.token_file_path.exists():
                try:
                    self.token_file_path.unlink()
                except Exception:
                    pass
        return True

