"""Single-use OAuth proof for cross-site redirects; no authentication cookie is weakened."""
import hashlib
import secrets
import time

import redis
from itsdangerous import URLSafeTimedSerializer

from app.config.settings import settings
from app.core import session_auth, user_auth
from app.models.community_rating import User

STATE_TTL_SECONDS = 600
BINDING_COOKIE = "__Host-ott_instagram_oauth"


def _client():
    return redis.from_url(settings.REDIS_URL, socket_connect_timeout=1, socket_timeout=1)


def _digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _key(state):
    return "instagram_oauth_state:" + _digest(state)


def _signer():
    return URLSafeTimedSerializer(settings.ADMIN_SESSION_SECRET or settings.SECRET_KEY,
                                  salt="instagram-oauth-attempt-v2")


def _session_reference(request, identity):
    # The initiating route already authenticated this browser. Persist only an
    # opaque Redis session key and expiry, never its signed authentication cookie.
    if identity.startswith("user:"):
        payload, issued = user_auth._signer().loads(
            request.cookies.get(user_auth.USER_COOKIE, ""),
            max_age=user_auth.USER_SESSION_TTL_SECONDS, return_timestamp=True)
        if identity != f"user:{payload['uid']}":
            raise ValueError("session mismatch")
        return {"kind": "user", "key": user_auth._session_key(payload["sid"]),
                "uid": payload["uid"], "ver": payload.get("ver", 0),
                "expires": int(issued.timestamp()) + user_auth.USER_SESSION_TTL_SECONDS}
    payload, issued = session_auth._signer().loads(
        request.cookies.get(session_auth.COOKIE, ""),
        max_age=session_auth.SESSION_TTL_SECONDS, return_timestamp=True)
    if not payload.get("admin") or not secrets.compare_digest(payload["sid"], identity):
        raise ValueError("session mismatch")
    return {"kind": "admin", "key": session_auth._session_key(payload["sid"]),
            "cv": payload["cv"],
            "expires": int(issued.timestamp()) + session_auth.SESSION_TTL_SECONDS}


def _session_is_active(client, reference, db=None):
    if reference["expires"] <= time.time():
        return False
    stored = client.get(reference["key"])
    if isinstance(stored, bytes):
        stored = stored.decode()
    if reference["kind"] == "admin":
        return stored == "1" and secrets.compare_digest(reference["cv"], session_auth._credential_version())
    if reference["kind"] != "user" or stored != f"{reference['uid']}:{reference['ver']}":
        return False
    if db is None:
        return True  # require_admin_session already checked the role at initiation
    user = db.get(User, reference["uid"])
    return bool(user and user.is_active and user.role == "ADMIN"
                and user.auth_session_version == reference["ver"])


def create_state(request, identity):
    client = _client()
    reference = _session_reference(request, identity)
    if not _session_is_active(client, reference):
        raise ValueError("shared session store required")
    state, browser_proof = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    record = _signer().dumps({"proof": _digest(browser_proof), "session": reference})
    client.setex(_key(state), STATE_TTL_SECONDS, record)
    return state, browser_proof


def validate_state(state, browser_proof, db):
    if not isinstance(state, str) or not 20 <= len(state) <= 200:
        return False
    try:
        client = _client()
        # Consume before comparing proof: every callback attempt is single-use.
        record = client.getdel(_key(state))
        if not record or not isinstance(browser_proof, str) or not 20 <= len(browser_proof) <= 200:
            return False
        if isinstance(record, bytes):
            record = record.decode()
        payload = _signer().loads(record, max_age=STATE_TTL_SECONDS)
        return (secrets.compare_digest(payload["proof"], _digest(browser_proof))
                and _session_is_active(client, payload["session"], db))
    except Exception:
        # Missing Redis, revoked session, corrupt/tampered record or expired signature.
        return False
