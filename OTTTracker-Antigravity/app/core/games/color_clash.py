"""Server-authoritative colour matching; hidden hands never leave their owner's state."""
import random
from collections import Counter
from app.core.games.base import MultiplayerGame

COLORS = ["Red", "Blue", "Green", "Yellow"]
VALUES = [str(n) for n in range(10)] + ["Skip", "Reverse", "Draw Two"]
WILDS = ["Wild", "Wild Draw Four"]

def generate_deck():
    cards = [{"color": color, "value": value} for color in COLORS for value in VALUES for _ in range(1 if value == "0" else 2)]
    cards += [{"color": "Wild", "value": value} for value in WILDS for _ in range(4)]
    random.shuffle(cards)
    return cards

class ColorClashGame(MultiplayerGame):
    def __init__(self, room_code, host_id):
        super().__init__(room_code, host_id)
        self.deck = generate_deck()
        self.discard_pile = []
        self.hands = {}
        self.turn_index = 0
        self.direction = 1
        self.current_color = None
        self.last_card_pending = None
        self.challenge_state = None
        self.pending_penalty = None
        self.draw_count = 0

    def _get_internal_state(self):
        return {key: getattr(self, key) for key in ("deck", "discard_pile", "hands", "turn_index", "direction", "current_color", "last_card_pending", "challenge_state", "pending_penalty", "draw_count")}

    def _set_internal_state(self, state):
        for key, value in state.items():
            if key in self._get_internal_state():
                setattr(self, key, value)

    def start_game(self):
        if len(self.players) < 2:
            return False
        self.state = "PLAYING"
        for p in self.players:
            self.hands[p["id"]] = [self.deck.pop() for _ in range(7)]
        index = next(i for i,c in enumerate(self.deck) if c["value"].isdigit())
        card = self.deck.pop(index)
        self.discard_pile = [card]
        self.current_color = card["color"]
        return True

    def _draw(self, player_id, amount):
        for _ in range(amount):
            if not self.deck:
                self.deck = self.discard_pile[:-1]
                self.discard_pile = self.discard_pile[-1:]
                random.shuffle(self.deck)
            if self.deck:
                self.hands[player_id].append(self.deck.pop())
                self.draw_count += 1
        if self.last_card_pending and self.last_card_pending["player_id"] == player_id:
            self.last_card_pending = None

    def _next_turn(self, steps=1):
        self.turn_index = (self.turn_index + self.direction * steps) % len(self.players)
        self.turns += 1
        if self.turns >= 200:
            self.winner_id = min(self.players, key=lambda p: len(self.hands[p["id"]]))["id"]
            self.state = "FINISHED"
            self.note("200-turn limit: the smallest hand wins.")

    def _check_winner(self):
        if self.challenge_state or self.pending_penalty:
            return
        for p in self.players:
            if not self.hands[p["id"]]:
                self.winner_id = p["id"]
                self.state = "FINISHED"
                self.note(f"{p['name']} emptied their hand.")

    def playable(self, card):
        return card["color"] == "Wild" or card["color"] == self.current_color or card["value"] == self.discard_pile[-1]["value"]

    def _effect(self, card, player_id, payload):
        value = card["value"]
        if value == "Reverse":
            self.direction *= -1
            self._next_turn(2 if len(self.players) == 2 else 1)
        elif value == "Skip":
            self._next_turn(2)
        elif value == "Draw Two":
            self._next_turn()
            self._draw(self.players[self.turn_index]["id"], 2)
            self._next_turn()
        elif value == "Wild Draw Four":
            self._next_turn()
            self.challenge_state = {"target_player": player_id, "challenger_player": self.players[self.turn_index]["id"], "illegal": payload["_illegal"]}
        else:
            self._next_turn()

    def process_action(self, player_id, action, payload):
        if self.state != "PLAYING" or player_id not in self.hands:
            return False
        if action in {"CALL_LAST_CARD", "CATCH_LAST_CARD"} and self.last_card_pending:
            target = self.last_card_pending["player_id"]
            if (action == "CALL_LAST_CARD" and target == player_id) or (action == "CATCH_LAST_CARD" and target != player_id):
                if action == "CATCH_LAST_CARD":
                    self._draw(target, 2)
                    self.note(f"{self.player_name(target)} missed the last-card call: +2.")
                else:
                    self.note(f"{self.player_name(target)} called last card.")
                self.last_card_pending = None
                return True
            return False
        if self.challenge_state:
            challenge = self.challenge_state
            if challenge["challenger_player"] != player_id or action not in {"ACCEPT_WDF", "CHALLENGE_WDF"}:
                return False
            illegal = challenge["illegal"]
            if action == "CHALLENGE_WDF" and illegal:
                self._draw(challenge["target_player"], 4)
                self.note("Challenge successful. The previous player draws four.")
            else:
                self._draw(player_id, 6 if action == "CHALLENGE_WDF" else 4)
                self._next_turn()
                self.note("Challenge failed: +6." if action == "CHALLENGE_WDF" else "Draw four accepted; turn skipped.")
            self.challenge_state = None
            self._check_winner()
            return True
        if self.pending_penalty or self.players[self.turn_index]["id"] != player_id:
            return False
        if action == "DRAW":
            self._draw(player_id, 1)
            self.note(f"{self.player_name(player_id)} drew a card.")
            self._next_turn()
            return True
        if action != "PLAY_CARD":
            return False
        index = payload.get("card_index")
        if type(index) is not int or not 0 <= index < len(self.hands[player_id]):
            return False
        card = self.hands[player_id][index]
        color = payload.get("declared_color")
        if not self.playable(card) or (card["color"] == "Wild" and color not in COLORS):
            return False
        illegal = any(c["color"] == self.current_color for c in self.hands[player_id])
        self.hands[player_id].pop(index)
        self.discard_pile.append(card)
        self.current_color = color if card["color"] == "Wild" else card["color"]
        if len(self.hands[player_id]) == 1:
            self.last_card_pending = {"player_id": player_id}
        self.note(f"{self.player_name(player_id)} played {card['color']} {card['value']}.")
        self._effect(card, player_id, {**payload, "_illegal": illegal})
        self._check_winner()
        return True

    def process_bot_turn(self):
        if self.state != "PLAYING":
            return False
        if self.last_card_pending:
            target = self.last_card_pending["player_id"]
            if next(p for p in self.players if p["id"] == target)["is_bot"]:
                return self.process_action(target, "CALL_LAST_CARD", {})
        if self.challenge_state:
            pid = self.challenge_state["challenger_player"]
            p = next(p for p in self.players if p["id"] == pid)
            return self.process_action(pid, "ACCEPT_WDF", {}) if p["is_bot"] else False
        p = self.players[self.turn_index]
        if not p["is_bot"]:
            return False
        hand = self.hands[p["id"]]
        choices = [(i,c) for i,c in enumerate(hand) if self.playable(c)]
        counts = Counter(c["color"] for c in hand if c["color"] != "Wild")
        if choices:
            if p["bot_difficulty"] == "Easy":
                i, card = random.choice(choices)
            else:
                next_pid=self.players[(self.turn_index+self.direction)%len(self.players)]["id"]
                danger=len(self.hands[next_pid])<=2
                attacks={"Skip","Draw Two","Wild Draw Four","Reverse Draw Two","Reverse Skip","Wild Power Reverse"}
                if len(self.players)==2:
                    attacks.add("Reverse")
                def score(item):
                    c=item[1]
                    if p["bot_difficulty"]!="Hard":
                        return (c["color"]!="Wild",counts[c["color"]],0)
                    legal_four=c["value"]!="Wild Draw Four" or not any(h["color"]==self.current_color for h in hand)
                    tactical=5 if danger and c["value"] in attacks and legal_four else 0
                    return (tactical, c["color"]!="Wild", counts[c["color"]]+int(not c["value"].isdigit()))
                i, card = max(choices, key=score)
            color = max(COLORS, key=lambda c: counts[c])
            target=min((x["id"] for x in self.players if x["id"]!=p["id"]),key=lambda pid:len(self.hands[pid])) if p["bot_difficulty"]=="Hard" else next(x["id"] for x in self.players if x["id"]!=p["id"])
            return self.process_action(p["id"], "PLAY_CARD", {"card_index": i, "declared_color": color, "target_id": target})
        return self.process_action(p["id"], "DRAW", {})

    def get_public_state(self, for_player_id=None):
        state = super().get_public_state(for_player_id)
        state.update(top_card=self.discard_pile[-1] if self.discard_pile else None, current_color=self.current_color, current_turn=self.players[self.turn_index]["id"] if self.players else None, direction=self.direction, hand_sizes={pid:len(h) for pid,h in self.hands.items()}, last_card_pending=self.last_card_pending, challenge_state={"challenger_player": self.challenge_state["challenger_player"]} if self.challenge_state else None, pending_penalty=self.pending_penalty, deck_count=len(self.deck), turn_limit=200)
        if for_player_id in self.hands:
            state["hand"] = self.hands[for_player_id]
            state["playable_indices"] = [i for i,c in enumerate(self.hands[for_player_id]) if self.playable(c)] if self.state == "PLAYING" and not self.challenge_state and not self.pending_penalty and state["current_turn"] == for_player_id else []
        return state
