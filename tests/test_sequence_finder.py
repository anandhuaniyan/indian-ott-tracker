import asyncio
import copy
import json
import random
from types import SimpleNamespace
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.core.games.sequence_finder import SequenceFinderGame, DIFFICULTIES
from app.core.multiplayer import ConnectionManager
from scripts.multiplayer_test_store import MemoryRoomStore


def game(difficulty="Easy", count=2):
    g = SequenceFinderGame("ABC234", "1")
    for i in range(count):
        g.add_player(str(i+1), f"Player {i+1}")
    g.options["difficulty"] = difficulty
    assert g.start_game()
    return g


def activate(g):
    assert g.tick(g.deadline)
    assert g.phase == "COUNTDOWN"
    assert g.tick(g.deadline)
    assert g.phase == "ACTIVE"


def payload(g, value):
    return {"card_id": next(c["id"] for c in g.cards if c["value"] == value),
            "sequence": g.action_sequence, "round_id": g.round_id}


@pytest.mark.parametrize("difficulty", DIFFICULTIES)
def test_preview_hide_correct_complete_and_roundtrip(difficulty):
    g = game(difficulty)
    assert len(g.cards) == DIFFICULTIES[difficulty]["count"]
    assert sorted(c["value"] for c in g.cards) == list(range(1, len(g.cards)+1))
    assert all("value" in c for c in g.get_public_state("1")["cards"])
    assert not g.process_action("1", "TAP_CARD", payload(g, 1))
    activate(g)
    assert all("value" not in c for c in g.get_public_state("1")["cards"])
    for v in range(1, len(g.cards)+1):
        assert g.process_action("1", "TAP_CARD", payload(g, v), g.started_at+.01*v)
    assert g.state == "FINISHED" and g.winner_id == "1"
    assert g.streaks["1"] == len(g.cards)
    restored = type(g).from_dict(json.loads(json.dumps(g.to_dict())))
    assert restored.to_dict() == g.to_dict()


@pytest.mark.parametrize("difficulty", DIFFICULTIES)
def test_wrong_reveal_reset_and_turn_switch(difficulty):
    g = game(difficulty); activate(g)
    assert g.process_action("1", "TAP_CARD", payload(g, 1), g.started_at+.01)
    assert g.current_turn == "1" and g.expected == 2
    assert g.process_action("1", "TAP_CARD", payload(g, 3), g.started_at+.02)
    assert g.phase == "REVEAL" and g.mistakes["1"] == 1
    assert all("value" in c for c in g.get_public_state("2")["cards"])
    assert not g.process_action("1", "TAP_CARD", payload(g, 2))
    assert g.tick(g.deadline)
    assert g.current_turn == "2" and g.turns == 2
    if difficulty in {"Hard", "Expert"}:
        assert g.expected == 1 and g.phase == "MOVING"
        while g.phase == "MOVING":
            assert not g.process_action("2", "TAP_CARD", payload(g, 1))
            assert g.tick(g.deadline)
        assert g.movement_id == 4
    else:
        assert g.expected == 2 and g.phase == "ACTIVE"


@pytest.mark.parametrize("invalid", [{"sequence": -1}, {"sequence": True}, {"round_id": "old"},
    {"card_id": "fake"}, {"value": 1}, {"player_id": "1"}])
def test_stale_spoof_guessed_and_malformed_rejected_without_mutation(invalid):
    g = game(); activate(g)
    p = {**payload(g, 1), **invalid}; before = g.to_dict()
    assert not g.process_action("1", "TAP_CARD", p, g.started_at+.01)
    assert g.to_dict() == before


def test_duplicate_inactive_and_reconnect_replay():
    g = game(); activate(g); p = payload(g, 1)
    assert not g.process_action("2", "TAP_CARD", p)
    assert g.process_action("1", "TAP_CARD", p)
    assert not g.process_action("1", "TAP_CARD", p)
    restored = type(g).from_dict(g.to_dict())
    assert restored.add_player("1", "Reconnect")
    assert not restored.process_action("1", "TAP_CARD", p)
    assert restored.expected == 2


@pytest.mark.parametrize("phase", ["COUNTDOWN", "ACTIVE", "MOVING"])
def test_hidden_public_private_reconnect_json_has_no_secret_values(phase):
    g = game("Expert"); activate(g)
    if phase == "MOVING":g.tick(g.next_motion)
    else:g.phase = phase
    restored = type(g).from_dict(g.to_dict())
    for who in (None, "1", "2", "intruder"):
        public = restored.get_public_state(who)
        assert all(set(c) == {"id", "slot"} for c in public["cards"])
        assert "internal_state" not in public and "bot_memory" not in public
        assert all(len(c["id"]) == 32 for c in g.cards)
    public["cards"][0]["slot"] = -1
    assert restored.cards[0]["slot"] >= 0


def test_four_seats_ready_and_options_guards():
    g = SequenceFinderGame("ABC234", "1")
    for i in range(4):assert g.add_player(str(i+1), str(i))
    assert not g.add_player("5", "Fifth")
    assert not g.handle_lobby_action("1", "ADD_BOT", {})
    assert not g.handle_lobby_action("2", "CHANGE_OPTIONS", {"difficulty": "Hard"})
    assert not g.handle_lobby_action("1", "CHANGE_OPTIONS", {"difficulty": "Fake"})
    assert not g.handle_lobby_action("1", "START_GAME", {})
    for p in g.players:assert g.handle_lobby_action(p["id"], "TOGGLE_READY", {})
    assert g.handle_lobby_action("1", "START_GAME", {})


def test_expert_movement_adjacent_empty_unique_identity_bounds_and_locked():
    g = game("Expert"); activate(g)
    for _ in range(80):
        old = {c["id"]: c["slot"] for c in g.cards}
        assert g.tick(g.next_motion)
        m = g.movement
        assert m["to"] not in old.values()
        assert abs(m["to"]//4-m["from"]//4)+abs(m["to"]%4-m["from"]%4) == 1
        assert len({c["slot"] for c in g.cards}) == len(g.cards)
        assert all(0 <= c["slot"] < g.get_public_state()["slots"] for c in g.cards)
        assert set(old) == {c["id"] for c in g.cards}
        assert not g.process_action("1", "TAP_CARD", payload(g, 1))
        assert g.tick(g.deadline)


@pytest.mark.parametrize("difficulty,recall", [("Easy", .35), ("Normal", .6), ("Hard", .85)])
def test_memory_ai_observes_only_reveals_and_no_hidden_oracle(monkeypatch,difficulty,recall):
    g = SequenceFinderGame("ABC234", "1")
    g.add_player("1", "AI", True, difficulty);g.add_player("2", "Human")
    monkeypatch.setattr(random, "random", lambda: recall+.01)
    assert g.start_game()
    assert g.bot_memory["1"] == {}  # Even Hard can forget everything.
    activate(g)
    monkeypatch.setattr(random, "choice", lambda ids: next(c["id"] for c in g.cards if c["value"] == 2))
    assert g.tick(g.bot_due)
    assert g.phase == "REVEAL" and g.mistakes["1"] == 1
    assert "bot_memory" not in g.get_public_state("2")


def test_manager_timed_phase_storage_reconnect_and_rematch():
    async def run():
        m = ConnectionManager();m.redis = MemoryRoomStore();recorded = [];m._log_durable_match = lambda g: recorded.append(g.room_code)
        await m.process_client_event("ABC234", "1", "CREATE_ROOM", {"game_key": "sequence-finder"})
        await m.process_client_event("ABC234", "2", "JOIN_ROOM", {"game_key": "sequence-finder"})
        for p in ("1", "2"):await m.process_client_event("ABC234", p, "TOGGLE_READY", {})
        await m.process_client_event("ABC234", "1", "START_GAME", {})
        g = await m.load_game("ABC234");assert g.phase == "PREVIEW"
        assert await m.redis.smembers("sequence-finder:active") == {"ABC234"}
        g.deadline = 0;await m.save_game(g);await m.check_sequence_phase("ABC234")
        g = await m.load_game("ABC234");assert g.phase == "COUNTDOWN"
        g.deadline = 0;await m.save_game(g);await m.check_sequence_phase("ABC234")
        g = await m.load_game("ABC234");assert g.phase == "ACTIVE"
        p = payload(g,1)
        await m.process_client_event("ABC234", "1", "TAP_CARD", p)
        await m.process_client_event("ABC234", "1", "TAP_CARD", p)
        g = await m.load_game("ABC234");assert g.expected == 2
        another = ConnectionManager();another.redis = m.redis
        restored = await another.load_game("ABC234")
        assert restored.get_public_state("2")["cards"] == g.get_public_state("2")["cards"]
        for v in range(2,len(g.cards)+1):
            await m.process_client_event("ABC234", "1", "TAP_CARD", payload(await m.load_game("ABC234"),v))
        g = await m.load_game("ABC234");assert g.state == "FINISHED"
        assert recorded == ["ABC234"]
        await m.process_client_event("ABC234", "1", "JOIN_ROOM", {"game_key":"sequence-finder"})
        assert recorded == ["ABC234"]
        before_round = g.round_id
        await m.process_client_event("ABC234", "1", "REMATCH", {})
        g = await m.load_game("ABC234")
        assert g.state == "LOBBY" and g.round_id != before_round and not any(p["ready"] for p in g.players)
    asyncio.run(run())


def test_http_invite_capacity_and_ws_snapshot_masking(monkeypatch):
    from app.api.v1 import games_multiplayer as transport
    from app.core.user_auth import require_user
    g = game(count=4);activate(g)
    manager = ConnectionManager();manager.redis = MemoryRoomStore()
    asyncio.run(manager.save_game(g))
    monkeypatch.setattr(transport, "manager", manager)
    app = FastAPI();app.include_router(transport.router)
    app.dependency_overrides[require_user] = lambda:SimpleNamespace(id=1)
    with TestClient(app) as client:
        response = client.get("/api/v1/multiplayer/rooms/ABC234")
        assert response.json() == {"game_key":"sequence-finder", "room_code":"ABC234"}
    class Socket:
        async def send_json(self,s):
            assert all("value" not in c for c in s["cards"])
            assert "internal_state" not in s
    manager.active_connections = {"ABC234":{"c":{"socket":Socket(),"player_id":"1"}}}
    asyncio.run(manager._send_to_local_room("ABC234", '{"type":"STATE_UPDATE"}'))


@pytest.mark.parametrize("who", ["1", "2"])
def test_visible_progress_only_is_authorized_after_hiding(who):
    g = game();activate(g)
    assert g.process_action("1", "TAP_CARD", payload(g,1))
    public = g.get_public_state(who)
    assert [c["value"] for c in public["cards"] if "value" in c] == [1]


def test_stale_payload_from_previous_round_cannot_be_replayed():
    old = game();activate(old);p = payload(old,1)
    fresh = game();activate(fresh)
    p["sequence"] = fresh.action_sequence
    assert not fresh.process_action("1", "TAP_CARD",p)
