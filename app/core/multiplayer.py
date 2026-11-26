"""Private server-authoritative rooms. Redis locks serialize mutations across workers."""
import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Optional
import redis.asyncio as redis
from redis.exceptions import LockError, RedisError
from app.config.settings import settings
from app.core.games import create_game, GAME_CLASSES
from app.core.games.chess_game import ChessGame
from app.core.games.sequence_finder import SequenceFinderGame

logger = logging.getLogger(__name__)

CREATION_QUOTA = """
local count = redis.call('INCR', KEYS[1])
if count == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
return count
"""

class ConnectionManager:
    def __init__(self):
        self.active_connections = {}
        self.redis: Optional[redis.Redis] = None
        self.pubsub = None
        self.clock_task = None

    async def connect_redis(self):
        if not self.redis:
            self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=1, socket_timeout=2)
            self.pubsub = self.redis.pubsub()
            self.clock_task = asyncio.create_task(self.watch_chess_clocks())

    async def close(self):
        if self.clock_task:
            self.clock_task.cancel()
            await asyncio.gather(self.clock_task, return_exceptions=True)
            self.clock_task = None
        if self.pubsub:
            await self.pubsub.aclose()
        if self.redis:
            await self.redis.aclose()
        self.pubsub = self.redis = None

    async def load_game(self, room_code):
        data = await self.redis.get(f"room_state:{room_code}")
        if not data:
            return None
        state = json.loads(data)
        cls = next((v for v in GAME_CLASSES.values() if v.__name__ == state.get("game_type")), None)
        return cls.from_dict(state) if cls else None

    async def save_game(self, game):
        if isinstance(game, ChessGame):
            pending = game.state == "FINISHED" and not game.rating_record
            timed = game.state == "PLAYING" and game.options["timer"] != "No Timer"
            async with self.redis.pipeline(transaction=True) as pipe:
                pipe.setex(f"room_state:{game.room_code}", 86400, json.dumps(game.to_dict()))
                if pending or timed:
                    pipe.sadd("chess:active", game.room_code)
                else:
                    pipe.srem("chess:active", game.room_code)
                await pipe.execute()
        elif isinstance(game, SequenceFinderGame):
            async with self.redis.pipeline(transaction=True) as pipe:
                pipe.setex(f"room_state:{game.room_code}", 86400, json.dumps(game.to_dict()))
                if game.state == "PLAYING":
                    pipe.sadd("sequence-finder:active", game.room_code)
                else:
                    pipe.srem("sequence-finder:active", game.room_code)
                await pipe.execute()
        else:
            await self.redis.setex(f"room_state:{game.room_code}", 86400, json.dumps(game.to_dict()))

    async def finalize_chess(self, game):
        if game.state != "FINISHED" or game.rating_record:
            return
        from app.database.connection import SessionLocal
        from app.services.chess_results import finalize_chess
        try:
            game.rating_record = await asyncio.to_thread(finalize_chess, game, SessionLocal)
            await self.save_game(game)
        except Exception:
            # Keep the immutable result pending in Redis, retry through the clock
            # worker. Never tell the client that a failed rating write succeeded.
            logger.exception("Chess result pending durable finalization")

    async def check_chess_clock(self, room_code):
        async with self.redis.lock(f"room_lock:{room_code}", timeout=15, blocking_timeout=2):
            game = await self.load_game(room_code)
            if not isinstance(game, ChessGame):
                await self.redis.srem("chess:active", room_code)
                return
            changed = game.tick()
            if changed:
                game.action_sequence += 1
                await self.save_game(game)
            pending = game.state == "FINISHED" and not game.rating_record
            if pending:
                await self.finalize_chess(game)
            if changed or pending:
                await self.broadcast_state(game)

    async def check_sequence_phase(self, room_code):
        async with self.redis.lock(f"room_lock:{room_code}", timeout=15, blocking_timeout=2):
            game = await self.load_game(room_code)
            if not isinstance(game, SequenceFinderGame):
                await self.redis.srem("sequence-finder:active", room_code)
                return
            if game.tick():
                game.action_sequence += 1
                await self.save_game(game)
                await self.broadcast_state(game)
                if game.state == "FINISHED":
                    self._log_durable_match(game)

    async def watch_chess_clocks(self):
        # Redis set survives API restarts; competing workers serialize through
        # the same room lock. Clocks keep running without connected browsers.
        retry_delay = 1
        while True:
            try:
                for code in sorted(await self.redis.smembers("chess:active")):
                    try:
                        await self.check_chess_clock(code)
                    except LockError:
                        continue
                for code in sorted(await self.redis.smembers("sequence-finder:active")):
                    try:
                        await self.check_sequence_phase(code)
                    except LockError:
                        continue
                await asyncio.sleep(1)
                retry_delay = 1
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Chess clock worker will retry in %s seconds", retry_delay)
                await asyncio.sleep(retry_delay)
                retry_delay = min(30, retry_delay * 2)

    async def connect(self, websocket, room_code, connection_id, player_id):
        count = sum(c["player_id"] == player_id for room in self.active_connections.values() for c in room.values())
        if count >= 8:
            await websocket.close(code=1013, reason="Close another game tab before connecting")
            return False
        await websocket.accept()
        if room_code not in self.active_connections:
            self.active_connections[room_code] = {}
            if self.pubsub:
                await self.pubsub.subscribe(f"room:{room_code}")
        self.active_connections[room_code][connection_id] = {"socket": websocket, "player_id": player_id}
        return True

    async def allow_room_creation(self, player_id):
        # Redis-backed, atomic fixed windows apply across API workers and sockets.
        for seconds, limit in ((60, 12), (3600, 120)):
            count = await self.redis.eval(CREATION_QUOTA, 1, f"games:create:{player_id}:{seconds}", seconds)
            if count > limit:
                return False
        return True

    def disconnect(self, room_code, connection_id):
        connections = self.active_connections.get(room_code, {})
        connections.pop(connection_id, None)
        if not connections:
            self.active_connections.pop(room_code, None)
        # Preserve seats on transient disconnection; explicit LEAVE forfeits them.

    async def broadcast_state(self, game):
        if self.pubsub:
            await self.redis.publish(f"room:{game.room_code}", json.dumps({"type": "STATE_UPDATE"}))
        else:
            await self._send_to_local_room(game.room_code, '{"type":"STATE_UPDATE"}')

    async def voice_broadcast(self, code, message):
        if self.pubsub:
            await self.redis.publish(f"room:{code}", json.dumps(message))
        else:
            from app.core.room_voice import deliver_voice
            await deliver_voice(self, code, message)

    async def error(self, room_code, player_id, detail):
        for c in self.active_connections.get(room_code, {}).values():
            if c["player_id"] == player_id:
                await c["socket"].send_json({"type": "ERROR", "detail": detail})

    async def process_client_event(self, room_code, player_id, action, payload, player_name="Player"):
        if not self.redis:
            await self.error(room_code, player_id, "Rooms are temporarily unavailable. Please retry.")
            return
        try:
            async with self.redis.lock(f"room_lock:{room_code}", timeout=15, blocking_timeout=2):
                game = await self.load_game(room_code)
                sequence_already_finished = isinstance(game, SequenceFinderGame) and game.state == "FINISHED"
                if action == "CREATE_ROOM":
                    if game:
                        await self.error(room_code, player_id, "That room code is already in use. Create another room.")
                        return
                    game = create_game(payload.get("game_key"), room_code, player_id)
                    if not game:
                        await self.error(room_code, player_id, "Unknown game.")
                        return
                    if not await self.allow_room_creation(player_id):
                        await self.error(room_code, player_id, "Too many new rooms. Rejoin an existing table or try again later.")
                        return
                    game.add_player(player_id, player_name[:60])
                    game.note(f"{player_name[:60]} opened the room.")
                    changed = True
                elif action == "JOIN_ROOM":
                    if not game or payload.get("game_key") not in GAME_CLASSES or not isinstance(game, GAME_CLASSES[payload["game_key"]]) or game.__class__ is not GAME_CLASSES[payload["game_key"]]:
                        await self.error(room_code, player_id, "Room not found for this game. Check the code.")
                        return
                    if any(p["id"] == player_id and p["is_bot"] for p in game.players):
                        await self.error(room_code, player_id, "Your seat was forfeited. Ask the host for a new match.")
                        return
                    changed = game.add_player(player_id, player_name[:60])
                elif not game or not any(p["id"] == player_id for p in game.players):
                    await self.error(room_code, player_id, "Join the room before playing.")
                    return
                elif action == "LEAVE_ROOM":
                    if game.state == "LOBBY":
                        changed = game.remove_player(player_id)
                    elif isinstance(game, ChessGame):
                        changed = game.process_action(player_id, "RESIGN", {})
                    else:
                        # Keep state consistent and allow remaining humans to finish against a bot.
                        player = next(p for p in game.players if p["id"] == player_id)
                        player.update(is_bot=True, connected=False, bot_difficulty="Normal")
                        if game.host_id == player_id:
                            game.host_id = next((p["id"] for p in game.players if not p["is_bot"]), game.host_id)
                        game.note(f"{player['name']} left; a computer took their seat.")
                        changed = True
                elif action == "REMATCH" and game.state == "FINISHED" and player_id == game.host_id:
                    replacement = create_game(next(k for k,v in GAME_CLASSES.items() if v is game.__class__), room_code, game.host_id)
                    replacement.players = game.players
                    if isinstance(game, ChessGame):
                        if not game.rating_record:
                            await self.error(room_code, player_id, "Match result is still saving. Retry shortly.")
                            return
                        replacement.options = dict(game.options)
                    elif isinstance(game, SequenceFinderGame):
                        replacement.options = dict(game.options)
                        replacement.players = [dict(p, ready=False) for p in game.players]
                    game = replacement
                    game.note("Rematch lobby opened.")
                    changed = True
                elif game.state == "LOBBY":
                    changed = game.handle_lobby_action(player_id, action, payload)
                elif game.state == "PLAYING":
                    changed = game.process_action(player_id, action, payload)
                else:
                    changed = False
                if not changed:
                    await self.error(room_code, player_id, "That move is not available. Check your turn and the rules.")
                    return
                # Bounded work even for malformed states or an all-computer room.
                for _ in range(512):
                    if game.state != "PLAYING" or not game.process_bot_turn():
                        break
                else:
                    game.note("Computer turn limit reached. Open a new room.")
                    game.state = "FINISHED"
                game.action_sequence += 1
                await self.save_game(game)
                if action in {"LEAVE_ROOM", "REMOVE_PLAYER", "JOIN_ROOM", "REMATCH"}:
                    from app.core.room_voice import prune_voice
                    await prune_voice(self, game)
                if isinstance(game, ChessGame):
                    await self.finalize_chess(game)
                await self.broadcast_state(game)
                if game.state == "FINISHED" and action != "REMATCH" and not isinstance(game, ChessGame) and not sequence_already_finished:
                    self._log_durable_match(game)
        except LockError:
            await self.error(room_code, player_id, "Room is busy. Please try that move again.")
        except (ValueError, TypeError, IndexError, KeyError):
            await self.error(room_code, player_id, "Invalid move. Choose a highlighted action.")
        except RedisError:
            logger.warning("Multiplayer storage unavailable")
            await self.error(room_code, player_id, "Rooms are temporarily unavailable. Please retry.")

    def _log_durable_match(self, game):
        from app.database.connection import SessionLocal
        from app.models.multiplayer import MultiplayerMatch, MultiplayerMatchPlayer
        import threading
        snapshot = game.to_dict()
        def save():
            try:
                with SessionLocal() as db:
                    match = MultiplayerMatch(game_key=next(k for k,v in GAME_CLASSES.items() if v.__name__ == snapshot["game_type"]), room_code=snapshot["room_code"], status="completed", completed_at=datetime.now(timezone.utc))
                    db.add(match)
                    db.flush()
                    for p in snapshot["players"]:
                        db.add(MultiplayerMatchPlayer(match_id=match.id, user_id=int(p["id"]) if not p["is_bot"] else None, player_name=p["name"], is_bot=p["is_bot"], is_winner=p["id"] == snapshot["winner_id"]))
                    db.commit()
            except Exception:
                logger.exception("Failed to record multiplayer match")
        threading.Thread(target=save, daemon=True).start()

    async def _send_to_local_room(self, room_code, message_str):
        message = json.loads(message_str)
        if message.get("type", "").startswith("VOICE_"):
            from app.core.room_voice import deliver_voice
            await deliver_voice(self, room_code, message)
            return
        game = await self.load_game(room_code)
        if not game:
            return
        for c in list(self.active_connections.get(room_code, {}).values()):
            try:
                if any(p["id"] == c["player_id"] and not p["is_bot"] for p in game.players):
                    await c["socket"].send_json(game.get_public_state(c["player_id"]))
                else:
                    await c["socket"].send_json({"type": "ROOM_LEFT", "detail": "Your seat was removed or forfeited. Join a new room."})
            except Exception:
                logger.debug("Room client disconnected while broadcasting")

    async def listen_to_redis(self):
        if not self.pubsub:
            return
        subscribed = False
        while True:
            try:
                if not subscribed:
                    await self.pubsub.subscribe("rooms:keepalive")
                    subscribed = True
                message = await self.pubsub.get_message(ignore_subscribe_messages=True, timeout=1)
                if message and message["type"] == "message" and message["channel"].startswith("room:"):
                    await self._send_to_local_room(message["channel"].split(":")[1], message["data"])
                await asyncio.sleep(0.05)
            except asyncio.CancelledError:
                raise
            except RedisError:
                subscribed = False
                logger.warning("Multiplayer listener reconnecting")
                await asyncio.sleep(1)

manager = ConnectionManager()
