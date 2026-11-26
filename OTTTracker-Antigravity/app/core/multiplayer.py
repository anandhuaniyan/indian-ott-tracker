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

    async def connect_redis(self):
        if not self.redis:
            self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=1, socket_timeout=2)
            self.pubsub = self.redis.pubsub()

    async def close(self):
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
        await self.redis.setex(f"room_state:{game.room_code}", 86400, json.dumps(game.to_dict()))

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
                    changed = game.add_player(player_id, player_name[:60])
                elif not game or not any(p["id"] == player_id for p in game.players):
                    await self.error(room_code, player_id, "Join the room before playing.")
                    return
                elif action == "LEAVE_ROOM":
                    if game.state == "LOBBY":
                        changed = game.remove_player(player_id)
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
                await self.broadcast_state(game)
                if game.state == "FINISHED" and action != "REMATCH":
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
        game = await self.load_game(room_code)
        if not game:
            return
        for c in list(self.active_connections.get(room_code, {}).values()):
            try:
                if any(p["id"] == c["player_id"] for p in game.players):
                    await c["socket"].send_json(game.get_public_state(c["player_id"]))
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
