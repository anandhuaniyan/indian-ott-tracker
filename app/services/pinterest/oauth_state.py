"""Short-lived, single-use Pinterest OAuth state bound to an admin session."""

from __future__ import annotations

import hashlib
import logging
import secrets

import redis

from app.config.settings import settings


STATE_TTL_SECONDS = 600
logger = logging.getLogger(__name__)


def _key(state: str) -> str:
    return f"pinterest_oauth_state:{hashlib.sha256(state.encode()).hexdigest()}"


def _client():
    return redis.from_url(
        settings.REDIS_URL,
        socket_connect_timeout=1.0,
        socket_timeout=1.0,
    )


def create_state(admin_session_id: str) -> str:
    state = secrets.token_urlsafe(32)
    try:
        _client().setex(_key(state), STATE_TTL_SECONDS, admin_session_id)
    except Exception as exc:
        logger.error("Redis Pinterest OAuth state store unavailable: %s", type(exc).__name__)
        raise
    return state


def consume_state(state: str) -> str | None:
    try:
        # getdel ensures one-time consumption atomically
        stored = _client().getdel(_key(state))
    except Exception as exc:
        logger.error("Redis Pinterest OAuth state validation unavailable: %s", type(exc).__name__)
        return None

    if stored is None:
        return None

    return stored.decode() if isinstance(stored, bytes) else str(stored)


def _reset_oauth_states_for_tests() -> None:
    # Redis takes care of isolation when using random states, 
    # but for unit tests we could optionally flush the db if needed.
    pass
