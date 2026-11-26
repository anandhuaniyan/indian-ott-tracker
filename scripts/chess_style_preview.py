"""Isolated Chess presentation fixture for the critical CSS loading repair."""
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
os.environ.update(
    GAMES_PREVIEW_PORT="5241", GAMES_PREVIEW_FRONTEND_PORT="5241",
    GAMES_PREVIEW_SQLITE_FILE=str(root / "tmp/game-style-loading-20261014/chess-fixture.sqlite"),
    GAMES_PREVIEW_DIST=str(root / "tmp/game-style-loading-20261014/dist"),
    SMTP_HOST="", SMTP_FROM="", DISCORD_WEBHOOK_URL="", DISCORD_BOT_ENDPOINT="",
    VOICE_STUN_URLS="", VOICE_TURN_URLS="", VOICE_TURN_SECRET="",
)
from scripts.games_local_preview import app, local_rooms, LocalSession
import app.database.connection as connection
connection.SessionLocal = LocalSession

@app.on_event("startup")
async def start_clock():
    import asyncio
    local_rooms.clock_task = asyncio.create_task(local_rooms.watch_chess_clocks())

@app.on_event("shutdown")
async def stop_clock():
    import asyncio
    if local_rooms.clock_task:
        local_rooms.clock_task.cancel()
        await asyncio.gather(local_rooms.clock_task, return_exceptions=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5241)
