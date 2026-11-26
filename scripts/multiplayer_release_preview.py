"""One loopback-only production-build fixture; no real DB/Redis/services."""
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
os.environ.update(GAMES_PREVIEW_PORT="5197", GAMES_PREVIEW_FRONTEND_PORT="5197",
    GAMES_PREVIEW_SQLITE_FILE=str(root / "tmp/multiplayer-20261011/qa.sqlite"),
    GAMES_PREVIEW_DIST=str(root / "tmp/multiplayer-20261011/dist"),
    VOICE_STUN_URLS="", VOICE_TURN_URLS="", VOICE_TURN_SECRET="",
    SMTP_HOST="", SMTP_FROM="", SMTP_USERNAME="", SMTP_PASSWORD="",
    DISCORD_WEBHOOK_URL="", DISCORD_BOT_ENDPOINT="")

from scripts.games_local_preview import app, local_rooms, LocalSession
import app.database.connection as connection
connection.SessionLocal = LocalSession  # Durable Chess writes go ONLY to this fixture.

# Register fixture routes ahead of the existing SPA catch-all.
from fastapi import APIRouter, HTTPException
fixture = APIRouter()
from app.api.v1.auth import router as auth_router
from app.core.user_auth import hash_password
from app.models.community_rating import User
from datetime import datetime, timezone
with LocalSession() as db:
    for uid in (1, 2):
        user = db.get(User, uid)
        user.password_hash = hash_password("Local-Chess-QA-123")
        user.email_verified_at = datetime.now(timezone.utc)
    db.commit()

@fixture.post("/__multiplayer_test__/position/{kind}")
async def position(kind: str):
    import chess
    import secrets
    from app.core.games.chess_game import ChessGame
    code = "".join(secrets.choice("23456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(6))
    game = ChessGame(code, "1")
    game.add_player("1", "Local Player"); game.add_player("2", "Local Admin")
    game.options.update(host_color="White", timer="5 min" if kind == "timeout" else "No Timer")
    game.start_game()
    if kind == "promotion":
        game.board = chess.Board("7k/P7/8/8/8/8/8/7K w - - 0 1")
    elif kind == "timeout":
        game.remaining["1"] = 2
    else:
        raise HTTPException(404)
    await local_rooms.save_game(game)
    return {"room_code": code}

app.router.routes[-1:-1] = [*fixture.routes, *auth_router.routes]

@app.on_event("startup")
async def start_clocks():
    import asyncio
    local_rooms.clock_task = asyncio.create_task(local_rooms.watch_chess_clocks())

@app.on_event("shutdown")
async def stop_clocks():
    import asyncio
    if local_rooms.clock_task:
        local_rooms.clock_task.cancel()
        await asyncio.gather(local_rooms.clock_task, return_exceptions=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5197)
