"""Ephemeral, membership-checked WebRTC signaling; never carries audio samples."""
import json
import time


async def prune_voice(manager, game):
    """Revoke kicked/forfeited peers immediately, including existing P2P links."""
    key = f"room_voice:{game.room_code}"
    entries = json.loads(await manager.redis.get(key) or "{}")
    humans = {p["id"] for p in game.players if not p["is_bot"]}
    current = {pid: record for pid, record in entries.items()
               if pid in humans and time.time() - record["seen"] < 60}
    if current != entries:
        await manager.redis.setex(key, 60, json.dumps(current))
    await manager.voice_broadcast(game.room_code, {"type": "VOICE_PEERS", "peers": current})


async def voice_event(manager, code, connection_id, player_id, action, payload):
    connection = manager.active_connections.get(code, {}).get(connection_id)
    if not connection or connection["player_id"] != player_id:
        return

    async def error(message, fatal=False):
        await connection["socket"].send_json({"type": "VOICE_ERROR", "detail": message, "fatal": fatal})

    if not manager.redis:
        if action != "VOICE_LEAVE":
            await error("Room audio temporarily unavailable.")
        return
    async with manager.redis.lock(f"room_lock:{code}", timeout=15, blocking_timeout=2):
        game = await manager.load_game(code)
        humans = {p["id"] for p in game.players if not p["is_bot"]} if game else set()
        if player_id not in humans:
            if action != "VOICE_LEAVE":
                await error("Join the room before enabling voice.", fatal=True)
            return
        key = f"room_voice:{code}"
        entries = json.loads(await manager.redis.get(key) or "{}")
        now = time.time()
        entries = {pid: record for pid, record in entries.items()
                   if pid in humans and now - record["seen"] < 60}
        owner = entries.get(player_id)
        if action in {"VOICE_JOIN", "VOICE_LEAVE"} and payload:
            await error("Invalid voice action.")
            return
        if action == "VOICE_JOIN":
            if owner and owner["connection_id"] != connection_id:
                await error("Voice is active in another tab. Leave voice there first.", fatal=True)
                return
            entries[player_id] = {"connection_id": connection_id, "seen": now,
                                  "muted": False, "speaking": False}
        elif action == "VOICE_LEAVE":
            if owner and owner["connection_id"] == connection_id:
                entries.pop(player_id)
            else:
                return
        elif action == "VOICE_STATUS":
            if not owner or owner["connection_id"] != connection_id:
                await error("Enable room voice first.")
                return
            if set(payload) - {"muted", "speaking"} or not all(isinstance(v, bool) for v in payload.values()):
                await error("Invalid voice status.")
                return
            owner.update(payload, seen=now)
        elif action == "VOICE_SIGNAL":
            target = payload.get("target")
            if set(payload) != {"target", "signal"} or not isinstance(target, str):
                await error("Invalid voice signal.")
                return
            if not owner or owner["connection_id"] != connection_id or target == player_id or target not in entries:
                await error("Voice peer is not available in this room.")
                return
            signal = payload.get("signal")
            if not isinstance(signal, dict) or len(json.dumps(signal)) > 14000:
                await error("Invalid voice signal.")
                return
            if set(signal) == {"description"}:
                description = signal["description"]
                valid = isinstance(description, dict) and set(description) == {"type", "sdp"} and \
                    description["type"] in {"offer", "answer"} and isinstance(description["sdp"], str) and len(description["sdp"]) <= 12000
            elif set(signal) == {"candidate"}:
                candidate = signal["candidate"]
                valid = isinstance(candidate, dict) and not set(candidate) - {"candidate", "sdpMid", "sdpMLineIndex", "usernameFragment"} and \
                    isinstance(candidate.get("candidate"), str) and len(candidate["candidate"]) <= 1500
            else:
                valid = False
            if not valid:
                await error("Invalid voice signal.")
                return
            await manager.voice_broadcast(code, {"type": "VOICE_SIGNAL", "from": player_id,
                "target_connection": entries[target]["connection_id"], "signal": signal})
            return
        else:
            await error("Unknown voice action.")
            return
        await manager.redis.setex(key, 60, json.dumps(entries))
        await manager.voice_broadcast(code, {"type": "VOICE_PEERS", "peers": entries})


async def deliver_voice(manager, code, message):
    game = await manager.load_game(code)
    humans = {p["id"] for p in game.players if not p["is_bot"]} if game else set()
    for cid, connection in list(manager.active_connections.get(code, {}).items()):
        if connection["player_id"] not in humans:
            continue
        if message["type"] == "VOICE_SIGNAL" and (cid != message.get("target_connection") or message.get("from") not in humans):
            continue
        # Internal connection identifiers are routing data, not public UI data.
        outgoing = dict(message)
        outgoing.pop("target_connection", None)
        if outgoing["type"] == "VOICE_PEERS":
            outgoing["peers"] = {pid: {"muted": record["muted"], "speaking": record["speaking"]}
                                  for pid, record in message["peers"].items() if pid in humans}
        try:
            await connection["socket"].send_json(outgoing)
        except Exception:
            pass
