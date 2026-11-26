"""Cross-process revocation/compatibility security regressions; no live stores."""
import hashlib
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app.core import session_auth as admin, user_auth as user
from app.config.settings import settings


def validate_admin(token):
    return admin.require_admin_session(token, None, None)


def test_legacy_admin_survives_process_cache_loss():
    token = admin.create_session()
    admin._reset_session_store_for_tests()
    assert validate_admin(token)


def test_user_logout_after_process_cache_loss_revokes_shared_session():
    token = user.create_user_session(123, 0)
    user._reset_user_session_store_for_tests()
    assert user._session_identity(token) == (123, 0)
    user.revoke_user_session(token)
    user._reset_user_session_store_for_tests()
    revoked = user._session_identity(token) is None
    assert revoked


@pytest.mark.parametrize('kind', ['user', 'admin'])
def test_independent_sessions_and_idempotent_cross_process_logout(kind):
    create = (lambda: user.create_user_session(123)) if kind == 'user' else admin.create_session
    revoke = user.revoke_user_session if kind == 'user' else admin.revoke_session
    first, second = create(), create()
    revoke(first)
    revoke(first)
    if kind == 'user':
        assert user._session_identity(first) is None
        assert user._session_identity(second) == (123, 0)
    else:
        with pytest.raises(HTTPException) as error:
            validate_admin(first)
        assert error.value.status_code == 401
        assert validate_admin(second)


@pytest.mark.parametrize('module', [user, admin])
def test_storage_outage_never_uses_stale_local_auth(monkeypatch, module):
    token = user.create_user_session(123) if module is user else admin.create_session()
    def unavailable():
        raise ConnectionError('synthetic outage')
    from app.core import durable_sessions
    monkeypatch.setattr(durable_sessions, 'SessionLocal', unavailable)
    if module is user:
        assert user._session_identity(token) is None
    else:
        with pytest.raises(HTTPException) as error:
            validate_admin(token)
        assert error.value.status_code == 401
    create = (lambda: user.create_user_session(123)) if module is user else admin.create_session
    revoke = user.revoke_user_session if module is user else admin.revoke_session
    for action in [create, lambda: revoke(token)]:
        with pytest.raises(HTTPException) as error:
            action()
        assert error.value.status_code == 503


@pytest.mark.parametrize('module', [user, admin])
def test_signed_session_expiration_and_tampering(module):
    token = user.create_user_session(123) if module is user else admin.create_session()
    clock = 'itsdangerous.timed.time.time'
    import time
    ttl = user.USER_SESSION_TTL_SECONDS if module is user else admin.SESSION_TTL_SECONDS
    with patch(clock, return_value=time.time() + ttl + 2):
        if module is user:
            assert user._session_identity(token) is None
        else:
            with pytest.raises(HTTPException):
                validate_admin(token)
    corrupted = token + 'invalid'
    if module is user:
        assert user._session_identity(corrupted) is None
    else:
        with pytest.raises(HTTPException):
            validate_admin(corrupted)


@pytest.mark.parametrize('payload', [[], {'admin':True, 'sid':'x', 'cv':[]}, {'admin':True, 'sid':'', 'cv':'x'}, {'admin':True, 'sid':'x','cv':'é'*64}])
def test_malformed_signed_admin_payload_denied(payload):
    with pytest.raises(HTTPException) as error:
        validate_admin(admin._signer().dumps(payload))
    assert error.value.status_code == 401


@pytest.mark.parametrize('payload', [[], {'uid':True,'sid':'x'}, {'uid':1,'sid':'x','ver':False}, {'uid':1,'sid':''}])
def test_malformed_signed_user_payload_denied(payload):
    assert user._session_identity(user._signer().dumps(payload)) is None


def test_password_hash_and_credential_rotation(monkeypatch):
    salt = b'synthetic-test-salt'
    digest = hashlib.pbkdf2_hmac('sha256', b'Good-Test-Password', salt, 1000).hex()
    monkeypatch.setattr(settings, 'ADMIN_PASSWORD_HASH', f'pbkdf2_sha256$1000${salt.hex()}${digest}')
    assert admin.verify_password('Good-Test-Password')
    assert not admin.verify_password('wrong')
    token = admin.create_session()
    monkeypatch.setattr(settings, 'ADMIN_PASSWORD_HASH', 'changed')
    with pytest.raises(HTTPException):
        validate_admin(token)
    hashed = user.hash_password('Good-Test-Password')
    assert user.verify_user_password(hashed, 'Good-Test-Password')
    assert not user.verify_user_password(hashed, 'wrong')


def test_no_shared_record_requires_reauthentication():
    token = admin._signer().dumps({'admin':True,'sid':'unpersisted','cv':admin._credential_version()})
    with pytest.raises(HTTPException) as error:
        validate_admin(token)
    assert error.value.status_code == 401


def test_signing_secret_rotation_rejects_existing_sessions(monkeypatch):
    user_token, admin_token = user.create_user_session(123), admin.create_session()
    monkeypatch.setattr(settings, 'SECRET_KEY', 'synthetic-rotated-user-key')
    monkeypatch.setattr(settings, 'ADMIN_SESSION_SECRET', 'synthetic-rotated-admin-key')
    assert user._session_identity(user_token) is None
    with pytest.raises(HTTPException) as error:
        validate_admin(admin_token)
    assert error.value.status_code == 401
