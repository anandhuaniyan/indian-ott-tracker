"""Real Starlette lifecycle; synthetic ASGI only, no network/services."""
import asyncio

import pytest
from starlette.websockets import WebSocket, WebSocketDisconnect, WebSocketState

from app.core.websocket_auth import SessionWebSocket


class Transport:
    def __init__(self):
        self.inbound = asyncio.Queue()
        self.inbound.put_nowait({'type': 'websocket.connect'})
        self.sent = []
        self.raw = WebSocket({'type': 'websocket', 'path': '/api/v1/multiplayer/ws/ABC234'}, self.inbound.get, self.send)

    async def send(self, message):
        self.sent.append(message)


def run(coro):
    return asyncio.run(asyncio.wait_for(coro, 10))


@pytest.mark.parametrize('ordering', ['before_receive', 'scheduled_receive', 'waiting_receive'])
def test_server_close_is_expected_disconnect_not_runtimeerror(ordering):
    async def case():
        transport = Transport()
        guard = SessionWebSocket(transport.raw, lambda: True)
        await guard.accept()
        try:
            if ordering == 'before_receive':
                await guard.close(code=1012)
                assert transport.raw.application_state == WebSocketState.DISCONNECTED
                assert guard.closed.is_set()
                with pytest.raises(WebSocketDisconnect):
                    await guard.receive_text()
            else:
                receive = asyncio.create_task(guard.receive_text())
                if ordering == 'scheduled_receive':
                    # Wrapper has scheduled its raw receive, but raw receive has
                    # not started yet: this is the deterministic failing race.
                    await asyncio.sleep(0)
                else:
                    await asyncio.sleep(0)
                    await asyncio.sleep(0)
                await guard.close(code=1012)
                with pytest.raises(WebSocketDisconnect):
                    await receive
            assert sum(m['type'] == 'websocket.close' for m in transport.sent) == 1
        finally:
            await guard.stop()
        assert guard.watcher.done()
    run(case())


def test_normal_client_disconnect_and_repeated_cleanup():
    async def case():
        transport = Transport()
        guard = SessionWebSocket(transport.raw, lambda: True)
        await guard.accept()
        transport.inbound.put_nowait({'type': 'websocket.disconnect', 'code': 1000})
        with pytest.raises(WebSocketDisconnect) as error:
            await guard.receive_text()
        assert error.value.code == 1000
        await guard.stop()
        await guard.stop()
        await guard.close()
        assert guard.closed.is_set() and guard.watcher.done()
        assert not any(m['type'] == 'websocket.close' for m in transport.sent)
    run(case())


def test_unexpected_receive_and_close_errors_are_visible():
    async def case():
        for operation in ['receive', 'close']:
            transport = Transport()
            guard = SessionWebSocket(transport.raw, lambda: True)
            await guard.accept()
            async def broken(*args, **kwargs):
                raise RuntimeError('unexpected application failure')
            setattr(transport.raw, 'receive_text' if operation == 'receive' else 'close', broken)
            try:
                with pytest.raises(RuntimeError, match='unexpected application failure'):
                    await (guard.receive_text() if operation == 'receive' else guard.close())
            finally:
                await guard.stop()
    run(case())


def test_cancellation_during_receive_cleanup_propagates_and_drains_tasks():
    async def case():
        transport = Transport()
        started, cleaning = asyncio.Event(), asyncio.Event()
        async def slow_receive():
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                cleaning.set()
                await asyncio.Event().wait()
        transport.raw.receive_text = slow_receive
        guard = SessionWebSocket(transport.raw, lambda: True)
        await guard.accept()
        before = set(asyncio.all_tasks())
        receiving = asyncio.create_task(guard.receive_text())
        await started.wait()
        receiving.cancel()
        await cleaning.wait()
        # A second cancellation while the transport is draining must not leak
        # either helper task or the watcher, or erase the original cancellation.
        receiving.cancel()
        try:
            with pytest.raises(asyncio.CancelledError):
                await receiving
        finally:
            await guard.stop()
        await asyncio.sleep(0)
        assert not [t for t in asyncio.all_tasks() - before if not t.done()]
    run(case())


def test_repeated_close_races_leave_no_tasks_or_registrations():
    from app.core.multiplayer import ConnectionManager
    async def case():
        manager = ConnectionManager()
        errors = []
        asyncio.get_running_loop().set_exception_handler(lambda _loop, context: errors.append(context))
        before = set(asyncio.all_tasks())
        for iteration in range(300):
            transport = Transport()
            guard = SessionWebSocket(transport.raw, lambda: True)
            await manager.connect(guard, 'ABC234', 'connection', '1')
            assert len(manager.active_connections['ABC234']) == 1
            receiving = asyncio.create_task(guard.receive_text())
            for _ in range(iteration % 3):
                await asyncio.sleep(0)
            # Alternate actual peer disconnect vs server close and both orders.
            if iteration % 2:
                transport.inbound.put_nowait({'type': 'websocket.disconnect', 'code': 1000})
            await asyncio.gather(guard.close(code=1012), guard.close(code=1012))
            try:
                with pytest.raises(WebSocketDisconnect):
                    await receiving
            finally:
                await asyncio.gather(guard.stop(), guard.stop())
                manager.disconnect('ABC234', 'connection')
                manager.disconnect('ABC234', 'connection')
            assert not manager.active_connections
            assert guard.watcher.done()
            assert sum(m['type'] == 'websocket.close' for m in transport.sent) == 1
            with pytest.raises(WebSocketDisconnect):
                await guard.send_json({'forbidden': 'closed connection'})
        await asyncio.sleep(0)
        assert not errors
        assert not [t for t in asyncio.all_tasks() - before if not t.done()]
    run(case())
