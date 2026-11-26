"""Local rules engine coverage, independent of transport/rating implementation."""
import chess
import pytest

from app.core.games.chess_game import ChessGame


def game(timer="No Timer", color="White", bot=False):
    match = ChessGame("ABC234", "a")
    assert match.add_player("a", "Alice")
    assert match.add_player("b", "Bob", is_bot=bot)
    assert match.handle_lobby_action("a", "CHANGE_OPTIONS", {"timer": timer, "host_color": color})
    assert match.start_game()
    return match


def move(match, source, target, promotion=""):
    return match.process_action(match.current_turn, "MOVE", {"from": source, "to": target, "promotion": promotion})


def test_two_seats_host_options_and_random_colors():
    match = game(color="Random")
    assert set(match.colors.values()) == {"white", "black"}
    assert not match.add_player("c", "Third")
    assert match.add_player("a", "Alice")
    assert not match.handle_lobby_action("a", "CHANGE_OPTIONS", {"timer": "5 min"})
    lobby = ChessGame("ABC234", "a")
    assert not lobby.handle_lobby_action("b", "CHANGE_OPTIONS", {"timer": "5 min"})
    assert not lobby.handle_lobby_action("a", "CHANGE_OPTIONS", {"timer": "30 sec"})


def test_illegal_and_forged_actions_do_not_change_board():
    match = game()
    initial = match.board.fen()
    assert not match.process_action("b", "MOVE", {"from": "e7", "to": "e5"})
    assert not move(match, "e2", "e5")
    assert not match.process_action("a", "MOVE", {"from": "e2", "to": "e4", "fen": initial})
    assert not match.process_action("intruder", "RESIGN", {})
    assert not move(match, "e2", "e4", "q")
    assert match.board.fen() == initial


def test_checkmate_and_replay_serialization():
    match = game()
    for source, target in [("f2", "f3"), ("e7", "e5"), ("g2", "g4"), ("d8", "h4")]:
        assert move(match, source, target)
    assert match.state == "FINISHED" and match.winner_id == "b"
    assert match.result_reason == "checkmate"
    restored = ChessGame.from_dict(match.to_dict())
    assert restored.board.fen() == match.board.fen()
    assert restored.moves == match.moves
    assert not move(restored, "a2", "a3")


def test_castling_and_en_passant():
    match = game()
    match.board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    assert move(match, "e1", "g1")
    assert match.board.piece_at(chess.F1).piece_type == chess.ROOK
    assert match.moves[-1]["castling"]
    match = game()
    for source, target in [("e2", "e4"), ("a7", "a6"), ("e4", "e5"), ("d7", "d5"), ("e5", "d6")]:
        assert move(match, source, target)
    assert match.board.piece_at(chess.D5) is None
    assert match.moves[-1]["en_passant"] and match.moves[-1]["capture"]


@pytest.mark.parametrize("promotion", ["q", "r", "b", "n"])
def test_promotion_choice_required(promotion):
    match = game()
    match.board = chess.Board("7k/P7/8/8/8/8/8/7K w - - 0 1")
    assert not move(match, "a7", "a8")
    assert move(match, "a7", "a8", promotion)
    assert match.board.piece_at(chess.A8).symbol() == promotion.upper()


def test_threefold_claim_survives_reconnect():
    match = game()
    for _ in range(2):
        for source, target in [("g1", "f3"), ("g8", "f6"), ("f3", "g1"), ("f6", "g8")]:
            assert move(match, source, target)
    restored = ChessGame.from_dict(match.to_dict())
    assert restored.board.can_claim_threefold_repetition()
    assert restored.process_action("a", "CLAIM_DRAW", {})
    assert restored.state == "FINISHED" and restored.winner_id is None


def test_draw_and_resign():
    match = game()
    assert not match.process_action("a", "ACCEPT_DRAW", {})
    assert match.process_action("a", "OFFER_DRAW", {})
    assert not match.process_action("a", "ACCEPT_DRAW", {})
    assert match.process_action("b", "DECLINE_DRAW", {})
    assert match.process_action("b", "OFFER_DRAW", {})
    assert match.process_action("a", "ACCEPT_DRAW", {})
    assert match.result_reason == "agreement"
    match = game()
    assert match.process_action("a", "RESIGN", {})
    assert match.winner_id == "b"


@pytest.mark.parametrize("timer,seconds", list(ChessGame.CLOCKS.items()))
def test_authoritative_clocks(timer, seconds):
    match = game(timer=timer)
    start = match.clock_stamp
    assert match.clock_values(start + 12)["b"] == seconds
    if seconds is None:
        assert match.clock_values(start + 100000)["a"] is None
        assert not match.tick(start + 100000)
    else:
        assert match.clock_values(start + 12)["a"] == seconds - 12
        assert match.tick(start + seconds + 1)
        assert match.winner_id == "b" and match.result_reason == "timeout"


def test_timeout_without_mating_material_is_draw():
    match = game(timer="5 min")
    match.board = chess.Board("7k/8/8/8/8/8/8/R6K w - - 0 1")
    assert match.tick(match.clock_stamp + 301)
    assert match.winner_id is None and match.result_reason == "timeout draw"


def test_pinned_piece_cannot_expose_king_and_castle_cannot_cross_check():
    match = game()
    match.board = chess.Board("4r1k1/8/8/8/8/8/4R3/4K3 w - - 0 1")
    assert not move(match,"e2","f2")
    match.board = chess.Board("5r1k/8/8/8/8/8/8/4K2R w K - 0 1")
    assert not move(match,"e1","g1")


@pytest.mark.parametrize("fen,source,target,reason",[
    ("7k/5K2/8/6Q1/8/8/8/8 w - - 0 1","g5","g6","stalemate"),
    ("6k1/8/8/8/3n4/2B5/5K2/8 w - - 0 1","c3","d4","insufficient material"),
    ("7k/8/8/8/8/8/8/R6K w - - 149 80","a1","a2","seventyfive moves"),
])
def test_automatic_draw_rules(fen,source,target,reason):
    match=game();match.board=chess.Board(fen)
    assert move(match,source,target)
    assert match.state=="FINISHED" and match.winner_id is None
    assert match.result_reason==reason


def test_fivefold_is_automatic_and_fifty_move_claim_is_explicit():
    match=game()
    for _ in range(4):
        for source,target in [("g1","f3"),("g8","f6"),("f3","g1"),("f6","g8")]:
            assert move(match,source,target)
    assert match.state=="FINISHED" and match.result_reason=="fivefold repetition"
    match=game();match.board=chess.Board("7k/8/8/8/8/8/8/R6K w - - 100 80")
    assert match.state=="PLAYING"
    assert match.process_action("a","CLAIM_DRAW",{})
    assert match.result_reason=="claimed fifty-move rule"


def test_no_client_clock_result_rating_fields_accepted():
    match=game(timer="10 min")
    for payload in [{"from":"e2","to":"e4","remaining":999999},
                    {"from":"e2","to":"e4","winner_id":"a"},
                    {"from":"e2","to":"e4","rating":99999}]:
        assert not match.process_action("a","MOVE",payload)
    assert not match.process_action("a","RESULT",{"winner_id":"a"})
    assert not match.process_action("a","RATING",{"delta":9999})
    assert not match.process_action("a","CHANGE_OPTIONS",{"timer":"No Timer"})


@pytest.mark.parametrize("difficulty", ["Easy", "Normal", "Hard"])
def test_bots_make_legal_moves_without_corrupting_stack(difficulty):
    match = game(bot=True)
    match.players[1]["bot_difficulty"] = difficulty
    assert not match.rated
    assert move(match, "e2", "e4")
    before = len(match.board.move_stack)
    legal = {m.uci() for m in match.board.legal_moves}
    assert match.process_bot_turn()
    assert len(match.board.move_stack) == before + 1
    assert match.moves[-1]["uci"] in legal
