"""Task-owned loopback movement fixture. Never connects to production."""
import asyncio,os
from pathlib import Path
import scripts.chess_premium_history_preview as preview
from scripts.games_local_preview import FixtureSPA
from starlette.routing import Mount
from fastapi import HTTPException
import chess
from app.config.settings import settings
settings.FRONTEND_ORIGINS='http://127.0.0.1:5392'
settings.SITE_URL='http://127.0.0.1:5392'

root=Path.cwd()
dist=root/'tmp/chess-movement-20261018/dist'
if os.environ.get('CHESS_MOTION_BASELINE')=='1':dist=root/'ops/chess-premium-release-20261018/dist'
async def display_only_result(game):
    if game.state=='FINISHED' and not game.rating_record:
        game.rating_record={'match_token':game.match_token,'ratings':[],'qa_display_only':True}
    return True
preview.local_rooms.finalize_chess=display_only_result
for name,(fen,moves) in list(preview.CASES.items()):
    preview.CASES['live-'+name]=(fen,[])
preview.CASES['black-castle']=('r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1',[])
@preview.app.post('/__chess_motion__/bot/{code}')
async def bot(code:str):
    game=await preview.local_rooms.load_game(code)
    game.players[1].update(is_bot=True,bot_difficulty='Easy')
    await preview.local_rooms.save_game(game)
    return {'synthetic':True}
@preview.app.post('/__chess_motion__/move/{code}/{uci}')
async def move(code:str,uci:str):
    game=await preview.local_rooms.load_game(code)
    if not game: raise HTTPException(404)
    move=chess.Move.from_uci(uci)
    if move not in game.board.legal_moves: raise HTTPException(400)
    assert game._play(move)
    await preview.local_rooms.save_game(game)
    await preview.local_rooms.broadcast_state(game)
    return preview.snapshot(game)
for route in list(preview.app.router.routes):
    if getattr(route,'path','').startswith('/__chess_motion__'):
        preview.app.router.routes.remove(route);preview.app.router.routes.insert(0,route)
for route in list(preview.app.router.routes):
    if isinstance(route,Mount) and route.name=='qa-production-dist':preview.app.router.routes.remove(route)
preview.app.mount('/',FixtureSPA(directory=dist,html=True),name='qa-production-dist')
if __name__=='__main__':
    import uvicorn
    uvicorn.run(preview.app,host='127.0.0.1',port=5392,access_log=False,loop=asyncio.SelectorEventLoop)
