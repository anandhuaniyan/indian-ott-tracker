"""Bounded localhost-only control-layout QA; no production startup hooks."""
import os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
task_port=os.environ.get("CONTROLS_QA_PORT","5239")
task_dist=os.environ.get("CONTROLS_QA_DIST","tmp/games-controls-20261013/dist")
os.environ.update(GAMES_PREVIEW_PORT=task_port,GAMES_PREVIEW_FRONTEND_PORT=task_port,
 GAMES_PREVIEW_SQLITE_FILE=str(root/"tmp/games-controls-20261013/fixture.sqlite"),
 GAMES_PREVIEW_DIST=str(root/task_dist),SMTP_HOST="",SMTP_FROM="",DISCORD_WEBHOOK_URL="",
 DISCORD_BOT_ENDPOINT="",VOICE_STUN_URLS="",VOICE_TURN_URLS="",VOICE_TURN_SECRET="")
from scripts.games_local_preview import app,local_rooms,LocalSession
import app.database.connection as connection
connection.SessionLocal=LocalSession
@app.on_event("startup")
async def start_clock():
 import asyncio
 local_rooms.clock_task=asyncio.create_task(local_rooms.watch_chess_clocks())
@app.on_event("shutdown")
async def stop_clock():
 import asyncio
 if local_rooms.clock_task:
  local_rooms.clock_task.cancel()
  await asyncio.gather(local_rooms.clock_task,return_exceptions=True)
if __name__=="__main__":
 import uvicorn
 uvicorn.run(app,host="127.0.0.1",port=int(task_port),access_log=False)
