"""Authoritative two-seat Chess rules; transport/persistence never trust client FEN."""
import secrets
import time
import uuid

import chess

from .base import MultiplayerGame
from .chess_search import choose_move


class ChessGame(MultiplayerGame):
    CLOCKS = {"No Timer": None, "5 min": 300, "10 min": 600,
              "30 min": 1800, "60 min": 3600}

    def __init__(self, room_code, host_id):
        super().__init__(room_code, host_id)
        self.options = {"timer": "No Timer", "host_color": "Random"}
        self.board = chess.Board()
        self.colors = {}
        self.remaining = {}
        self.clock_stamp = None
        self.moves = []
        self.draw_offer = None
        self.result_reason = None
        self.match_token = uuid.uuid4().hex
        self.rated = False
        self.rating_record = None

    def add_player(self, player_id, name, is_bot=False, bot_difficulty="Normal"):
        if len(self.players) >= 2 and not any(p["id"] == player_id for p in self.players):
            return False
        return super().add_player(player_id, name, is_bot, bot_difficulty)

    def handle_lobby_action(self, player_id, action, payload):
        if action == "CHANGE_OPTIONS":
            if self.state != "LOBBY" or player_id != self.host_id or not payload:
                return False
            if set(payload) - {"timer", "host_color"}:
                return False
            if "timer" in payload and (not isinstance(payload["timer"], str) or payload["timer"] not in self.CLOCKS):
                return False
            if "host_color" in payload and (not isinstance(payload["host_color"], str) or payload["host_color"] not in {"White", "Black", "Random"}):
                return False
            self.options.update(payload)
            self.action_sequence += 1
            return True
        if action == "ADD_BOT" and len(self.players) >= 2:
            return False
        return super().handle_lobby_action(player_id, action, payload)

    def start_game(self):
        if self.state != "LOBBY" or len(self.players) != 2:
            return False
        host_white = self.options["host_color"] == "White"
        if self.options["host_color"] == "Random":
            host_white = secrets.choice([True, False])
        other = next(p["id"] for p in self.players if p["id"] != self.host_id)
        self.colors = {self.host_id: "white" if host_white else "black",
                       other: "black" if host_white else "white"}
        self.remaining = {p["id"]: self.CLOCKS[self.options["timer"]] for p in self.players}
        self.clock_stamp = time.time()
        self.rated = not any(p["is_bot"] for p in self.players)
        self.state = "PLAYING"
        return True

    @property
    def current_turn(self):
        color = "white" if self.board.turn else "black"
        return next((pid for pid, side in self.colors.items() if side == color), None)

    def clock_values(self, now=None):
        values = dict(self.remaining)
        active = self.current_turn
        if self.state == "PLAYING" and values.get(active) is not None:
            elapsed = max(0, (time.time() if now is None else now) - self.clock_stamp)
            values[active] = max(0, values[active] - elapsed)
        return values

    def _finish(self, reason, winner=None):
        self.remaining = self.clock_values()
        self.state, self.result_reason, self.winner_id = "FINISHED", reason, winner
        self.draw_offer = None
        self.note(f"Chess finished: {reason}.")

    def tick(self, now=None):
        now = time.time() if now is None else now
        active = self.current_turn
        if self.state != "PLAYING" or self.remaining.get(active) is None:
            return False
        if self.clock_values(now)[active] > 0:
            return False
        self.remaining = self.clock_values(now)
        opponent_color = not self.board.turn
        opponent = next(pid for pid in self.colors if pid != active)
        self._finish("timeout draw" if self.board.has_insufficient_material(opponent_color)
                     else "timeout", None if self.board.has_insufficient_material(opponent_color) else opponent)
        return True

    def process_action(self, player_id, action, payload):
        if self.state != "PLAYING" or player_id not in self.colors:
            return False
        if self.tick():
            return True
        if action == "RESIGN" and not payload:
            self._finish("resignation", next(pid for pid in self.colors if pid != player_id))
            return True
        if action == "OFFER_DRAW" and not payload and self.draw_offer != player_id:
            self.draw_offer = player_id
            return True
        if action == "ACCEPT_DRAW" and not payload and self.draw_offer and self.draw_offer != player_id:
            self._finish("agreement")
            return True
        if action == "DECLINE_DRAW" and not payload and self.draw_offer and self.draw_offer != player_id:
            self.draw_offer = None
            return True
        if player_id != self.current_turn:
            return False
        if action == "CLAIM_DRAW" and not payload and self.board.can_claim_draw():
            self._finish("claimed repetition" if self.board.can_claim_threefold_repetition() else "claimed fifty-move rule")
            return True
        if action != "MOVE" or set(payload) - {"from", "to", "promotion"}:
            return False
        try:
            source, target = payload["from"], payload["to"]
            promotion = payload.get("promotion", "")
            if not all(isinstance(v, str) for v in (source, target, promotion)):
                return False
            if len(source) != 2 or len(target) != 2 or promotion not in {"", "q", "r", "b", "n"}:
                return False
            move = chess.Move.from_uci(source + target + promotion)
        except (KeyError, ValueError):
            return False
        if move not in self.board.legal_moves:
            return False
        return self._play(move)

    def _play(self, move):
        now = time.time()
        if self.tick(now):
            return True
        event = {"uci": move.uci(), "san": self.board.san(move),
                 "from": chess.square_name(move.from_square), "to": chess.square_name(move.to_square),
                 "piece": self.board.piece_at(move.from_square).symbol(),
                 "capture": self.board.is_capture(move), "castling": self.board.is_castling(move),
                 "en_passant": self.board.is_en_passant(move), "promotion": move.promotion}
        captured_square = move.to_square
        if event["en_passant"]:
            captured_square += -8 if self.board.turn else 8
        captured = self.board.piece_at(captured_square)
        event.update(captured_piece=captured.symbol() if captured else None,
                     captured_square=chess.square_name(captured_square) if captured else None)
        self.remaining = self.clock_values(now)
        self.clock_stamp = now
        self.board.push(move)
        self.moves.append(event)
        self.turns += 1
        self.draw_offer = None
        self.note(event["san"])
        outcome = self.board.outcome()
        if outcome:
            winner = None if outcome.winner is None else next(
                pid for pid, color in self.colors.items()
                if color == ("white" if outcome.winner else "black"))
            self._finish(outcome.termination.name.lower().replace("_", " "), winner)
        return True

    def process_bot_turn(self):
        bot = next((p for p in self.players if p["id"] == self.current_turn and p["is_bot"]), None)
        if self.state != "PLAYING" or not bot:
            return False
        if self.tick():
            return True
        best_move = choose_move(self.board, bot["bot_difficulty"])
        return self._play(best_move) if best_move else False

    def _get_internal_state(self):
        return {"root_fen": self.board.root().fen(), "stack": [m.uci() for m in self.board.move_stack],
                **{key: getattr(self, key) for key in ("colors", "remaining", "clock_stamp", "moves",
                   "draw_offer", "result_reason", "match_token", "rated", "rating_record")}}

    def _set_internal_state(self, state):
        self.board = chess.Board(state.get("root_fen", chess.STARTING_FEN))
        for uci in state.get("stack", []):
            self.board.push_uci(uci)
        for key in ("colors", "remaining", "clock_stamp", "moves", "draw_offer", "result_reason",
                    "match_token", "rated", "rating_record"):
            if key in state:
                setattr(self, key, state[key])

    def get_public_state(self, for_player_id=None):
        return {**super().get_public_state(for_player_id), "fen": self.board.fen(),
                "root_fen": self.board.root().fen(),
                "current_turn": self.current_turn, "colors": self.colors,
                "clocks": self.clock_values(), "server_now": time.time(), "moves": self.moves,
                "check": self.board.is_check(), "draw_offer": self.draw_offer,
                "can_claim_draw": self.state == "PLAYING" and self.board.can_claim_draw(),
                "legal_moves": [move.uci() for move in self.board.legal_moves] if self.state == "PLAYING" else [],
                "result_reason": self.result_reason, "rated": self.rated,
                "rating_record": self.rating_record}
