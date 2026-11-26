"""Session-reset and ongoing WebSocket revocation, with no external services."""
import asyncio
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from starlette.websockets import WebSocketDisconnect

from app.core import session_policy, session_auth, user_auth
from app.core.websocket_auth import SessionWebSocket


def test_generation_reset_invalidates_users_and_admins_even_if_redis_records_return(monkeypatch):
    monkeypatch.setattr(session_policy, 'SESSION_GENERATION', 'before-reset')
    user = user_auth.create_user_session(123)
    admin = session_auth.create_session()
    assert user_auth._session_identity(user) == (123, 0)
    assert session_auth.require_admin_session(admin, None, None)
    # Redis records are deliberately retained: reset is outside Redis history.
    monkeypatch.setattr(session_policy, 'SESSION_GENERATION', 'after-reset')
    assert user_auth._session_identity(user) is None
    with pytest.raises(HTTPException) as error:
        session_auth.require_admin_session(admin, None, None)
    assert error.value.status_code == 401
    fresh = user_auth.create_user_session(123)
    assert user_auth._session_identity(fresh) == (123, 0)


def test_legacy_cookie_compatibility_is_explicit(monkeypatch):
    monkeypatch.setattr(session_policy, 'SESSION_GENERATION', 'legacy')
    token = user_auth.create_user_session(123)
    payload = user_auth._signer().loads(token)
    payload.pop('generation')
    legacy = user_auth._signer().dumps(payload)
    assert user_auth._session_identity(legacy) == (123, 0)
    monkeypatch.setattr(session_policy, 'SESSION_GENERATION', 'reset')
    assert user_auth._session_identity(legacy) is None


@pytest.mark.parametrize('value,expected', [(None,7),('',7),('invalid label',7),('legacy',0),('approved-reset',0)])
def test_production_generation_configuration_fails_closed(value,expected):
    env={**os.environ,'ENVIRONMENT':'production'}
    env.pop('AUTH_SESSION_GENERATION',None)
    if value is not None:env['AUTH_SESSION_GENERATION']=value
    # No configuration values or import tracebacks are printed.
    code='import sys\ntry:\n import app.core.session_policy\nexcept RuntimeError:\n sys.exit(7)'
    result=subprocess.run([sys.executable,'-c',code],env=env,capture_output=True,timeout=5)
    assert result.returncode==expected


class Socket:
    def __init__(self):
        self.incoming = asyncio.Queue()
        self.sent = []
        self.close_code = None
    async def accept(self):
        pass
    async def receive_text(self):
        return await self.incoming.get()
    async def send_json(self, value):
        self.sent.append(value)
    async def close(self, code=1000, reason=None):
        self.close_code = code


@pytest.mark.parametrize('mode', ['inbound', 'outbound', 'idle', 'backend-error', 'timeout'])
def test_live_socket_revocation_is_fail_closed(monkeypatch, mode):
    from app.core import websocket_auth
    monkeypatch.setattr(websocket_auth, 'RECHECK_SECONDS', .01)
    monkeypatch.setattr(websocket_auth, 'VALIDATION_TIMEOUT_SECONDS', .02)
    async def run():
        valid = [True]
        def validate():
            if not valid[0] and mode=='backend-error':
                raise ConnectionError('synthetic unavailable store')
            if not valid[0] and mode=='timeout':
                import time
                time.sleep(.05)
            return valid[0]
        raw=Socket()
        guard=SessionWebSocket(raw, validate)
        try:
            await guard.accept()
            valid[0]=False
            if mode=='inbound':
                raw.incoming.put_nowait('action')
                with pytest.raises(WebSocketDisconnect):
                    await guard.receive_text()
            elif mode=='outbound':
                with pytest.raises(WebSocketDisconnect):
                    await guard.send_json({'private':'fixture'})
                assert not raw.sent
            else:
                await asyncio.wait_for(guard.closed.wait(), .3)
            assert raw.close_code==1008
        finally:
            await guard.stop()
    asyncio.run(run())


def test_failed_handshake_does_not_accept_socket():
    async def run():
        raw=Socket()
        guard=SessionWebSocket(raw, lambda:False)
        with pytest.raises(WebSocketDisconnect):
            await guard.accept()
        assert raw.close_code==1008
        assert guard.watcher is None
        await guard.stop()
    asyncio.run(run())


def test_disconnected_transport_does_not_interrupt_guard_cleanup():
    async def run():
        class DisconnectedSocket(Socket):
            async def close(self,code=1000,reason=None):
                raise OSError('synthetic disconnected transport')
        guard=SessionWebSocket(DisconnectedSocket(),lambda:False)
        assert not await guard.authorized()
        assert guard.closed.is_set()
        await guard.stop()
    asyncio.run(run())


@pytest.mark.parametrize('active,version,expected', [(True,0,True),(False,0,False),(True,1,False)])
def test_socket_rechecks_account_state(monkeypatch,active,version,expected):
    from app.api.v1 import games_multiplayer as transport
    monkeypatch.setattr(transport,'_session_identity',lambda _: (1,0))
    class DB:
        def __enter__(self):return self
        def __exit__(self,*_):pass
        def get(self,*_):return SimpleNamespace(is_active=active,auth_session_version=version)
    monkeypatch.setattr(transport,'SessionLocal',DB)
    assert transport._socket_session_valid('synthetic', (1,0)) is expected
