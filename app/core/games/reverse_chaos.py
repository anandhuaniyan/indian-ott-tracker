"""Colour matching with explicit, resolvable counter windows and hand swaps."""
import random
from app.core.games.color_clash import ColorClashGame, COLORS

class ReverseChaosGame(ColorClashGame):
    def __init__(self, room_code, host_id):
        super().__init__(room_code, host_id)
        for color in COLORS:
            self.deck += [{"color": color, "value": value} for value in ["Reverse Draw Two", "Reverse Skip", "Shield", "Mirror"]]
        self.deck += [{"color":"Wild", "value": value} for value in ["Swap Hands", "Wild Power Reverse", "NO-U"] for _ in range(4)]
        random.shuffle(self.deck)

    def _effect(self, card, player_id, payload):
        value = card["value"]
        if value == "Reverse Draw Two":
            self.direction *= -1
            self._next_turn()
            self.pending_penalty = {"amount":2, "target":self.players[self.turn_index]["id"], "source":player_id}
        elif value == "Reverse Skip":
            self.direction *= -1
            self._next_turn(2)
        elif value == "Wild Power Reverse":
            self.direction *= -1
            self.note("Power reverse: play again.")
        elif value == "Swap Hands":
            target = payload.get("target_id")
            self.hands[player_id], self.hands[target] = self.hands[target], self.hands[player_id]
            self.last_card_pending = None
            for pid in [player_id, target]:
                if len(self.hands[pid]) == 1:
                    self.last_card_pending = {"player_id": pid}
            self.note(f"{self.player_name(player_id)} swapped hands with {self.player_name(target)}.")
            self._next_turn()
        else:
            super()._effect(card, player_id, payload)

    def process_action(self, player_id, action, payload):
        if self.state != "PLAYING" or player_id not in self.hands:
            return False
        penalty = self.pending_penalty
        if penalty:
            if player_id != penalty["target"]:
                return False
            if action == "ACCEPT_PENALTY":
                self._draw(player_id, penalty["amount"])
                self.pending_penalty = None
                self.note(f"{self.player_name(player_id)} accepted +{penalty['amount']}.")
                self._next_turn()
                self._check_winner()
                return True
            counter = {"PLAY_NO_U":"NO-U", "PLAY_SHIELD":"Shield", "PLAY_MIRROR":"Mirror"}.get(action)
            index = next((i for i,c in enumerate(self.hands[player_id]) if c["value"] == counter), None)
            if index is None:
                return False
            card = self.hands[player_id][index]
            if card["color"] == "Wild" and payload.get("declared_color") not in COLORS:
                return False
            self.hands[player_id].pop(index)
            self.discard_pile.append(card)
            self.current_color = payload.get("declared_color") if card["color"] == "Wild" else card["color"]
            if counter == "Shield":
                self.pending_penalty = None
                self.note(f"{self.player_name(player_id)} blocked the penalty.")
                self._next_turn()
            else:
                self.direction *= -1
                self.pending_penalty = {**penalty, "target":penalty["source"], "source":player_id}
                self.turn_index = next(i for i,p in enumerate(self.players) if p["id"] == penalty["source"])
                self.note(f"{self.player_name(player_id)} reflected the penalty.")
            if len(self.hands[player_id]) == 1:
                self.last_card_pending = {"player_id": player_id}
            self._check_winner()
            return True
        if action == "PLAY_CARD":
            i = payload.get("card_index")
            if type(i) is int and 0 <= i < len(self.hands[player_id]) and self.hands[player_id][i]["value"] == "Swap Hands":
                if payload.get("target_id") == player_id or payload.get("target_id") not in self.hands:
                    return False
        return super().process_action(player_id, action, payload)

    def process_bot_turn(self):
        if self.pending_penalty:
            pid = self.pending_penalty["target"]
            if not next(p for p in self.players if p["id"] == pid)["is_bot"]:
                return False
            for value, action in [("Mirror","PLAY_MIRROR"), ("NO-U","PLAY_NO_U"), ("Shield","PLAY_SHIELD")]:
                if any(c["value"] == value for c in self.hands[pid]):
                    return self.process_action(pid, action, {"declared_color": random.choice(COLORS)})
            return self.process_action(pid, "ACCEPT_PENALTY", {})
        return super().process_bot_turn()
