import asyncio
from types import SimpleNamespace
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api.v1 import games_multiplayer as transport
from app.core.games import create_game
from app.core.multiplayer import ConnectionManager
from app.core.room_voice import voice_event, prune_voice
from app.core.user_auth import require_user
from scripts.multiplayer_test_store import MemoryRoomStore


def test_invite_resolution_is_authenticated_and_contains_no_state(monkeypatch):
    manager=ConnectionManager();manager.redis=MemoryRoomStore()
    asyncio.run(manager.save_game(create_game("five-lines","ABC234","1")))
    app=FastAPI();app.include_router(transport.router)
    monkeypatch.setattr(transport,"manager",manager)
    with TestClient(app) as client:
        assert client.get("/api/v1/multiplayer/rooms/ABC234").status_code==401
        app.dependency_overrides[require_user]=lambda:SimpleNamespace(id=1)
        assert client.get("/api/v1/multiplayer/rooms/ABC234").json()=={"game_key":"five-lines","room_code":"ABC234"}
        assert client.get("/api/v1/multiplayer/rooms/bad").status_code==400
        assert client.get("/api/v1/multiplayer/rooms/ABC235").status_code==404


def test_full_and_started_room_errors_but_members_can_rejoin(monkeypatch):
    manager=ConnectionManager();manager.redis=MemoryRoomStore()
    game=create_game("chess","ABC234","1")
    game.add_player("1","One");game.add_player("2","Two")
    asyncio.run(manager.save_game(game))
    app=FastAPI();app.include_router(transport.router)
    monkeypatch.setattr(transport,"manager",manager)
    app.dependency_overrides[require_user]=lambda:SimpleNamespace(id=3)
    with TestClient(app) as client:
        assert client.get("/api/v1/multiplayer/rooms/ABC234").status_code==409
        game.start_game();asyncio.run(manager.save_game(game))
        assert "already started" in client.get("/api/v1/multiplayer/rooms/ABC234").json()["detail"]
        app.dependency_overrides[require_user]=lambda:SimpleNamespace(id=1)
        assert client.get("/api/v1/multiplayer/rooms/ABC234").status_code==200


def test_voice_authorization_cross_room_opt_in_and_targeted_delivery():
    class Socket:
        def __init__(self):self.messages=[]
        async def accept(self):pass
        async def send_json(self,message):self.messages.append(message)
    async def run():
        manager=ConnectionManager();manager.redis=MemoryRoomStore()
        game=create_game("five-lines","ABC234","1")
        game.add_player("1","One");game.add_player("2","Two")
        await manager.save_game(game)
        sockets=[Socket() for _ in range(3)]
        for i,socket in enumerate(sockets):await manager.connect(socket,"ABC234",f"c{i+1}",str(i+1))
        await voice_event(manager,"ABC234","c3","3","VOICE_JOIN",{})
        assert sockets[2].messages[-1]["type"]=="VOICE_ERROR"
        await voice_event(manager,"ABC234","c1","1","VOICE_JOIN",{})
        await voice_event(manager,"ABC234","c1","1","VOICE_SIGNAL",{"target":"2","signal":{"description":{"type":"offer","sdp":"v=0"}}})
        assert sockets[0].messages[-1]["type"]=="VOICE_ERROR"
        await voice_event(manager,"ABC234","c2","2","VOICE_JOIN",{})
        payload={"target":"2","signal":{"description":{"type":"offer","sdp":"v=0"}}}
        before=len(sockets[0].messages)
        await voice_event(manager,"ABC234","c1","1","VOICE_SIGNAL",payload)
        assert sockets[1].messages[-1]=={"type":"VOICE_SIGNAL","from":"1","signal":payload["signal"]}
        assert len(sockets[0].messages)==before
        assert "v=0" not in str(manager.redis.values)
        await voice_event(manager,"ABC234","c1","1","VOICE_SIGNAL",{"target":"3","signal":payload["signal"]})
        assert sockets[0].messages[-1]["type"]=="VOICE_ERROR"
        # A removed human cannot remain an audio peer or receive new signaling.
        game.players=[player for player in game.players if player["id"]!="2"]
        await manager.save_game(game)
        await prune_voice(manager,game)
        assert "2" not in sockets[0].messages[-1]["peers"]
        await voice_event(manager,"ABC234","c2","2","VOICE_SIGNAL",{"target":"1","signal":payload["signal"]})
        assert sockets[1].messages[-1]["type"]=="VOICE_ERROR"
        await voice_event(manager,"ABC234","c2","2","VOICE_LEAVE",{})
        assert "2" not in sockets[0].messages[-1]["peers"]
    asyncio.run(run())


def test_voice_config_membership_and_ephemeral_credentials(monkeypatch):
    manager=ConnectionManager();manager.redis=MemoryRoomStore()
    game=create_game("five-lines","ABC234","1");game.add_player("1","One")
    asyncio.run(manager.save_game(game))
    app=FastAPI();app.include_router(transport.router)
    monkeypatch.setattr(transport,"manager",manager)
    monkeypatch.setattr(transport.settings,"VOICE_TURN_URLS","turn:test.invalid:3478")
    monkeypatch.setattr(transport.settings,"VOICE_TURN_SECRET","isolated-test-secret")
    with TestClient(app) as client:
        app.dependency_overrides[require_user]=lambda:SimpleNamespace(id=2)
        assert client.get("/api/v1/multiplayer/rooms/ABC234/voice-config").status_code==403
        app.dependency_overrides[require_user]=lambda:SimpleNamespace(id=1)
        result=client.get("/api/v1/multiplayer/rooms/ABC234/voice-config").json()
        assert result["relayConfigured"] and result["expiresIn"]==600
        assert "isolated-test-secret" not in str(result)


def test_chess_clock_index_survives_manager_restart_without_connections(monkeypatch):
    async def run():
        store=MemoryRoomStore()
        first=ConnectionManager();first.redis=store
        game=create_game("chess","ABC234","1")
        game.add_player("1","One");game.add_player("2","Two")
        game.options.update(timer="5 min",host_color="White")
        game.start_game();game.remaining["1"]=0
        await first.save_game(game)
        assert await store.smembers("chess:active")=={"ABC234"}
        restarted=ConnectionManager();restarted.redis=store
        async def finalize(value):
            value.rating_record={"match_token":value.match_token}
            await restarted.save_game(value)
        monkeypatch.setattr(restarted,"finalize_chess",finalize)
        await restarted.check_chess_clock("ABC234")
        saved=await restarted.load_game("ABC234")
        assert saved.state=="FINISHED" and saved.result_reason=="timeout"
        assert saved.winner_id=="2" and saved.rating_record
        assert not await store.smembers("chess:active")
        assert not restarted.active_connections
    asyncio.run(run())
