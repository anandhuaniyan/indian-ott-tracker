"""Loopback-only QA process: real PostgreSQL/Redis transport, no production hooks."""
import os
import asyncio
import secrets
from pathlib import Path
os.environ.update(DATABASE_URL="postgresql+psycopg://chessqa:disposable-chess-qa-only@127.0.0.1:55447/chessqa_v2",
    REDIS_URL="redis://127.0.0.1:6397/0",ENVIRONMENT="test",SECRET_KEY="multiplayer-staging-workers-only",
    SITE_URL="http://127.0.0.1:5198",FRONTEND_ORIGINS="http://127.0.0.1:5198,http://127.0.0.1:5199",
    VOICE_STUN_URLS="stun:127.0.0.1:53479",VOICE_TURN_URLS="turn:127.0.0.1:53479?transport=udp,turn:127.0.0.1:53479?transport=tcp",
    VOICE_TURN_SECRET="disposable-turn-qa-only",SMTP_HOST="",SMTP_FROM="",SMTP_USERNAME="",SMTP_PASSWORD="",
    DISCORD_WEBHOOK_URL="",DISCORD_BOT_ENDPOINT="")
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import FileResponse, JSONResponse
from app.api.v1.games_multiplayer import router, manager
from app.api.v1.auth import router as auth_router
from app.api.v1.games import router as games_router
from app.database.connection import SessionLocal
from app.models.community_rating import User
from app.models.chess import ChessResult,ChessRating
from app.core.user_auth import create_user_session,USER_COOKIE,require_user
from app.core.games import create_game
from sqlalchemy import select,func

app=FastAPI(title="DISPOSABLE MULTIPLAYER RELEASE QA")
app.include_router(router);app.include_router(auth_router);app.include_router(games_router)
listener=None
original_finalize=manager.finalize_chess
async def injected_pending(game):
    # A documented fixture simulates temporary result storage unavailability.
    # No failed application exception/HTTP response is suppressed.
    if await manager.redis.get(f"qa:pending:{game.room_code}"):return
    await original_finalize(game)
manager.finalize_chess=injected_pending

@app.on_event("startup")
async def start():
    global listener
    await manager.connect_redis();listener=asyncio.create_task(manager.listen_to_redis())

@app.on_event("shutdown")
async def stop():
    if listener:listener.cancel();await asyncio.gather(listener,return_exceptions=True)
    await manager.close()

@app.get("/__qa/health")
async def health():
    return {"pid":os.getpid(),"production":False,"redis":await manager.redis.ping(),
            "connections":sum(len(room) for room in manager.active_connections.values())}

@app.post("/__qa/identity/{uid}")
def identity(uid:int):
    if not 1<=uid<=20:raise HTTPException(404)
    with SessionLocal() as db:
        if not db.get(User,uid):raise HTTPException(404)
    response=JSONResponse({"user_id":uid,"production":False})
    response.set_cookie(USER_COOKIE,create_user_session(uid),httponly=True,samesite="lax")
    return response

@app.post("/__qa/room/{count}")
async def room(count:int):
    if count not in {2,4,6}:raise HTTPException(400)
    code="".join(secrets.choice("23456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(6))
    game=create_game("color-clash",code,"1")
    for uid in range(1,count+1):game.add_player(str(uid),f"QA {uid}")
    await manager.save_game(game)
    return {"room_code":code}

@app.post("/__qa/disconnect/{code}/{uid}")
async def disconnect(code:str,uid:str):
    connections=list(manager.active_connections.get(code,{}).values())
    for connection in connections:
        if connection["player_id"]==uid:await connection["socket"].close(code=1012,reason="QA worker handoff")
    return {"closed":sum(c["player_id"]==uid for c in connections)}

@app.post("/__qa/chess/{kind}")
async def chess_case(kind:str):
    if kind not in {"timeout","pending"}:raise HTTPException(404)
    code="".join(secrets.choice("23456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(6))
    game=create_game("chess",code,"13");game.add_player("13","Clock One");game.add_player("14","Clock Two")
    game.options.update(timer="5 min",host_color="White");game.start_game()
    if kind=="pending":
        game.process_action("14","RESIGN",{})
        await manager.redis.setex(f"qa:pending:{code}",3,"fixture temporary database outage")
    else:game.remaining["13"]=.3
    await manager.save_game(game)
    return {"room_code":code,"match_token":game.match_token}

@app.get("/__qa/chess-result/{code}/{token}")
async def chess_result(code:str,token:str):
    game=await manager.load_game(code)
    with SessionLocal() as db:
        result=db.get(ChessResult,token)
        rows=[db.get(ChessRating,uid) for uid in (13,14)]
    return {"game_state":game.state if game else None,"active":code in await manager.redis.smembers("chess:active"),
        "record":result.summary if result else None,"ratings":[row.rating if row else 1000 for row in rows]}

@app.get("/{route:path}")
def static(route:str):
    dist=Path(__file__).resolve().parents[1]/"tmp/multiplayer-20261011/dist"
    target=(dist/route).resolve()
    if not target.is_relative_to(dist.resolve()):raise HTTPException(404)
    return FileResponse(target if target.is_file() else dist/"index.html")

if __name__=="__main__":
    import sys,uvicorn
    port=int(sys.argv[1]);assert port in {5198,5199}
    uvicorn.run(app,host="127.0.0.1",port=port)
