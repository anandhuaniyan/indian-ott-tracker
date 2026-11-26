"""Loopback-only Chess graphics/history fixture. No production services or startup hooks."""
import os,asyncio,secrets
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.environ.update(GAMES_PREVIEW_PORT='5391',GAMES_PREVIEW_FRONTEND_PORT='5391',GAMES_PREVIEW_DIST=str(root/'tmp/chess-premium-history-20261018/dist'),SMTP_HOST='',SMTP_FROM='',DISCORD_WEBHOOK_URL='',DISCORD_BOT_ENDPOINT='',VOICE_STUN_URLS='',VOICE_TURN_URLS='',VOICE_TURN_SECRET='')
from scripts.games_local_preview import app,local_rooms,LocalSession
import app.database.connection as connection
connection.SessionLocal=LocalSession
from app.core.games import create_game
from fastapi import HTTPException
import chess
CASES={
 'opening':(chess.STARTING_FEN,[]),
 'history':(chess.STARTING_FEN,['e2e4','e7e5']),
 'ai':(chess.STARTING_FEN,['e2e4','e7e5']),
 'castle':('r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1',['e1g1']),
 'en-passant':('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1',['e5d6']),
 'promotion':('1r5k/P7/8/8/8/8/8/7K w - - 0 1',['a7b8n']),
 'capture':('4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1',['e4d5']),
 'check':('4k3/3R4/8/8/8/8/8/4K3 w - - 0 1',['d7e7','e8d8']),
 'mate':('7k/6pp/8/8/8/5Q2/5PPP/6K1 w - - 0 1',['f3a8']),
 'stalemate':('7k/8/5KQ1/8/8/8/8/8 w - - 0 1',['g6f7']),
 'resignation':(chess.STARTING_FEN,['e2e4','e7e5']),
}
def snapshot(game):
 return {'fen':game.board.fen(),'stack':[m.uci() for m in game.board.move_stack],'moves':game.moves,'current_turn':game.current_turn,'remaining':game.remaining,'clock_stamp':game.clock_stamp,'rated':game.rated,'state':game.state,'sequence':game.action_sequence,'rating_record':game.rating_record}
@app.post('/__chess_history__/position/{scenario}')
async def position(scenario:str):
 if scenario not in CASES:raise HTTPException(404)
 code=''.join(secrets.choice('23456789ABCDEFGHJKLMNPQRSTUVWXYZ') for _ in range(6))
 game=create_game('chess',code,'1');game.add_player('1','Local Player');game.add_player('2','Local Computer' if scenario=='ai' else 'Local Admin',is_bot=scenario=='ai')
 game.options.update(host_color='White',timer='5 min');assert game.start_game()
 fen,moves=CASES[scenario];game.board=chess.Board(fen);assert game.board.is_valid()
 for uci in moves:
  move=chess.Move.from_uci(uci);assert move in game.board.legal_moves;assert game._play(move)
 if scenario=='resignation':game._finish('resignation','2')
 await local_rooms.save_game(game)
 return {'code':code,'expected':snapshot(game),'production':False}
@app.get('/__chess_history__/snapshot/{code}')
async def get_snapshot(code:str):
 game=await local_rooms.load_game(code)
 if not game:raise HTTPException(404)
 return snapshot(game)
@app.post('/__chess_history__/advance/{code}')
async def advance(code:str):
 game=await local_rooms.load_game(code)
 if not game:raise HTTPException(404)
 move=chess.Move.from_uci('g1f3');assert move in game.board.legal_moves;assert game._play(move)
 await local_rooms.save_game(game);await local_rooms.broadcast_state(game)
 return snapshot(game)
# All fixture routes precede the SPA fallback; nothing is imported by production.
for route in list(app.router.routes):
 if getattr(route,'path','').startswith('/__chess_history__'):
  app.router.routes.remove(route);app.router.routes.insert(0,route)
if __name__=='__main__':
 import uvicorn
 uvicorn.run(app,host='127.0.0.1',port=5391,access_log=False,loop=asyncio.SelectorEventLoop)
