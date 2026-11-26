"""Card-to-board strategy with unique sequences in all four directions."""
import random
from app.core.games.base import MultiplayerGame
SUITS = ["Hearts", "Diamonds", "Clubs", "Spades"]
VALUES = ["2","3","4","5","6","7","8","9","10","Q","K","A"]

def generate_five_lines_deck():
    deck = [{"suit":s, "value":v, "special":None} for _ in range(2) for s in SUITS for v in VALUES]
    deck += [{"suit":s, "value":"J", "special":"two-eyed" if s in ["Hearts","Diamonds"] else "one-eyed"} for _ in range(2) for s in SUITS]
    random.shuffle(deck)
    return deck

class FiveLinesGame(MultiplayerGame):
    def __init__(self, room_code, host_id):
        super().__init__(room_code, host_id)
        self.deck = generate_five_lines_deck()
        self.discard_pile = []
        cards = [{"suit":s,"value":v,"special":None} for _ in range(2) for s in SUITS for v in VALUES]
        self.board = []
        index = 0
        for y in range(10):
            row = []
            for x in range(10):
                if (x,y) in [(0,0),(9,0),(0,9),(9,9)]:
                    row.append("FREE")
                else:
                    row.append({"card":cards[index], "chip":None, "protected":False})
                    index += 1
            self.board.append(row)
        self.hands, self.teams = {}, {}
        self.turn_index = 0
        self.sequences = {"0":0, "1":0, "2":0}
        self.sequence_paths = []
        self.exchanged = False

    def _get_internal_state(self):
        return {k:getattr(self,k) for k in ("deck","discard_pile","board","hands","teams","turn_index","sequences","sequence_paths","exchanged")}

    def _set_internal_state(self, state):
        for k,v in state.items():
            if k in self._get_internal_state():
                setattr(self,k,v)

    def start_game(self):
        pc = len(self.players)
        if pc not in [2,3,4,6]:
            return False
        self.state = "PLAYING"
        for i,p in enumerate(self.players):
            self.teams[p["id"]] = str(i % (3 if pc % 3 == 0 else 2))
            self.hands[p["id"]] = [self.deck.pop() for _ in range(7 if pc==2 else 6 if pc < 6 else 5)]
        return True

    def legal_cells(self, player_id, card):
        cells = []
        team = self.teams[player_id]
        for y,row in enumerate(self.board):
            for x,c in enumerate(row):
                if c == "FREE":
                    continue
                if card["special"] == "two-eyed":
                    valid = c["chip"] is None
                elif card["special"] == "one-eyed":
                    valid = c["chip"] is not None and c["chip"] != team and not c["protected"]
                else:
                    valid = c["chip"] is None and c["card"]["suit"] == card["suit"] and c["card"]["value"] == card["value"]
                if valid:
                    cells.append([x,y])
        return cells

    def _check_sequences(self, team):
        for y in range(10):
            for x in range(10):
                for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
                    coords = [[x+dx*i,y+dy*i] for i in range(5)]
                    if any(not 0<=a<10 or not 0<=b<10 for a,b in coords):
                        continue
                    cells = [self.board[b][a] for a,b in coords]
                    if not all(c == "FREE" or c["chip"] == team for c in cells):
                        continue
                    # A new sequence may share at most one non-free chip with an existing one.
                    points = {tuple(p) for p in coords if self.board[p[1]][p[0]] != "FREE"}
                    if any(len(points & {tuple(p) for p in path["cells"] if self.board[p[1]][p[0]] != "FREE"}) > 1 for path in self.sequence_paths if path["team"] == team):
                        continue
                    self.sequence_paths.append({"team":team,"cells":coords})
                    self.sequences[team] += 1
                    for c in cells:
                        if c != "FREE":
                            c["protected"] = True
                    self.note(f"Team {int(team)+1} completed a sequence.")

    def _draw(self, pid):
        if not self.deck:
            self.deck, self.discard_pile = self.discard_pile, []
            random.shuffle(self.deck)
        if self.deck:
            self.hands[pid].append(self.deck.pop())

    def process_action(self, player_id, action, payload):
        if self.state != "PLAYING" or self.players[self.turn_index]["id"] != player_id:
            return False
        hand = self.hands[player_id]
        if action == "PASS":
            if any(self.legal_cells(player_id,c) for c in hand):
                return False
        else:
            i = payload.get("card_index")
            if type(i) is not int or not 0 <= i < len(hand):
                return False
            card = hand[i]
            if action == "DEAD_CARD_EXCHANGE":
                if self.exchanged or card["special"] or self.legal_cells(player_id,card):
                    return False
                self.discard_pile.append(hand.pop(i))
                self._draw(player_id)
                self.exchanged = True
                self.note(f"{self.player_name(player_id)} exchanged a blocked card.")
                return True
            x,y = payload.get("x"), payload.get("y")
            if action != "PLAY_CARD" or type(x) is not int or type(y) is not int or [x,y] not in self.legal_cells(player_id,card):
                return False
            cell = self.board[y][x]
            cell["chip"] = None if card["special"] == "one-eyed" else self.teams[player_id]
            self.discard_pile.append(hand.pop(i))
            self._draw(player_id)
            self.note(f"{self.player_name(player_id)} played {card['value']} of {card['suit']}.")
            self._check_sequences(self.teams[player_id])
            required = 1 if len(set(self.teams.values())) == 3 else 2
            if self.sequences[self.teams[player_id]] >= required:
                self.state, self.winner_id = "FINISHED", player_id
        self.turn_index = (self.turn_index + 1) % len(self.players)
        self.turns += 1
        self.exchanged = False
        if self.turns >= 200 and self.state != "FINISHED":
            self.winner_id = max(self.players, key=lambda p: (self.sequences[self.teams[p["id"]]], sum(c != "FREE" and c["chip"] == self.teams[p["id"]] for r in self.board for c in r)))["id"]
            self.state = "FINISHED"
            self.note("200-turn limit: sequences, then chips, decide the winner.")
        return True

    def _move_value(self, team, x, y, defensive=True):
        score = 0
        for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
            for offset in range(5):
                coords = [(x+dx*(i-offset), y+dy*(i-offset)) for i in range(5)]
                if any(not 0<=a<10 or not 0<=b<10 for a,b in coords):
                    continue
                chips = ["FREE" if self.board[b][a] == "FREE" else self.board[b][a]["chip"] for a,b in coords if (a,b)!=(x,y)]
                own = sum(c in {team,"FREE"} for c in chips)
                other = [c for c in chips if c is not None and c not in {team,"FREE"}]
                if not other:
                    score += 10**own
                if defensive and len(other) >= 3 and len(set(other)) == 1 and not any(c==team for c in chips):
                    score += 2*10**(len(other)+chips.count("FREE"))
        return score

    def _candidate_value(self, player, move):
        i,x,y=move
        card=self.hands[player["id"]][i]
        if card["special"]=="one-eyed":
            # Removal is defensive: evaluate the opponent's line, not our own placement.
            return self._move_value(self.board[y][x]["chip"],x,y,False)
        return self._move_value(self.teams[player["id"]],x,y,player["bot_difficulty"]=="Hard")

    def process_bot_turn(self):
        if self.state != "PLAYING":
            return False
        p = self.players[self.turn_index]
        if not p["is_bot"]:
            return False
        moves = [(i,x,y) for i,c in enumerate(self.hands[p["id"]]) for x,y in self.legal_cells(p["id"],c)]
        if moves:
            if p["bot_difficulty"] == "Easy":
                i,x,y = random.choice(moves)
            else:
                i,x,y = max(moves, key=lambda m:(self._candidate_value(p,m), not self.hands[p["id"]][m[0]]["special"]))
            return self.process_action(p["id"],"PLAY_CARD",{"card_index":i,"x":x,"y":y})
        if not self.exchanged:
            index=next((i for i,c in enumerate(self.hands[p["id"]]) if not c["special"] and not self.legal_cells(p["id"],c)),None)
            if index is not None:
                return self.process_action(p["id"],"DEAD_CARD_EXCHANGE",{"card_index":index})
        return self.process_action(p["id"],"PASS",{})

    def get_public_state(self, for_player_id=None):
        state = super().get_public_state(for_player_id)
        state.update(board=self.board, teams=self.teams, sequences=self.sequences, sequence_paths=self.sequence_paths, current_turn=self.players[self.turn_index]["id"] if self.players else None, hand_sizes={pid:len(h) for pid,h in self.hands.items()}, required_sequences=1 if len(set(self.teams.values())) == 3 else 2)
        if for_player_id in self.hands:
            state["hand"] = self.hands[for_player_id]
            state["legal_moves"] = [self.legal_cells(for_player_id,c) for c in state["hand"]]
            state["can_exchange"] = not self.exchanged
        return state
