"""Unranked sequence memory. Secrets persist server-side, never in hidden snapshots."""
import copy
import random
import time
import uuid
from .base import MultiplayerGame

DIFFICULTIES = {
    "Easy": {"count": 6, "columns": 3, "preview": 6, "reset": False},
    "Normal": {"count": 10, "columns": 4, "preview": 4, "reset": False},
    "Hard": {"count": 16, "columns": 4, "preview": 3, "reset": True},
    "Expert": {"count": 20, "columns": 4, "preview": 2, "reset": True},
}


class SequenceFinderGame(MultiplayerGame):
    capacity = 4

    def __init__(self, room_code, host_id):
        super().__init__(room_code, host_id)
        self.options = {"difficulty": "Normal", "timer": "No Timer"}
        self.cards = []
        self.phase = "LOBBY"
        self.deadline = 0
        self.expected = 1
        self.turn_index = 0
        self.round_id = uuid.uuid4().hex
        self.started_at = 0
        self.completed_at = 0
        self.mistakes = {}
        self.streaks = {}
        self.streak = 0
        self.last = None
        self.movement = None
        self.movement_id = 0
        self.moves_left = 0
        self.next_motion = 0
        self.bot_due = 0
        self.bot_memory = {}
        self.last_blank = -1

    def _get_internal_state(self):
        return copy.deepcopy({k: getattr(self, k) for k in (
            "cards", "phase", "deadline", "expected", "turn_index", "round_id",
            "started_at", "completed_at", "mistakes", "streaks", "streak", "last",
            "movement", "movement_id", "moves_left", "next_motion", "bot_due",
            "bot_memory", "last_blank")})

    def _set_internal_state(self, state):
        for k in self._get_internal_state():
            if k in state:
                setattr(self, k, copy.deepcopy(state[k]))

    def add_player(self, player_id, name, is_bot=False, bot_difficulty="Normal"):
        if not any(p["id"] == player_id for p in self.players) and len(self.players) >= self.capacity:
            return False
        return super().add_player(player_id, name, is_bot, bot_difficulty)

    def handle_lobby_action(self, player_id, action, payload):
        if self.state != "LOBBY":
            return False
        if action == "CHANGE_OPTIONS":
            if player_id != self.host_id or set(payload) != {"difficulty"} or payload["difficulty"] not in DIFFICULTIES:
                return False
            self.options["difficulty"] = payload["difficulty"]
            for p in self.players:
                if not p["is_bot"]:
                    p["ready"] = False
            return True
        if action == "ADD_BOT" and len(self.players) >= self.capacity:
            return False
        if action == "START_GAME" and not all(p["ready"] or p["is_bot"] for p in self.players):
            return False
        return super().handle_lobby_action(player_id, action, payload)

    def start_game(self):
        if self.state != "LOBBY" or not 2 <= len(self.players) <= 4:
            return False
        config = DIFFICULTIES[self.options["difficulty"]]
        values = list(range(1, config["count"] + 1))
        random.SystemRandom().shuffle(values)
        self.cards = [{"id": uuid.uuid4().hex, "value": v, "slot": i} for i, v in enumerate(values)]
        self.state = "PLAYING"
        self.phase = "PREVIEW"
        self.deadline = time.time() + config["preview"]
        self.turns = 1
        self.mistakes = {p["id"]: 0 for p in self.players}
        self.streaks = {p["id"]: 0 for p in self.players}
        self._observe_bots()
        return True

    @property
    def current_turn(self):
        return self.players[self.turn_index]["id"] if self.players else None

    def _observe_bots(self):
        # This function is called ONLY at an authorized all-card reveal.
        for p in self.players:
            if p["is_bot"]:
                recall = {"Easy": .35, "Normal": .6, "Hard": .85}[p["bot_difficulty"]]
                self.bot_memory[p["id"]] = {str(c["value"]): c["id"] for c in self.cards if random.random() < recall}

    def _activate(self, now):
        self.phase = "ACTIVE"
        self.deadline = 0
        self.next_motion = now + 5
        self.bot_due = now + 1.2

    def _slide(self, now):
        # One adjacent card slides into an empty slot: no crossing trajectories.
        columns = DIFFICULTIES[self.options["difficulty"]]["columns"]
        slots = ((len(self.cards) + 1 + columns - 1) // columns) * columns
        occupied = {c["slot"] for c in self.cards}
        choices = [(c, blank) for blank in range(slots) if blank not in occupied
                   for c in self.cards if abs(c["slot"] // columns - blank // columns)
                   + abs(c["slot"] % columns - blank % columns) == 1]
        prefer = [(c, b) for c, b in choices if b != self.last_blank]
        card, target = random.choice(prefer or choices)
        old = card["slot"]
        card["slot"] = target
        self.last_blank = old
        self.movement_id += 1
        self.movement = {"id": self.movement_id, "card_id": card["id"], "from": old, "to": target, "started_at": now, "ends_at": now + .65}
        self.phase = "MOVING"
        self.deadline = now + .65
        # Fallible tracking forgets only observed moving identities, not values.
        for p in self.players:
            if p["is_bot"] and random.random() > {"Easy": .4, "Normal": .7, "Hard": .9}[p["bot_difficulty"]]:
                self.bot_memory[p["id"]] = {v: ident for v, ident in self.bot_memory.get(p["id"], {}).items() if ident != card["id"]}

    def tick(self, now=None):
        now = time.time() if now is None else now
        if self.state != "PLAYING":
            return False
        changed = False
        if self.phase == "PREVIEW" and now >= self.deadline:
            self.phase = "COUNTDOWN"
            self.deadline = now + 3
            changed = True
        elif self.phase == "COUNTDOWN" and now >= self.deadline:
            self.started_at = now
            self._activate(now)
            changed = True
        elif self.phase == "REVEAL" and now >= self.deadline:
            if DIFFICULTIES[self.options["difficulty"]]["reset"]:
                self.expected = 1
            self.turn_index = (self.turn_index + 1) % len(self.players)
            self.turns += 1
            self.moves_left = 4 if self.options["difficulty"] in {"Hard", "Expert"} else 0
            if self.moves_left:
                self.moves_left -= 1
                self._slide(now)
            else:
                self._activate(now)
            changed = True
        elif self.phase == "MOVING" and now >= self.deadline:
            if self.moves_left:
                self.moves_left -= 1
                self._slide(now)
            else:
                self._activate(now)
            changed = True
        elif self.phase == "ACTIVE" and self.options["difficulty"] == "Expert" and now >= self.next_motion:
            self._slide(now)
            changed = True
        elif self.phase == "ACTIVE" and now >= self.bot_due:
            p = self.players[self.turn_index]
            if p["is_bot"]:
                ident = self.bot_memory.get(p["id"], {}).get(str(self.expected))
                # Candidates use only publicly visible successful IDs, not hidden values.
                visible = {c["id"] for c in self.cards if c["value"] < self.expected}
                candidates = [c["id"] for c in self.cards if c["id"] not in visible]
                if ident not in candidates:
                    ident = random.choice(candidates)
                changed = self.process_action(p["id"], "TAP_CARD", {"card_id": ident, "sequence": self.action_sequence, "round_id": self.round_id}, now)
        return changed

    def process_action(self, player_id, action, payload, now=None):
        now = time.time() if now is None else now
        if self.state != "PLAYING" or self.phase != "ACTIVE" or player_id != self.current_turn or action != "TAP_CARD":
            return False
        if set(payload) != {"card_id", "sequence", "round_id"} or type(payload["sequence"]) is not int or payload["sequence"] != self.action_sequence or payload["round_id"] != self.round_id:
            return False
        if self.options["difficulty"] == "Expert" and now >= self.next_motion:
            return False
        card = next((c for c in self.cards if c["id"] == payload["card_id"]), None)
        if not card or card["value"] < self.expected:
            return False
        correct = card["value"] == self.expected
        self.last = {"card_id": card["id"], "correct": correct}
        self.action_sequence += 1
        if correct:
            self.expected += 1
            self.streak += 1
            self.streaks[player_id] = max(self.streaks[player_id], self.streak)
            self.bot_due = now + 1.2
            if self.expected > len(self.cards):
                self.state = "FINISHED"
                self.phase = "COMPLETE"
                self.winner_id = player_id
                self.completed_at = now
                self.note(f"{self.player_name(player_id)} completed the sequence.")
        else:
            self.mistakes[player_id] += 1
            self.streak = 0
            self.phase = "REVEAL"
            self.deadline = now + 2.5
            self._observe_bots()
            self.note(f"{self.player_name(player_id)} missed. Memorize, then the turn passes.")
        return True

    def process_bot_turn(self):
        # Timed tick handles memory players; never run an invisible instant bot loop.
        return False

    def get_public_state(self, for_player_id=None):
        state = copy.deepcopy(super().get_public_state(for_player_id))
        reveal = self.phase in {"PREVIEW", "REVEAL", "COMPLETE"}
        state.update(current_turn=self.current_turn, round_id=self.round_id, phase=self.phase,
                     deadline=self.deadline, server_now=time.time(), expected=self.expected,
                     cards=[{"id": c["id"], "slot": c["slot"],
                             **({"value": c["value"]} if reveal or c["value"] < self.expected else {})} for c in self.cards],
                     columns=DIFFICULTIES[self.options["difficulty"]]["columns"],
                     slots=((len(self.cards) + 1 + DIFFICULTIES[self.options["difficulty"]]["columns"] - 1)
                            // DIFFICULTIES[self.options["difficulty"]]["columns"]) * DIFFICULTIES[self.options["difficulty"]]["columns"],
                     last=copy.deepcopy(self.last), movement=copy.deepcopy(self.movement),
                     mistakes=copy.deepcopy(self.mistakes), longest_streak=copy.deepcopy(self.streaks),
                     started_at=self.started_at, duration=max(0, (self.completed_at or time.time()) - self.started_at) if self.started_at else 0,
                     rated=False)
        return state
