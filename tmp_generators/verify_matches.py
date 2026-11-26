import asyncio
from app.core.games.color_clash import ColorClashGame
from app.core.games.reverse_chaos import ReverseChaosGame
from app.core.games.five_lines import FiveLinesGame
from app.core.games.property_empire import PropertyEmpireGame

def simulate(game_class):
    game = game_class("ROOM1", "p1")
    game.add_player("p1", "Alice", False)
    game.add_player("p2", "Bot1", True)
    
    game.handle_lobby_action("p1", "TOGGLE_READY", {})
    game.handle_lobby_action("p1", "START_GAME", {})
    
    max_turns = 1000
    turns = 0
    while game.state == "PLAYING" and turns < max_turns:
        # Let bots act
        bot_acted = True
        while bot_acted and game.state == "PLAYING":
            bot_acted = game.process_bot_turn()
            
        if game.state != "PLAYING":
            break
            
        # Mock human action to progress
        current = game.players[game.turn_index]
        if not current["is_bot"]:
            p1 = current["id"]
            if isinstance(game, ColorClashGame) or isinstance(game, ReverseChaosGame):
                # Try to play first valid card
                played = False
                for i, c in enumerate(game.hands[p1]):
                    if game.process_action(p1, "PLAY_CARD", {"card_index": i, "declared_color": "Red"}):
                        played = True
                        break
                if not played:
                    # check challenge state
                    if getattr(game, 'challenge_state', None) and game.challenge_state["challenger_player"] == p1:
                        game.process_action(p1, "ACCEPT_WDF", {})
                    # check last card
                    elif getattr(game, 'last_card_pending', None) and game.last_card_pending["player_id"] == p1:
                        game.process_action(p1, "CALL_LAST_CARD", {})
                    elif getattr(game, 'pending_penalty', None) and game.pending_penalty["target"] == p1:
                        game.process_action(p1, "ACCEPT_PENALTY", {})
                    else:
                        game.process_action(p1, "DRAW", {})
            elif isinstance(game, FiveLinesGame):
                played = False
                for i in range(len(game.hands[p1])):
                    for y in range(10):
                        for x in range(10):
                            if game.process_action(p1, "PLAY_CARD", {"card_index": i, "x": x, "y": y}):
                                played = True
                                break
                        if played: break
                    if played: break
                if not played:
                    game.process_action(p1, "PASS", {})
            elif isinstance(game, PropertyEmpireGame):
                if game.state_subphase == "AUCTION" and game.auction_state:
                    if p1 in game.auction_state["active_bidders"]:
                        game.process_action(p1, "PASS_BID", {})
                elif game.state_subphase == "IDLE":
                    game.process_action(p1, "ROLL_DICE", {})
                elif game.state_subphase == "BUY_DECISION":
                    game.process_action(p1, "DECLINE_PROPERTY", {}) # forces auction to test it
                elif game.state_subphase == "END_TURN":
                    game.process_action(p1, "END_TURN", {})
        
        turns += 1
        
    print(f"{game_class.__name__} Finished in {turns} turns. State: {game.state}, Winner: {game.winner_id}")
    return game.state == "FINISHED"

def main():
    s1 = simulate(ColorClashGame)
    s2 = simulate(ReverseChaosGame)
    s3 = simulate(FiveLinesGame)
    s4 = simulate(PropertyEmpireGame)
    
    if s1 and s2 and s3 and s4:
        print("ALL MATCHES COMPLETED VERIFIED")
    else:
        print("FAILED TO COMPLETE ALL MATCHES")

if __name__ == "__main__":
    main()
