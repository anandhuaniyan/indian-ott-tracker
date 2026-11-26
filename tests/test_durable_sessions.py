"""Redis resurrection cannot change primary-ledger authorization."""
import pytest
from fastapi import HTTPException
from sqlalchemy import update, func
from app.core import durable_sessions as ledger, user_auth as user, session_auth as admin


@pytest.mark.parametrize("kind", ["user", "admin"])
def test_redis_restore_cannot_resurrect_revocation(kind):
    module = user if kind == "user" else admin
    token = user.create_user_session(123) if kind == "user" else admin.create_session()
    sid = module._signer().loads(token)["sid"]
    module._redis_client().setex(module._session_key(sid), 3600, "123:0" if kind == "user" else "1")
    (user.revoke_user_session if kind == "user" else admin.revoke_session)(token)
    module._redis_client().setex(module._session_key(sid), 3600, "123:0" if kind == "user" else "1")
    if kind == "user":
        assert user._session_identity(token) is None
    else:
        with pytest.raises(HTTPException):
            admin.require_admin_session(token, None, None)


@pytest.mark.parametrize("kind", ["user", "admin"])
def test_redis_unavailable_does_not_affect_ledger_sessions(monkeypatch, kind):
    module = user if kind == "user" else admin
    monkeypatch.setattr(module, "_redis_client", lambda: (_ for _ in ()).throw(ConnectionError()))
    token = user.create_user_session(123) if kind == "user" else admin.create_session()
    if kind == "user":
        assert user._session_identity(token) == (123, 0)
        user.revoke_user_session(token)
        assert user._session_identity(token) is None
    else:
        assert admin.require_admin_session(token, None, None)
        admin.revoke_session(token)
        with pytest.raises(HTTPException):
            admin.require_admin_session(token, None, None)


def test_missing_ledger_record_is_never_imported_from_redis():
    sid = "synthetic-legacy-session"
    user._redis_client().setex(user._session_key(sid), 3600, "123:0")
    token = user._signer().dumps({"uid": 123, "ver": 0, "sid": sid})
    assert user._session_identity(token) is None


def test_database_expiry_is_independent_of_signature_expiry():
    token = user.create_user_session(123)
    with ledger.SessionLocal.begin() as db:
        db.execute(update(ledger.sessions).values(expires_at=func.now()))
    assert user._session_identity(token) is None


def test_collision_cannot_reactivate_revoked_record():
    ledger.issue("user", "fixed", "legacy", "123:0", 3600)
    ledger.revoke("user", "fixed")
    with pytest.raises(Exception):
        ledger.issue("user", "fixed", "legacy", "123:0", 3600)
    assert not ledger.valid("user", "fixed", "legacy", "123:0")


def test_generation_and_identity_must_match_authority():
    ledger.issue("user", "fixed", "legacy", "123:0", 3600)
    assert not ledger.valid("user", "fixed", "other", "123:0")
    assert not ledger.valid("user", "fixed", "legacy", "123:1")
    assert not ledger.valid("admin", "fixed", "legacy", "123:0")


def test_authority_deadline_and_bounded_backlog(monkeypatch):
    import threading
    gate = threading.Event()
    finished = threading.Event()
    monkeypatch.setattr(ledger, "AUTHORITY_TIMEOUT_SECONDS", 0.02)

    @ledger._bounded
    def stalled():
        try:
            gate.wait(1)
        finally:
            finished.set()

    try:
        with pytest.raises(RuntimeError, match="unavailable"):
            stalled()
    finally:
        gate.set()
        assert finished.wait(1)
    held = 0
    try:
        while ledger._slots.acquire(blocking=False):
            held += 1
        assert not ledger.valid("user", "fixed", "legacy", "123:0")
        with pytest.raises(HTTPException) as error:
            user.create_user_session(123)
        assert error.value.status_code == 503
    finally:
        for _ in range(held):
            ledger._slots.release()


def test_commit_failure_never_acknowledges_logout_or_issues_cookie(monkeypatch):
    from contextlib import contextmanager
    token = user.create_user_session(123)

    @contextmanager
    def failed_commit(**kwargs):
        with ledger.SessionLocal() as db:
            try:
                yield db
                raise ConnectionError("Synthetic commit failure")
            finally:
                db.rollback()

    monkeypatch.setattr(ledger, "_transaction", failed_commit)
    for action in [lambda: user.create_user_session(123), lambda: user.revoke_user_session(token)]:
        with pytest.raises(HTTPException) as error:
            action()
        assert error.value.status_code == 503
