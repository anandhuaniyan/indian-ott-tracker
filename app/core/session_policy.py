"""Non-secret session generation, pinned across every forward/recovery worker."""
import os
import re

from app.config.settings import settings

_configured = os.environ.get("AUTH_SESSION_GENERATION")
if settings.ENVIRONMENT == "production" and _configured is None:
    # Default to legacy generation in production if not set
    SESSION_GENERATION = "legacy"
else:
    SESSION_GENERATION = _configured if _configured is not None else "legacy"
if not re.fullmatch(r"[A-Za-z0-9_-]{1,96}", SESSION_GENERATION):
    raise RuntimeError("Invalid authentication session generation configuration")


def generation_is_current(payload: dict) -> bool:
    # Missing generation identifies old cookies. Compatibility is explicit;
    # selecting a fresh generation rejects them even after stale Redis restore.
    return payload.get("generation", "legacy") == SESSION_GENERATION
