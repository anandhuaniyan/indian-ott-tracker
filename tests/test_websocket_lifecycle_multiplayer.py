"""Chess HTTP/WS integration with real signed sessions and disposable SQL/rooms."""
import asyncio
from contextlib import ExitStack

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from starlette.websockets import WebSocketDisconnect

from app.api.v1 import games_multiplayer as transport
from app.config.settings import settings
from app.core import durable_sessions, user_auth
from app.core.multiplayer import ConnectionManager
from app.database.base import Base
from app.database.connection import get_db
from app.models.community_rating import User
from scripts.multiplayer_test_store import MemoryRoomStore


@pytest.fixture
def fixture(monkeypatch, tmp_path):
    engine = create_engine('sqlite:///' + (tmp_path / 'lifecycle.sqlite').as_posix(), connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    with sessions() as db:
        db.add_all([User(id=i, email=f'user{i}@qa.invalid', display_name=f'QA {i}', password_hash='not-a-password', role='USER', is_active=True) for i in range(1, 5)])
        db.commit()
    monkeypatch.setattr(durable_sessions, 'SessionLocal', sessions)
    monkeypatch.setattr(transport, 'SessionLocal', sessions)
    monkeypatch.setattr(settings, 'FRONTEND_ORIGINS', 'http://testserver')
    monkeypatch.setattr(settings, 'SITE_URL', 'http://testserver')
    manager = ConnectionManager()
    manager.redis = MemoryRoomStore()
    manager._log_durable_match = lambda _game: None
    monkeypatch.setattr(transport, 'manager', manager)
    app = FastAPI()
    app.include_router(transport.router)
    def db_dependency():
        with sessions() as db:
            yield db
    app.dependency_overrides[get_db] = db_dependency

    @app.post('/__qa__/close/{room}/{player}')
    async def close(room: str, player: str):
        matches = [c['socket'] for c in list(manager.active_connections.get(room, {}).values()) if c['player_id'] == player]
        for socket in matches:
            await socket.close(code=1012, reason='Local regression reconnect')
        return {'closed': len(matches)}

    tokens = {i: user_auth.create_user_session(i) for i in range(1, 5)}
    try:
        with TestClient(app) as client:
            yield client, manager, tokens
    finally:
        engine.dispose()


def connect(client, token, room='ABC234', origin='http://testserver'):
    return client.websocket_connect('/api/v1/multiplayer/ws/' + room, headers={'origin': origin, 'cookie': f'{user_auth.USER_COOKIE}={token}'})


def receive(ws, predicate):
    for _ in range(25):
        value = ws.receive_json()
        if predicate(value):
            return value
    pytest.fail('Expected protocol message not received')


def state(ws, **expected):
    return receive(ws, lambda v: 'state' in v and all(v.get(k) == x for k, x in expected.items()))


def send(ws, action, payload=None):
    ws.send_json({'action': action, 'payload': payload or {}})


def wait_count(client, manager, room, count):
    async def wait():
        for _ in range(200):
            if len(manager.active_connections.get(room, {})) == count:
                return
            await asyncio.sleep(.005)
        raise AssertionError('Stale connection registration')
    client.portal.call(wait)


def test_chess_move_disconnect_reconnect_server_close_and_room_isolation(fixture):
    client, manager, tokens = fixture
    with ExitStack() as stack:
        white = stack.enter_context(connect(client, tokens[1]))
        send(white, 'CREATE_ROOM', {'game_key': 'chess'})
        assert state(white)['you'] == '1'
        black = stack.enter_context(connect(client, tokens[2]))
        send(black, 'JOIN_ROOM', {'game_key': 'chess'})
        assert state(black)['you'] == '2'
        state(white)
        send(white, 'CHANGE_OPTIONS', {'host_color': 'White', 'timer': '5 min'})
        state(white); state(black)
        send(white, 'START_GAME')
        start = state(white, state='PLAYING'); state(black, state='PLAYING')
        assert start['colors'] == {'1': 'white', '2': 'black'}
        assert start['current_turn'] == '1' and start['clocks']['1'] <= 300
        send(white, 'MOVE', {'from': 'e2', 'to': 'e4'})
        moved = state(white, current_turn='2')
        assert state(black, current_turn='2')['fen'] == moved['fen']
        # A simultaneous independent room must not receive or alter this match.
        other = stack.enter_context(connect(client, tokens[3], 'DEF234'))
        send(other, 'CREATE_ROOM', {'game_key': 'chess'})
        assert state(other)['room_code'] == 'DEF234'
        before_other = client.portal.call(manager.load_game, 'DEF234').to_dict()
        black.close()
        wait_count(client, manager, 'ABC234', 1)
        returned = stack.enter_context(connect(client, tokens[2]))
        send(returned, 'JOIN_ROOM', {'game_key': 'chess'})
        resumed = state(returned, state='PLAYING'); state(white, state='PLAYING')
        assert resumed['fen'] == moved['fen'] and resumed['you'] == '2'
        assert len(resumed['players']) == 2
        send(returned, 'MOVE', {'from': 'e7', 'to': 'e5'})
        continued = state(returned, current_turn='1')
        assert state(white, current_turn='1')['fen'] == continued['fen']
        assert len(continued['moves']) == 2
        assert client.portal.call(manager.load_game, 'DEF234').to_dict() == before_other
        assert client.post('/__qa__/close/ABC234/2').json()['closed'] == 1
        with pytest.raises(WebSocketDisconnect):
            receive(returned, lambda _v: False)
        wait_count(client, manager, 'ABC234', 1)
        again = stack.enter_context(connect(client, tokens[2]))
        send(again, 'JOIN_ROOM', {'game_key': 'chess'})
        assert state(again, current_turn='1')['fen'] == continued['fen']
        wait_count(client, manager, 'ABC234', 2)
        assert sum(c['player_id'] == '2' for c in manager.active_connections['ABC234'].values()) == 1
    wait_count(client, manager, 'ABC234', 0)
    wait_count(client, manager, 'DEF234', 0)
    assert not manager.active_connections


def test_real_auth_membership_turn_and_reconnect_authority(fixture):
    client, manager, tokens = fixture
    for token, origin in [('invalid', 'http://testserver'), (tokens[1], 'http://evil.invalid')]:
        with pytest.raises(WebSocketDisconnect):
            with connect(client, token, origin=origin):
                pass
    with ExitStack() as stack:
        white = stack.enter_context(connect(client, tokens[1]))
        send(white, 'CREATE_ROOM', {'game_key': 'chess'}); state(white)
        black = stack.enter_context(connect(client, tokens[2]))
        send(black, 'JOIN_ROOM', {'game_key': 'chess'}); state(black); state(white)
        send(white, 'CHANGE_OPTIONS', {'host_color': 'White'}); state(white); state(black)
        send(white, 'START_GAME'); state(white, state='PLAYING'); state(black, state='PLAYING')
        before = client.portal.call(manager.load_game, 'ABC234').to_dict()
        intruder = stack.enter_context(connect(client, tokens[3]))
        send(intruder, 'JOIN_ROOM', {'game_key': 'chess'})
        assert receive(intruder, lambda v: v.get('type') == 'ERROR')
        send(intruder, 'MOVE', {'from': 'e2', 'to': 'e4'})
        assert receive(intruder, lambda v: v.get('type') == 'ERROR')
        send(black, 'MOVE', {'from': 'e7', 'to': 'e5'})
        assert receive(black, lambda v: v.get('type') == 'ERROR')
        send(white, 'MOVE', {'from': 'e2', 'to': 'e5'})
        assert receive(white, lambda v: v.get('type') == 'ERROR')
        assert client.portal.call(manager.load_game, 'ABC234').to_dict() == before
        # Real ledger revocation rejects this connection and its reconnect.
        user_auth.revoke_user_session(tokens[2])
        send(black, 'MOVE', {'from': 'e7', 'to': 'e5'})
        with pytest.raises(WebSocketDisconnect):
            receive(black, lambda _v: False)
        with pytest.raises(WebSocketDisconnect):
            with connect(client, tokens[2]):
                pass
        assert client.portal.call(manager.load_game, 'ABC234').to_dict() == before
    wait_count(client, manager, 'ABC234', 0)
