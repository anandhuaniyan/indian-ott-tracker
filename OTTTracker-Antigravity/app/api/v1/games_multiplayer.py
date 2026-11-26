"""Authenticated room transport. No client identity or hidden hands are trusted."""
import json
import re
import time
import uuid
from redis.exceptions import RedisError
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.config.settings import settings
from app.core.user_auth import USER_COOKIE, _session_identity
from app.models.community_rating import User
from app.core.multiplayer import manager

router = APIRouter(prefix="/api/v1/multiplayer", tags=["Multiplayer Games"])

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
    connection_id = str(uuid.uuid4())
    try:
        if await manager.connect(websocket, room_code, connection_id, player_id) is False:
            return
    except RedisError:
        manager.disconnect(room_code, connection_id)
        await websocket.close(code=1013, reason="Rooms temporarily unavailable")
        return
    window, count = time.monotonic(), 0
    try:
        while True:
            raw = await websocket.receive_text()
            if len(raw) > 2048:
                await websocket.close(code=1009)
                break
            now = time.monotonic()
            if now - window > 10:
                window, count = now, 0
            count += 1
            if count > 50:
                await websocket.close(code=1008)
                break
            try:
                message = json.loads(raw)
                if not isinstance(message, dict) or not isinstance(message.get("action"), str) or not isinstance(message.get("payload", {}), dict):
                    raise ValueError()
                if message["action"] == "PING":
                    await websocket.send_json({"type": "PONG"})
                    continue
                await manager.process_client_event(room_code, player_id, message["action"], message.get("payload", {}), player_name)
            except (ValueError, TypeError):
                await websocket.send_json({"type": "ERROR", "detail": "Invalid action format."})
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(room_code, connection_id)
