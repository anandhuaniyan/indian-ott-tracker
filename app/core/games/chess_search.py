"""Bounded, deterministic casual chess search. Never mutates the caller's board.

Not an Elo-rated engine: budgets bound synchronous room-loop work, and only
completed iterative-deepening passes replace the previous best move.
"""
import time
import chess

VALUES = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 335,
          chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 0}
LIMITS = {"Easy": (1, 500, .06), "Normal": (2, 2400, .16), "Hard": (4, 6500, .32)}


def evaluate(board):
    """Centipawn estimate from side-to-move: material plus development/structure."""
    total = 0
    endgame = sum(VALUES[p.piece_type] for p in board.piece_map().values()
                  if p.piece_type != chess.PAWN) < 2600
    for color in (chess.WHITE, chess.BLACK):
        score = 0
        pawns = board.pieces(chess.PAWN, color)
        files = [sum(chess.square_file(s) == f for s in pawns) for f in range(8)]
        for square, piece in board.piece_map().items():
            if piece.color != color:
                continue
            file, rank = chess.square_file(square), chess.square_rank(square)
            advance = rank if color else 7 - rank
            center = 7 - abs(2 * file - 7) / 2 - abs(2 * rank - 7) / 2
            bonus = 0
            if piece.piece_type == chess.PAWN:
                bonus = advance * (10 if endgame else 5) + center * 2
                if files[file] > 1:
                    bonus -= 14
                if not any(files[f] for f in (file - 1, file + 1) if 0 <= f < 8):
                    bonus -= 12
            elif piece.piece_type in (chess.KNIGHT, chess.BISHOP):
                bonus = center * 10 + (10 if advance > 0 else -12)
            elif piece.piece_type == chess.ROOK:
                bonus = (18 if not files[file] else 0) + (20 if advance == 6 else 0)
            elif piece.piece_type == chess.KING:
                bonus = center * 12 if endgame else (-center * 6 + (25 if file in (1, 2, 6) and advance == 0 else 0))
            score += VALUES[piece.piece_type] + bonus
        if len(board.pieces(chess.BISHOP, color)) >= 2:
            score += 28
        total += score if color else -score
    return round(total if board.turn else -total)


class _BudgetExpired(Exception):
    pass


def choose_move(source, difficulty="Normal", *, node_limit=None, time_limit=None):
    board = source.copy(stack=True)
    depth_limit, nodes, seconds = LIMITS.get(difficulty, LIMITS["Normal"])
    nodes = nodes if node_limit is None else node_limit
    deadline = time.monotonic() + (seconds if time_limit is None else time_limit)
    visited = 0

    def spend():
        nonlocal visited
        visited += 1
        if visited > nodes or time.monotonic() >= deadline:
            raise _BudgetExpired

    def ordered():
        def priority(move):
            victim = board.piece_at(move.to_square)
            attacker = board.piece_at(move.from_square)
            capture = (VALUES[victim.piece_type] if victim else 100 if board.is_en_passant(move) else 0)
            return (-(capture * 10 - (VALUES[attacker.piece_type] if capture else 0)
                      + (VALUES.get(move.promotion, 0)) + (40 if board.gives_check(move) else 0)), move.uci())
        return sorted(board.legal_moves, key=priority)

    def search(depth, alpha, beta, ply, quiet=2):
        spend()
        if board.is_checkmate():
            return -100000 + ply
        if board.is_game_over():
            return 0
        if depth <= 0:
            stand = evaluate(board)
            if quiet <= 0:
                return stand
            if not board.is_check():
                if stand >= beta:
                    return stand
                alpha = max(alpha, stand)
            options = [m for m in ordered() if board.is_check() or board.is_capture(m) or m.promotion]
            best = -100001 if board.is_check() else stand
        else:
            options, best = ordered(), -100001
        for move in options:
            board.push(move)
            try:
                value = -search(depth - 1, -beta, -alpha, ply + 1, quiet - 1 if depth <= 0 else quiet)
            finally:
                board.pop()
            best, alpha = max(best, value), max(alpha, value)
            if alpha >= beta:
                break
        return best

    options = ordered()
    if not options:
        return None
    best = options[0]
    for depth in range(1, depth_limit + 1):
        candidate_best, value_best, alpha = best, -100001, -100001
        try:
            for move in sorted(options, key=lambda m: m != best):
                board.push(move)
                try:
                    value = -search(depth - 1, -100001, -alpha, 1)
                finally:
                    board.pop()
                if value > value_best:
                    candidate_best, value_best = move, value
                alpha = max(alpha, value)
        except _BudgetExpired:
            break
        best = candidate_best
    return best
