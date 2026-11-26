"""Generate a legal, natural Easy match plan for browser replay; no services."""
import json
from pathlib import Path
from app.core.games.chess_game import ChessGame

game=ChessGame("ABC234","1")
game.add_player("1","Human");game.add_player("bot_qa","Easy",True,"Easy")
game.options["host_color"]="White"
game.start_game()
moves=[]
for _ in range(300):
    if game.state=="FINISHED":
        break
    planner=ChessGame.from_dict(game.to_dict())
    planner.players=[dict(player) for player in planner.players]
    planner.players[0].update(is_bot=True,bot_difficulty="Hard")
    assert planner.process_bot_turn()
    chosen=planner.moves[-1]["uci"]
    assert game.process_action("1","MOVE",{"from":chosen[:2],"to":chosen[2:4],"promotion":chosen[4:]})
    reply=None
    if game.state=="PLAYING":
        assert game.process_bot_turn()
        reply=game.moves[-1]["uci"]
    moves.append({"human":chosen,"reply":reply})
assert game.state=="FINISHED", "Planner must generate a complete natural match"
target=Path(__file__).resolve().parents[1]/"tmp/multiplayer-20261011/ai-plan.json"
target.write_text(json.dumps({"moves":moves,"result":game.result_reason,"winner":game.winner_id},indent=2),encoding="utf-8")
print(f"Natural Easy match plan: {len(moves)} human moves, {game.result_reason}")
