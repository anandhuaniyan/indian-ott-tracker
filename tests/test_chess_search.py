import chess
import pytest
from app.core.games.chess_search import choose_move, evaluate


@pytest.mark.parametrize("level", ["Easy", "Normal", "Hard"])
def test_search_legal_and_board_unchanged(level):
    board=chess.Board()
    board.push_uci("e2e4")
    original=board.fen(),list(board.move_stack)
    assert choose_move(board,level,time_limit=1) in board.legal_moves
    assert (board.fen(),list(board.move_stack))==original


def test_mate_in_one_preferred():
    board=chess.Board("7k/8/5KQ1/8/8/8/8/8 w - - 0 1")
    move=choose_move(board,"Hard",time_limit=2)
    board.push(move)
    assert board.is_checkmate()


def test_bounded_search_falls_back_legally():
    board=chess.Board()
    assert choose_move(board,"Hard",node_limit=0,time_limit=0) in board.legal_moves
    assert board.fen()==chess.STARTING_FEN


def test_terminal_has_no_move():
    assert choose_move(chess.Board("7k/6Q1/5K2/8/8/8/8/8 b - - 0 1")) is None


def test_development_preferred_and_evaluation_symmetric():
    board=chess.Board()
    assert evaluate(board)==0
    before=evaluate(board)
    board.push_uci("g1f3")
    assert -evaluate(board)>before
