"""All room/rule checks use disposable in-memory state; no production services."""
import asyncio
import json
import random
from types import SimpleNamespace
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.core.games import GAME_CLASSES, create_game
from app.core.games.five_lines import FiveLinesGame
from app.core.games.color_clash import ColorClashGame
from app.core.games.reverse_chaos import ReverseChaosGame
from app.core.games.property_empire import PropertyEmpireGame
from app.core.multiplayer import ConnectionManager
from scripts.multiplayer_test_store import MemoryRoomStore

def table(cls, count=2):
    g=cls("ABC234","1")
    for i in range(count):
        g.add_player(str(i+1),f"Player {i+1}")
    assert g.start_game()
    return g

@pytest.mark.parametrize("key", GAME_CLASSES)
def test_factory_roundtrip_and_private_hands(key):
    g=create_game(key,"ABC234","1")
    g.add_player("1","One"); g.add_player("2","Two"); assert g.start_game()
    copy=type(g).from_dict(json.loads(json.dumps(g.to_dict())))
    assert copy.to_dict()==g.to_dict()
    public=copy.get_public_state("1")
    assert "hands" not in public and "deck" not in public
    if hasattr(g,"hands"):
        assert public["hand"]==g.hands["1"] and public["hand"] is not g.hands["2"]

@pytest.mark.parametrize("cls",[cls for key,cls in GAME_CLASSES.items() if key not in {"chess", "sequence-finder"}])
def test_six_seat_limit(cls):
    g=cls("ABC234","1")
    for i in range(6): assert g.add_player(str(i),str(i))
    assert not g.add_player("7","Seven")

def test_failed_start_stays_lobby():
    g=FiveLinesGame("ABC234","1")
    for i in range(5): g.add_player(str(i+1),str(i))
    assert not g.handle_lobby_action("1","START_GAME",{})
    assert g.state=="LOBBY"

@pytest.mark.parametrize("direction",[(1,0),(0,1),(1,1),(1,-1)])
def test_sequences_all_directions_no_double_count(direction):
    g=table(FiveLinesGame); dx,dy=direction; coords=[]
    for i in range(5):
        x,y=2+dx*i,6+dy*i if dy<0 else 2+dy*i
        g.board[y][x]["chip"]="0"; coords.append([x,y])
    g._check_sequences("0"); g._check_sequences("0")
    assert g.sequences["0"]==1
    assert all(g.board[y][x]["protected"] for x,y in coords)

def test_five_lines_bounds_and_wrong_turn():
    g=table(FiveLinesGame)
    before=json.dumps(g.to_dict())
    for payload in [{"card_index":-1,"x":0,"y":0},{"card_index":0,"x":99,"y":0},{"card_index":True,"x":2,"y":2}]:
        assert not g.process_action("1","PLAY_CARD",payload)
    assert not g.process_action("2","PLAY_CARD",{"card_index":0,"x":2,"y":2})
    assert json.dumps(g.to_dict())==before

def test_five_jacks_place_and_remove_protection():
    g=table(FiveLinesGame)
    g.hands["1"]=[{"value":"J","suit":"Hearts","special":"two-eyed"}]
    assert g.process_action("1","PLAY_CARD",{"card_index":0,"x":3,"y":3})
    g.hands["2"]=[{"value":"J","suit":"Spades","special":"one-eyed"}]
    g.board[3][3]["protected"]=True
    assert not g.process_action("2","PLAY_CARD",{"card_index":0,"x":3,"y":3})
    g.board[3][3]["protected"]=False
    assert g.process_action("2","PLAY_CARD",{"card_index":0,"x":3,"y":3})
    assert g.board[3][3]["chip"] is None

def test_card_draw_recycles_without_top_card():
    g=table(ColorClashGame); g.deck=[]
    g.discard_pile=[{"color":"Red","value":"1"},{"color":"Blue","value":"2"}]
    g._draw("1",1)
    assert g.hands["1"][-1]=={"color":"Red","value":"1"}
    assert g.discard_pile==[{"color":"Blue","value":"2"}]

@pytest.mark.parametrize("illegal,action,drawn,turn",[(True,"CHALLENGE_WDF",4,"2"),(False,"CHALLENGE_WDF",6,"1"),(False,"ACCEPT_WDF",4,"1")])
def test_wild_four_challenge(illegal,action,drawn,turn):
    g=table(ColorClashGame); g.challenge_state={"target_player":"1","challenger_player":"2","illegal":illegal}; g.turn_index=1
    lengths={p:len(h) for p,h in g.hands.items()}
    assert not g.process_action("1",action,{})
    assert g.process_action("2",action,{})
    target="1" if illegal and action=="CHALLENGE_WDF" else "2"
    assert len(g.hands[target])==lengths[target]+drawn
    assert g.players[g.turn_index]["id"]==turn
    assert not g.challenge_state

def test_colour_validation_and_last_card():
    g=table(ColorClashGame); g.hands["1"]=[{"color":"Wild","value":"Wild"},{"color":"Red","value":"1"}]
    assert not g.process_action("1","PLAY_CARD",{"card_index":0,"declared_color":"<bad>"})
    assert g.process_action("1","PLAY_CARD",{"card_index":0,"declared_color":"Red"})
    assert g.last_card_pending["player_id"]=="1"
    assert g.process_action("2","CATCH_LAST_CARD",{})
    assert len(g.hands["1"])==3

@pytest.mark.parametrize("value,action",[("Shield","PLAY_SHIELD"),("Mirror","PLAY_MIRROR"),("NO-U","PLAY_NO_U")])
def test_chaos_counter_resolution(value,action):
    g=table(ReverseChaosGame)
    g.hands["2"]=[{"color":"Wild" if value=="NO-U" else "Red","value":value},{"color":"Blue","value":"1"}]
    g.pending_penalty={"amount":2,"source":"1","target":"2"};g.turn_index=1
    assert g.process_action("2",action,{"declared_color":"Blue"})
    if value=="Shield": assert g.pending_penalty is None
    else:
        assert g.pending_penalty["target"]=="1"
        assert g.process_action("1","ACCEPT_PENALTY",{})
        assert g.pending_penalty is None

def test_hand_swap_requires_target():
    g=table(ReverseChaosGame)
    g.hands["1"]=[{"color":"Wild","value":"Swap Hands"},{"color":"Blue","value":"9"}]
    g.hands["2"]=[{"color":"Red","value":"1"},{"color":"Green","value":"2"}]
    assert not g.process_action("1","PLAY_CARD",{"card_index":0,"declared_color":"Red","target_id":"1"})
    assert g.process_action("1","PLAY_CARD",{"card_index":0,"declared_color":"Red","target_id":"2"})
    assert len(g.hands["1"])==2 and len(g.hands["2"])==1

def test_property_build_mortgage_and_trade():
    g=table(PropertyEmpireGame)
    for i in [1,3]:g.properties[str(i)]={"owner":"1","buildings":0,"mortgaged":False}
    assert g.process_action("1","BUILD",{"property_idx":1})
    assert not g.process_action("1","BUILD",{"property_idx":1})
    assert not g.process_action("1","MORTGAGE",{"property_idx":3})
    assert g.process_action("1","SELL_BUILDING",{"property_idx":1})
    assert g.process_action("1","MORTGAGE",{"property_idx":1})
    assert g.rent(1,6)==0
    assert g.process_action("1","UNMORTGAGE",{"property_idx":1})
    assert g.process_action("1","OFFER_TRADE",{"property_idx":1,"target_id":"2","price":75})
    tid=next(iter(g.trade_offers))
    assert not g.process_action("1","ACCEPT_TRADE",{"trade_id":tid})
    assert g.process_action("2","ACCEPT_TRADE",{"trade_id":tid})
    assert g.properties["1"]["owner"]=="2"

def test_property_pass_go_and_auction(monkeypatch):
    g=table(PropertyEmpireGame);g.positions["1"]=39
    monkeypatch.setattr("app.core.games.property_empire.random.randint",lambda a,b:1)
    assert g.process_action("1","ROLL_DICE",{})
    assert g.balances["1"]==1700 and g.positions["1"]==1
    assert g.process_action("1","DECLINE_PROPERTY",{})
    assert g.process_action("2","BID",{"amount":10})
    assert not g.process_action("2","PASS_BID",{})
    assert g.process_action("1","PASS_BID",{})
    assert g.properties["1"]["owner"]=="2" and g.balances["2"]==1490

def test_property_bankrupt_and_finite_match():
    g=table(PropertyEmpireGame);g.balances["1"]=-50;g.state_subphase="END_TURN"
    assert not g.process_action("1","END_TURN",{})
    assert g.process_action("1","DECLARE_BANKRUPTCY",{})
    assert g.state=="FINISHED" and g.winner_id=="2"

@pytest.mark.parametrize("cls",[cls for key,cls in GAME_CLASSES.items() if key not in {"chess", "sequence-finder"}])
def test_complete_computer_matches(cls):
    for seed in range(8):
        random.seed(seed);g=cls("ABC234","1")
        for i in range(3 if cls is FiveLinesGame else 2):g.add_player(str(i+1),str(i+1),True,"Hard")
        assert g.start_game()
        for _ in range(3000):
            if g.state=="FINISHED": break
            assert g.process_bot_turn(), (cls.__name__,g.to_dict())
        assert g.state=="FINISHED" and g.winner_id

def test_room_create_join_errors_and_rematch():
    class Socket:
        def __init__(self):self.messages=[]
        async def accept(self):pass
        async def send_json(self,data):self.messages.append(data)
    async def run():
        manager=ConnectionManager();manager.redis=MemoryRoomStore();manager._log_durable_match=lambda g:None
        one,two=Socket(),Socket()
        await manager.connect(one,"ABC234","a","1");await manager.connect(two,"ABC234","b","2")
        await manager.process_client_event("ABC234","1","CREATE_ROOM",{"game_key":"color-clash"},"One")
        assert one.messages[-1]["you"]=="1"
        await manager.process_client_event("ABC234","2","JOIN_ROOM",{"game_key":"property-empire"},"Two")
        assert two.messages[-1]["type"]=="ERROR"
        await manager.process_client_event("ABC234","2","JOIN_ROOM",{"game_key":"color-clash"},"Two")
        assert len(two.messages[-1]["players"])==2
        await manager.process_client_event("ABC234","1","CREATE_ROOM",{"game_key":"color-clash"})
        assert one.messages[-1]["type"]=="ERROR"
        await manager.process_client_event("ABC234","1","START_GAME",{})
        assert one.messages[-1]["hand"]!=two.messages[-1]["hand"]
        game=await manager.load_game("ABC234");game.state="FINISHED";await manager.save_game(game)
        await manager.process_client_event("ABC234","1","REMATCH",{})
        assert one.messages[-1]["state"]=="LOBBY"
    asyncio.run(run())

def test_transport_auth_origin_path_and_validation(monkeypatch):
    from starlette.websockets import WebSocketDisconnect
    from app.api.v1 import games_multiplayer as transport
    from app.database.connection import get_db
    from app.config.settings import settings
    manager=ConnectionManager();manager.redis=MemoryRoomStore();manager._log_durable_match=lambda g:None
    monkeypatch.setattr(transport,"manager",manager)
    monkeypatch.setattr(settings,"FRONTEND_ORIGINS","http://local.test")
    monkeypatch.setattr(settings,"SITE_URL","http://local.test")
    monkeypatch.setattr(transport,"_session_identity",lambda token:(1,0) if token=="valid" else None)
    # This rule/transport fixture has a fake DB; live guard persistence and
    # revocation are covered separately with real disposable services.
    monkeypatch.setattr(transport,"_socket_session_valid",lambda token, identity:token=="valid" and identity==(1,0))
    user=SimpleNamespace(id=1,is_active=True,auth_session_version=0,display_name="Tester")
    class DB:
        def get(self,*args):return user
        def close(self):pass
    app=FastAPI();app.dependency_overrides[get_db]=lambda:DB();app.include_router(transport.router)
    with TestClient(app) as client:
        for headers in [{"origin":"http://evil.test","cookie":f"{transport.USER_COOKIE}=valid"},{"origin":"http://local.test"}]:
            with pytest.raises(WebSocketDisconnect):
                with client.websocket_connect("/api/v1/multiplayer/ws/ABC234",headers=headers):pass
        with client.websocket_connect("/api/v1/multiplayer/ws/ABC234",headers={"origin":"http://local.test","cookie":f"{transport.USER_COOKIE}=valid"}) as ws:
            ws.send_json({"action":"CREATE_ROOM","payload":{"game_key":"color-clash"}})
            assert ws.receive_json()["you"]=="1"
            ws.send_json({"action":"PING","payload":{}});assert ws.receive_json()["type"]=="PONG"
            ws.send_json(["invalid"]);assert ws.receive_json()["type"]=="ERROR"

def test_listener_retries_redis_outage_and_cancels_cleanly():
    from redis.exceptions import ConnectionError
    async def run():
        attempted=asyncio.Event()
        class BrokenPubsub:
            async def subscribe(self,*args):
                attempted.set()
                raise ConnectionError("disposable unavailable store")
        manager=ConnectionManager();manager.pubsub=BrokenPubsub()
        task=asyncio.create_task(manager.listen_to_redis())
        await attempted.wait()
        await asyncio.sleep(0)
        assert not task.done()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):await task
    asyncio.run(run())

def test_room_creation_quota_is_shared_and_per_player():
    async def run():
        store=MemoryRoomStore();one,two=ConnectionManager(),ConnectionManager()
        one.redis=two.redis=store
        for _ in range(6):
            assert await one.allow_room_creation("1")
            assert await two.allow_room_creation("1")
        assert not await two.allow_room_creation("1")
        assert await two.allow_room_creation("2")
        store.counters["games:create:1:60"]=(13,0)
        assert await one.allow_room_creation("1")
        store.counters["games:create:1:3600"]=(120,float("inf"))
        assert not await one.allow_room_creation("1")
    asyncio.run(run())

def test_connection_cap_rejects_before_accept_and_releases_on_close():
    class Socket:
        def __init__(self):self.accepted=False;self.code=None
        async def accept(self):self.accepted=True
        async def close(self,code,reason):self.code=code
    async def run():
        manager=ConnectionManager()
        for i in range(8):assert await manager.connect(Socket(),f"ROOM{i}",str(i),"1")
        denied=Socket();assert await manager.connect(denied,"OTHER","denied","1") is False
        assert denied.code==1013 and not denied.accepted
        assert await manager.connect(Socket(),"OTHER","different","2")
        manager.disconnect("ROOM0","0")
        assert await manager.connect(Socket(),"OTHER","resumed","1")
    asyncio.run(run())

def test_property_trade_cannot_break_a_developed_district():
    g=table(PropertyEmpireGame)
    g.properties={"1":{"owner":"1","buildings":0,"mortgaged":False},"3":{"owner":"1","buildings":0,"mortgaged":False}}
    assert g.process_action("1","OFFER_TRADE",{"property_idx":1,"target_id":"2","price":60})
    trade=next(iter(g.trade_offers))
    assert g.process_action("1","BUILD",{"property_idx":3})
    assert not g.process_action("2","ACCEPT_TRADE",{"trade_id":trade})
    assert not g.process_action("1","OFFER_TRADE",{"property_idx":1,"target_id":"2","price":60})
    assert g.get_public_state("1")["current_rents"]["1"]==4

def test_five_lines_computer_exchanges_a_dead_card_before_passing():
    g=table(FiveLinesGame);g.players[0].update(is_bot=True,bot_difficulty="Hard")
    for row in g.board:
        for cell in row:
            if cell!="FREE":cell["chip"]="0"
    g.hands["1"]=[{"suit":"Hearts","value":"A","special":None}]
    assert g.process_bot_turn()
    assert g.exchanged and g.turn_index==0
    assert "exchanged" in g.history[-1]

def test_five_lines_removal_computer_breaks_the_threatening_line():
    g=table(FiveLinesGame);g.players[0].update(is_bot=True,bot_difficulty="Hard")
    g.hands["1"]=[{"suit":"Spades","value":"J","special":"one-eyed"}]
    for x in range(1,5):g.board[3][x]["chip"]="1"
    g.board[8][8]["chip"]="1"
    assert g.process_bot_turn()
    assert g.board[8][8]["chip"]=="1"
    assert sum(g.board[3][x]["chip"]=="1" for x in range(1,5))==3

def test_hard_card_computer_interrupts_a_near_winner():
    g=table(ColorClashGame);g.players[0].update(is_bot=True,bot_difficulty="Hard")
    g.current_color="Red";g.discard_pile=[{"color":"Red","value":"5"}]
    g.hands["1"]=[{"color":"Red","value":"1"},{"color":"Blue","value":"Draw Two"},{"color":"Wild","value":"Wild Draw Four"}]
    g.hands["2"]=[{"color":"Yellow","value":"9"}]
    # Illegal Wild Four is not selected to attack a one-card opponent.
    assert g.process_bot_turn()
    assert g.discard_pile[-1]["value"]=="1"
