"""Authenticated room transport. No client identity or hidden hands are trusted."""
import json
import re
import time
import uuid
import base64
import hashlib
import hmac
from redis.exceptions import LockError, RedisError
from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db, SessionLocal
from app.config.settings import settings
from app.core.user_auth import USER_COOKIE, _session_identity
from app.core.user_auth import require_user
from app.core.games import GAME_CLASSES
from app.models.chess import ChessRating, ChessResult
from app.models.multiplayer import MultiplayerMatchPlayer
from app.core.room_voice import voice_event
from app.models.community_rating import User
from app.core.multiplayer import manager
from app.core.websocket_auth import SessionWebSocket

router = APIRouter(prefix="/api/v1/multiplayer", tags=["Multiplayer Games"])


@router.get("/chess/profile")
def chess_profile(user: User = Depends(require_user), db: Session = Depends(get_db)):
    rating = db.get(ChessRating, user.id)
    return {key: getattr(rating, key) if rating else default for key, default in
            {"rating": 1000, "games": 0, "wins": 0, "losses": 0, "draws": 0}.items()}


@router.get("/chess/leaderboard")
def chess_leaderboard(db: Session = Depends(get_db), limit: int = Query(20, ge=1, le=50)):
    rows = db.execute(select(ChessRating, User.display_name).join(User, User.id == ChessRating.user_id)
        .where(User.is_active.is_(True), ChessRating.games > 0)
        .order_by(ChessRating.rating.desc(), ChessRating.wins.desc(), ChessRating.user_id).limit(limit)).all()
    return {"items": [{"name": name or "Player", "rating": row.rating, "games": row.games,
                       "wins": row.wins, "draws": row.draws, "losses": row.losses} for row, name in rows]}


@router.get("/chess/history")
def chess_history(user: User = Depends(require_user), db: Session = Depends(get_db),
                  limit: int = Query(20, ge=1, le=50)):
    rows = db.scalars(select(ChessResult).join(MultiplayerMatchPlayer,
        MultiplayerMatchPlayer.match_id == ChessResult.match_id)
        .where(MultiplayerMatchPlayer.user_id == user.id)
        .order_by(ChessResult.created_at.desc()).limit(limit)).all()
    return {"items": [{"completed_at": row.created_at, **row.summary} for row in rows]}


@router.get("/rooms/{room_code}")
async def resolve_room(room_code: str, user: User = Depends(require_user)):
    """Authenticated invite resolution only; never expose hands or room contents."""
    if not re.fullmatch(r"[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}", room_code):
        raise HTTPException(400, "Enter a valid six-character room code.")
    if not manager.redis:
        raise HTTPException(503, "Rooms are temporarily unavailable. Please retry.")
    try:
        game = await manager.load_game(room_code)
    except RedisError:
        raise HTTPException(503, "Rooms are temporarily unavailable. Please retry.")
    if not game:
        raise HTTPException(404, "This room does not exist or has expired. Ask the host for a new invite.")
    member = any(p["id"] == str(user.id) and not p["is_bot"] for p in game.players)
    if not member and game.state != "LOBBY":
        raise HTTPException(409, "This match has already started. Ask the host to invite you to the next match.")
    capacity = 2 if game.__class__.__name__ == "ChessGame" else getattr(game, "capacity", 6)
    if not member and len(game.players) >= capacity:
        raise HTTPException(409, "This room is full. Ask the host to make space.")
    key = next(key for key, cls in GAME_CLASSES.items() if game.__class__ is cls)
    return {"game_key": key, "room_code": room_code}


@router.get("/rooms/{room_code}/voice-config")
async def voice_config(room_code: str, user: User = Depends(require_user)):
    if not re.fullmatch(r"[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}", room_code):
        raise HTTPException(400, "Invalid room code")
    if not manager.redis:
        raise HTTPException(503, "Room audio unavailable")
    game = await manager.load_game(room_code)
    if not game or not any(p["id"] == str(user.id) and not p["is_bot"] for p in game.players):
        raise HTTPException(403, "Join this room before enabling voice")
    servers = []
    stun = [url.strip() for url in settings.VOICE_STUN_URLS.split(",") if url.strip().startswith("stun:")]
    turn = [url.strip() for url in settings.VOICE_TURN_URLS.split(",") if url.strip().startswith(("turn:", "turns:"))]
    if stun:
        servers.append({"urls": stun})
    if turn and settings.VOICE_TURN_SECRET:
        username = f"{int(time.time()) + 600}:{user.id}:{room_code}"
        credential = base64.b64encode(hmac.new(settings.VOICE_TURN_SECRET.encode(), username.encode(), hashlib.sha1).digest()).decode()
        servers.append({"urls": turn, "username": username, "credential": credential})
    return {"iceServers": servers, "relayConfigured": bool(turn and settings.VOICE_TURN_SECRET), "expiresIn": 600}

def _socket_session_valid(token, expected_identity):
    try:
        identity = _session_identity(token)
        if identity is None or identity != expected_identity:
            return False
        # Fresh, short-lived DB session: don't reuse a handshake snapshot or
        # pin a database connection for a potentially hours-long game.
        with SessionLocal() as session:
            user = session.get(User, identity[0])
            return bool(user and user.is_active and user.auth_session_version == identity[1])
    except Exception:
        return False


@router.websocket("/ws/{room_code}")
async def websocket_endpoint(websocket: WebSocket, room_code: str, db: Session = Depends(get_db)):
    origins = {v.strip().rstrip("/") for v in settings.FRONTEND_ORIGINS.split(",")}
    origins.add(settings.SITE_URL.rstrip("/"))
    if websocket.headers.get("origin", "").rstrip("/") not in origins or not re.fullmatch(r"[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}", room_code):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    identity = _session_identity(websocket.cookies.get(USER_COOKIE))
    user = db.get(User, identity[0]) if identity else None
    if not user or not user.is_active or identity[1] != user.auth_session_version:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    player_id = str(user.id)
    player_name = user.display_name or "Player"
    # A match can last hours. Do not pin a database connection for the socket lifetime.
    db.close()
    token = websocket.cookies.get(USER_COOKIE)
    websocket = SessionWebSocket(websocket, lambda: _socket_session_valid(token, identity))
    connection_id = str(uuid.uuid4())
    try:
        if await manager.connect(websocket, room_code, connection_id, player_id) is False:
            await websocket.stop()
            return
    except WebSocketDisconnect:
        manager.disconnect(room_code, connection_id)
        await websocket.stop()
        return
    except RedisError:
        manager.disconnect(room_code, connection_id)
        await websocket.close(code=1013, reason="Rooms temporarily unavailable")
        await websocket.stop()
        return
    window, count, voice_count, voice_bytes = time.monotonic(), 0, 0, 0
    try:
        while True:
            raw = await websocket.receive_text()
            if len(raw) > 16384:
                await websocket.close(code=1009)
                break
            now = time.monotonic()
            if now - window > 10:
                window, count, voice_count, voice_bytes = now, 0, 0, 0
            try:
                message = json.loads(raw)
                if not isinstance(message, dict) or not isinstance(message.get("action"), str) or not isinstance(message.get("payload", {}), dict):
                    raise ValueError()
                if message["action"].startswith("VOICE_"):
                    voice_count += 1
                    voice_bytes += len(raw)
                    if voice_count > 120 or voice_bytes > 200000:
                        await websocket.close(code=1008)
                        break
                    try:
                        await voice_event(manager, room_code, connection_id, player_id, message["action"], message.get("payload", {}))
                    except (LockError, RedisError):
                        await websocket.send_json({"type": "VOICE_ERROR", "detail": "Room audio temporarily busy. Retry voice."})
                    continue
                count += 1
                if count > 50:
                    await websocket.close(code=1008)
                    break
                if len(raw) > 2048:
                    await websocket.close(code=1009)
                    break
                if message["action"] == "PING":
                    await websocket.send_json({"type": "PONG"})
                    continue
                if message["action"] == "LEAVE_ROOM":
                    await voice_event(manager, room_code, connection_id, player_id, "VOICE_LEAVE", {})
                await manager.process_client_event(room_code, player_id, message["action"], message.get("payload", {}), player_name)
            except (ValueError, TypeError):
                count += 1
                if count > 50:
                    await websocket.close(code=1008)
                    break
                await websocket.send_json({"type": "ERROR", "detail": "Invalid action format."})
    except WebSocketDisconnect:
        pass
    finally:
        await websocket.stop()
        try:
            await voice_event(manager, room_code, connection_id, player_id, "VOICE_LEAVE", {})
        except (RedisError, LockError, ValueError, RuntimeError):
            pass
        manager.disconnect(room_code, connection_id)
