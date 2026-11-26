"""Game #25 loopback fixture only. No production DB/Redis/hooks/notifications."""
import os
from pathlib import Path
root = Path(__file__).resolve().parents[1]
os.environ.update(GAMES_PREVIEW_PORT="5226", GAMES_PREVIEW_FRONTEND_PORT="5226",
                  GAMES_PREVIEW_SQLITE_FILE=str(root / "tmp/sequence-finder-20261013/fixture.sqlite"),
                  GAMES_PREVIEW_DIST=str(root / "tmp/sequence-finder-20261013/dist"),
                  SMTP_HOST="", SMTP_FROM="", DISCORD_WEBHOOK_URL="", DISCORD_BOT_ENDPOINT="",
                  VOICE_STUN_URLS="", VOICE_TURN_URLS="", VOICE_TURN_SECRET="")
from scripts.games_local_preview import app, local_rooms, LocalSession
import app.database.connection as connection
connection.SessionLocal = LocalSession
from app.models.community_rating import User
from app.core.user_auth import create_user_session, USER_COOKIE, hash_password
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from app.api.v1.auth import router as auth_router
from datetime import datetime, timezone
routes = APIRouter()
with LocalSession() as db:
    for uid in range(1, 5):
        user = db.get(User, uid)
        if not user:
            user = User(id=uid, email=f"sequence{uid}@local.invalid", display_name=f"QA Seat {uid}", is_active=True, role="USER")
            db.add(user)
        user.password_hash = hash_password("Local-Sequence-QA-123")
        user.email_verified_at = datetime.now(timezone.utc)
    db.commit()

@routes.post("/__sequence_test__/identity/{uid}")
def identity(uid: int):
    if uid not in range(1, 5):raise HTTPException(404)
    r = JSONResponse({"local_fixture":True,"uid":uid})
    r.set_cookie(USER_COOKIE,create_user_session(uid),httponly=True,samesite="lax")
    return r

# Fixture login and four synthetic users are NEVER registered in app.main.
spa = app.router.routes.pop()
app.include_router(routes)
app.include_router(auth_router)
app.router.routes.append(spa)

@app.on_event("startup")
async def start_local_clock():
    import asyncio
    local_rooms.clock_task = asyncio.create_task(local_rooms.watch_chess_clocks())

@app.on_event("shutdown")
async def stop_local_clock():
    import asyncio
    if local_rooms.clock_task:
        local_rooms.clock_task.cancel()
        await asyncio.gather(local_rooms.clock_task, return_exceptions=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5226)
