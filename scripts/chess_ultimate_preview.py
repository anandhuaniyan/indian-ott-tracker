"""Task-owned loopback QA, in-memory users/rooms, never production DB/services."""
import asyncio
import time
from pathlib import Path
import scripts.chess_movement_preview as movement
from scripts.games_local_preview import FixtureSPA
from starlette.routing import Mount
from app.config.settings import settings
preview=movement.preview
# The current authentication implementation now requires a shared session store.
# Inject a synchronous, expiring IN-MEMORY Redis-shaped store in THIS disposable
# process only. Keep actual cookie signing/user dependencies; no production Redis
# connection, backend source edit or authentication fallback is introduced.
import app.core.user_auth as user_auth
class LocalAuthMemory:
 def __init__(self):self.rows={}
 def setex(self,key,ttl,value):self.rows[key]=(time.monotonic()+ttl,value.encode() if isinstance(value,str) else value);return True
 def get(self,key):
  row=self.rows.get(key)
  return row[1] if row and row[0]>time.monotonic() else None
 def delete(self,key):return int(self.rows.pop(key,None) is not None)
auth_memory=LocalAuthMemory()
user_auth._redis_client=lambda:auth_memory
settings.FRONTEND_ORIGINS='http://127.0.0.1:5396'
settings.SITE_URL='http://127.0.0.1:5396'
for route in list(preview.app.router.routes):
 if isinstance(route,Mount) and route.name=='qa-production-dist':preview.app.router.routes.remove(route)
preview.app.mount('/',FixtureSPA(directory=Path.cwd()/'tmp/chess-ultimate-20261020/dist',html=True),name='qa-production-dist')
if __name__=='__main__':
 import uvicorn
 uvicorn.run(preview.app,host='127.0.0.1',port=5396,access_log=False,loop=asyncio.SelectorEventLoop)
