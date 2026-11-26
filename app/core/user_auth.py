"""Normal website-user authentication, separate from administrator sessions."""

import hashlib
import secrets

import redis
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Cookie, Depends, HTTPException, Request, status
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.database.connection import get_db
from app.models.community_rating import User
from app.core import session_policy, durable_sessions

USER_COOKIE = "ott_user_session"
USER_SESSION_TTL_SECONDS = 60 * 60 * 24 * 30
_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_user_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (InvalidHashError, VerificationError, VerifyMismatchError):
        return False


def _signer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(settings.SECRET_KEY, salt="user-session")


def _session_key(session_id: str) -> str:
    digest = hashlib.sha256(session_id.encode()).hexdigest()
    return f"user_session:{digest}"


def _redis_client():
    return redis.from_url(
        settings.REDIS_URL,
        socket_connect_timeout=0.2,
        socket_timeout=0.2,
    )


def create_user_session(user_id: int, session_version: int = 0) -> str:
    session_id = secrets.token_urlsafe(32)
    try:
        durable_sessions.issue("user", session_id, session_policy.SESSION_GENERATION,
                               f"{user_id}:{session_version}", USER_SESSION_TTL_SECONDS)
    except Exception:
        raise HTTPException(503, "Login is temporarily unavailable. Please retry") from None
    return _signer().dumps(
        {"uid": user_id, "sid": session_id, "ver": session_version,
         "generation": session_policy.SESSION_GENERATION}
    )


def _session_identity(token: str | None) -> tuple[int, int] | None:
    if not token:
        return None
    try:
        payload = _signer().loads(token, max_age=USER_SESSION_TTL_SECONDS)
        if not isinstance(payload, dict) or not session_policy.generation_is_current(payload):
            return None
        session_id = payload.get("sid")
        user_id = payload.get("uid")
        session_version = payload.get("ver", 0)
        if (
            not isinstance(session_id, str) or not session_id
            or type(user_id) is not int or user_id <= 0
            or type(session_version) is not int or session_version < 0
        ):
            return None
    except (BadSignature, SignatureExpired):
        return None

    return ((user_id, session_version) if durable_sessions.valid(
        "user", session_id, session_policy.SESSION_GENERATION, f"{user_id}:{session_version}"
    ) else None)


def _session_user_id(token: str | None) -> int | None:
    identity = _session_identity(token)
    return identity[0] if identity else None


def require_user(
    token: str | None = Cookie(default=None, alias=USER_COOKIE),
    db: Session = Depends(get_db),
) -> User:
    identity = _session_identity(token)
    user_id = identity[0] if identity else None
    user = db.get(User, user_id) if user_id is not None else None
    if (
        user is None
        or not user.is_active
        or identity is None
        or identity[1] != user.auth_session_version
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User login required",
        )
    return user


def revoke_user_session(token: str | None) -> None:
    if not token:
        return
    try:
        payload = _signer().loads(token, max_age=USER_SESSION_TTL_SECONDS)
        session_id = payload.get("sid") if isinstance(payload, dict) else None
        if not isinstance(session_id, str) or not session_id:
            return
    except (BadSignature, SignatureExpired):
        return
    # Commit an idempotent revocation before acknowledging logout.
    try:
        durable_sessions.revoke("user", session_id)
    except Exception:
        raise HTTPException(503, "Logout could not be completed; please retry") from None


def require_user_same_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if not origin:
        return
    allowed = {
        item.strip().rstrip("/")
        for item in settings.FRONTEND_ORIGINS.split(",")
        if item.strip()
    }
    allowed.add(settings.SITE_URL.rstrip("/"))
    if origin.rstrip("/") not in allowed:
        raise HTTPException(403, "Cross-origin user request rejected")


def _reset_user_session_store_for_tests() -> None:
    """Compatibility hook: authentication no longer has a process-local store."""
