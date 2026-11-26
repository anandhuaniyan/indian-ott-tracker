"""Local Chess presentation QA: loopback, task SQLite, memory rooms; never production."""
import os,sys,secrets,asyncio
from pathlib import Path
root=Path(__file__).resolve().parents[1]
run=sys.argv[1]
assert run in ('chromium','webkit')
os.environ.update(GAMES_PREVIEW_PORT='5278',GAMES_PREVIEW_FRONTEND_PORT='5278',
 GAMES_PREVIEW_DIST=str(root/'tmp/chess-local-polish-20261014/verified-dist'),
 GAMES_PREVIEW_SQLITE_FILE=str(root/f'tmp/chess-local-polish-20261014/{run}-verified-fixture.sqlite'),
 SMTP_HOST='',SMTP_FROM='',DISCORD_WEBHOOK_URL='',DISCORD_BOT_ENDPOINT='',VOICE_STUN_URLS='',VOICE_TURN_URLS='',VOICE_TURN_SECRET='')
from scripts.games_local_preview import app,local_rooms,LocalSession
import app.database.connection as connection
connection.SessionLocal=LocalSession
from app.core.games import create_game
from fastapi import HTTPException
import chess

POSITIONS={
 'opening':chess.STARTING_FEN,
 'castle':'r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1',
 'en-passant':'4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1',
 'promotion':'1r5k/P7/8/8/8/8/8/7K w - - 0 1',
 'capture':'4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1',
 'mate':'7k/6pp/8/8/8/5Q2/5PPP/6K1 w - - 0 1',
 'stalemate':'7k/8/5KQ1/8/8/8/8/8 w - - 0 1',
 'timeout':chess.STARTING_FEN,
}
@app.post('/__chess_polish__/position/{scenario}')
async def position(scenario:str):
 if scenario not in POSITIONS:raise HTTPException(404)
 code=''.join(secrets.choice('23456789ABCDEFGHJKLMNPQRSTUVWXYZ') for _ in range(6))
 game=create_game('chess',code,'1')
 game.add_player('1','Local Player');game.add_player('2','Local Admin')
 game.options.update(host_color='White',timer='5 min')
 assert game.start_game()
 game.board=chess.Board(POSITIONS[scenario]);assert game.board.is_valid()
 if scenario=='timeout':game.remaining['1']=2
 await local_rooms.save_game(game)
 return {'code':code,'production':False}

# The imported fixture already has a final SPA mount; put this QA endpoint first.
app.router.routes.insert(0,app.router.routes.pop())

@app.on_event('startup')
async def clock_start():local_rooms.clock_task=asyncio.create_task(local_rooms.watch_chess_clocks())
@app.on_event('shutdown')
async def clock_stop():
 if local_rooms.clock_task:
  local_rooms.clock_task.cancel();await asyncio.gather(local_rooms.clock_task,return_exceptions=True)
if __name__=='__main__':
 import uvicorn
 uvicorn.run(app,host='127.0.0.1',port=5278,access_log=False,loop=asyncio.SelectorEventLoop)
