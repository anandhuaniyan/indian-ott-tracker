"""Revocable cookie-based administrator authentication."""

import hashlib
import hmac
import secrets

from fastapi import Cookie, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import redis

from app.config.settings import settings
from app.core.user_auth import USER_COOKIE, _session_identity
from app.database.connection import get_db
from app.models.community_rating import User
from app.core import session_policy, durable_sessions

COOKIE = "ott_admin_session"
SESSION_TTL_SECONDS = 60 * 60 * 8


def _signer():
    return URLSafeTimedSerializer(
        settings.ADMIN_SESSION_SECRET or settings.SECRET_KEY,
        salt="admin-session",
    )


def _credential_version() -> str:
    return hashlib.sha256(settings.ADMIN_PASSWORD_HASH.encode()).hexdigest()


def _session_key(session_id: str) -> str:
    return f"admin_session:{hashlib.sha256(session_id.encode()).hexdigest()}"


def _redis_client():
    return redis.from_url(
        settings.REDIS_URL,
        socket_connect_timeout=0.2,
        socket_timeout=0.2,
    )


def verify_password(value: str) -> bool:
    # ADMIN_PASSWORD_HASH format: pbkdf2_sha256$iterations$salt_hex$digest_hex
    try:
        scheme, rounds, salt, digest = settings.ADMIN_PASSWORD_HASH.split("$")
        if scheme != "pbkdf2_sha256": return False
        actual = hashlib.pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), int(rounds)).hex()
        return hmac.compare_digest(actual, digest)
    except ValueError: return False


def create_session() -> str:
    session_id = secrets.token_urlsafe(32)
    try:
        durable_sessions.issue("admin", session_id, session_policy.SESSION_GENERATION,
                               _credential_version(), SESSION_TTL_SECONDS)
    except Exception:
        raise HTTPException(503, "Login is temporarily unavailable. Please retry") from None
    return _signer().dumps(
        {"admin": True, "sid": session_id, "cv": _credential_version(),
         "generation": session_policy.SESSION_GENERATION}
    )


def require_admin_session(
    ott_admin_session: str | None = Cookie(default=None),
    ott_user_session: str | None = Cookie(default=None, alias=USER_COOKIE),
    db: Session = Depends(get_db),
):
    authenticated_non_admin = False
    user_identity = _session_identity(ott_user_session)
    user_id = user_identity[0] if user_identity else None
    if user_id is not None:
        user = db.get(User, user_id)
        if (
            user is None
            or not user.is_active
            or user_identity is None
            or user_identity[1] != user.auth_session_version
        ):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin login required")
        if user.role == "ADMIN":
            return f"user:{user.id}"
        authenticated_non_admin = True
    if not ott_admin_session:
        code = status.HTTP_403_FORBIDDEN if authenticated_non_admin else status.HTTP_401_UNAUTHORIZED
        detail = "Administrator access required" if authenticated_non_admin else "Admin login required"
        raise HTTPException(status_code=code, detail=detail)
    try:
        payload = _signer().loads(ott_admin_session, max_age=SESSION_TTL_SECONDS)
        if not isinstance(payload, dict) or not session_policy.generation_is_current(payload):
            raise ValueError
        session_id = payload.get("sid")
        if (
            payload.get("admin") is not True
            or not isinstance(session_id, str) or not session_id
            or not isinstance(payload.get("cv"), str)
            or not hmac.compare_digest(payload["cv"].encode(), _credential_version().encode())
        ):
            raise ValueError
        if not durable_sessions.valid("admin", session_id, session_policy.SESSION_GENERATION,
                                      _credential_version()):
            raise ValueError
        return session_id
    except (BadSignature, SignatureExpired, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin login required")


def revoke_session(token: str | None) -> None:
    if not token:
        return
    try:
        payload = _signer().loads(token, max_age=SESSION_TTL_SECONDS)
        session_id = payload.get("sid") if isinstance(payload, dict) else None
        if not isinstance(session_id, str) or not session_id:
            return
    except (BadSignature, SignatureExpired):
        return
    try:
        durable_sessions.revoke("admin", session_id)
    except Exception:
        raise HTTPException(503, "Logout could not be completed; please retry") from None


def _reset_session_store_for_tests() -> None:
    """Compatibility hook: authentication no longer has a process-local store."""


def require_same_origin(request: Request):
    """Reject cross-origin cookie-authenticated mutations while allowing non-browser clients."""
    origin = request.headers.get("origin")
    if not origin:
        return
    allowed = {item.strip().rstrip("/") for item in settings.FRONTEND_ORIGINS.split(",") if item.strip()}
    allowed.add(settings.SITE_URL.rstrip("/"))
    if origin.rstrip("/") not in allowed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-origin admin request rejected")
