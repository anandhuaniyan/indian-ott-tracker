import json

PROPERTY_EMPIRE = """
import random
from typing import Any, Dict, List, Optional
from app.core.games.base import MultiplayerGame

BOARD = [
    {"name": "Start", "type": "go"},
    {"name": "Slums", "type": "property", "color": "brown", "price": 60, "rent": [2, 10, 30, 90, 160, 250]},
    {"name": "Community", "type": "event"},
    {"name": "Alley", "type": "property", "color": "brown", "price": 60, "rent": [4, 20, 60, 180, 320, 450]},
    {"name": "Income Tax", "type": "tax", "amount": 200},
    {"name": "Station A", "type": "transport", "price": 200},
    {"name": "Uptown", "type": "property", "color": "blue", "price": 100, "rent": [6, 30, 90, 270, 400, 550]},
    {"name": "Chance", "type": "event"},
    {"name": "Downtown", "type": "property", "color": "blue", "price": 100, "rent": [6, 30, 90, 270, 400, 550]},
    {"name": "Midtown", "type": "property", "color": "blue", "price": 120, "rent": [8, 40, 100, 300, 450, 600]},
    {"name": "Jail", "type": "jail"},
    {"name": "Avenue X", "type": "property", "color": "pink", "price": 140, "rent": [10, 50, 150, 450, 625, 750]},
    {"name": "Utility 1", "type": "utility", "price": 150},
    {"name": "Avenue Y", "type": "property", "color": "pink", "price": 140, "rent": [10, 50, 150, 450, 625, 750]},
    {"name": "Avenue Z", "type": "property", "color": "pink", "price": 160, "rent": [12, 60, 180, 500, 700, 900]},
    {"name": "Station B", "type": "transport", "price": 200},
    {"name": "Boulevard", "type": "property", "color": "orange", "price": 180, "rent": [14, 70, 200, 550, 750, 950]},
    {"name": "Community", "type": "event"},
    {"name": "Street", "type": "property", "color": "orange", "price": 180, "rent": [14, 70, 200, 550, 750, 950]},
    {"name": "Square", "type": "property", "color": "orange", "price": 200, "rent": [16, 80, 220, 600, 800, 1000]},
    {"name": "Free Parking", "type": "free"},
    {"name": "Road A", "type": "property", "color": "red", "price": 220, "rent": [18, 90, 250, 700, 875, 1050]},
    {"name": "Chance", "type": "event"},
    {"name": "Road B", "type": "property", "color": "red", "price": 220, "rent": [18, 90, 250, 700, 875, 1050]},
    {"name": "Road C", "type": "property", "color": "red", "price": 240, "rent": [20, 100, 300, 750, 925, 1100]},
    {"name": "Station C", "type": "transport", "price": 200},
    {"name": "Way X", "type": "property", "color": "yellow", "price": 260, "rent": [22, 110, 330, 800, 975, 1150]},
    {"name": "Way Y", "type": "property", "color": "yellow", "price": 260, "rent": [22, 110, 330, 800, 975, 1150]},
    {"name": "Utility 2", "type": "utility", "price": 150},
    {"name": "Way Z", "type": "property", "color": "yellow", "price": 280, "rent": [24, 120, 360, 850, 1025, 1200]},
    {"name": "Go To Jail", "type": "go_jail"},
    {"name": "Lane 1", "type": "property", "color": "green", "price": 300, "rent": [26, 130, 390, 900, 1100, 1275]},
    {"name": "Lane 2", "type": "property", "color": "green", "price": 300, "rent": [26, 130, 390, 900, 1100, 1275]},
    {"name": "Community", "type": "event"},
    {"name": "Lane 3", "type": "property", "color": "green", "price": 320, "rent": [28, 150, 450, 1000, 1200, 1400]},
    {"name": "Station D", "type": "transport", "price": 200},
    {"name": "Chance", "type": "event"},
    {"name": "Park", "type": "property", "color": "purple", "price": 350, "rent": [35, 175, 500, 1100, 1300, 1500]},
    {"name": "Luxury Tax", "type": "tax", "amount": 100},
    {"name": "Boardwalk", "type": "property", "color": "purple", "price": 400, "rent": [50, 200, 600, 1400, 1700, 2000]}
]

class PropertyEmpireGame(MultiplayerGame):
    def __init__(self, room_code: str, host_id: str):
        super().__init__(room_code, host_id)
        self.turn_index = 0
        self.balances = {}
        self.positions = {}
        self.properties = {} # index -> {"owner": str, "buildings": int, "mortgaged": bool}
        self.jail_turns = {}
        self.state_subphase = "IDLE" # IDLE, BUY_DECISION, AUCTION, END_TURN
        self.auction_state = None
        self.trade_offers = {} # trade_id -> dict
        
    def _get_internal_state(self):
        return {
            "turn_index": self.turn_index,
            "balances": self.balances,
            "positions": self.positions,
            "properties": self.properties,
            "jail_turns": self.jail_turns,
            "state_subphase": self.state_subphase,
            "auction_state": self.auction_state,
            "trade_offers": self.trade_offers
        }
        
    def _set_internal_state(self, state: dict):
        self.turn_index = state.get("turn_index", 0)
        self.balances = state.get("balances", {})
        self.positions = state.get("positions", {})
        self.properties = state.get("properties", {})
        self.jail_turns = state.get("jail_turns", {})
        self.state_subphase = state.get("state_subphase", "IDLE")
        self.auction_state = state.get("auction_state")
        self.trade_offers = state.get("trade_offers", {})

    def start_game(self) -> bool:
        if len(self.players) < 2:
            return False
        self.state = "PLAYING"
        for p in self.players:
            self.balances[p["id"]] = 1500
            self.positions[p["id"]] = 0
            self.jail_turns[p["id"]] = 0
        return True
        
    def process_action(self, player_id: str, action: str, payload: Dict[str, Any]) -> bool:
        if self.state != "PLAYING":
            return False
            
        current_player_id = self.players[self.turn_index]["id"]
        
        # Actions allowed on own turn
        if player_id == current_player_id:
            if action == "ROLL_DICE" and self.state_subphase == "IDLE":
                d1, d2 = random.randint(1,6), random.randint(1,6)
                total = d1 + d2
                # Simplification: Handle jail
                if self.jail_turns[player_id] > 0:
                    if d1 == d2:
                        self.jail_turns[player_id] = 0
                    else:
                        self.jail_turns[player_id] -= 1
                        if self.jail_turns[player_id] == 0:
                            self.balances[player_id] -= 50
                        else:
                            self.state_subphase = "END_TURN"
                            return True
                            
                self.positions[player_id] = (self.positions[player_id] + total) % 40
                pos = self.positions[player_id]
                space = BOARD[pos]
                
                if space["type"] == "property" or space["type"] == "transport" or space["type"] == "utility":
                    str_pos = str(pos)
                    if str_pos not in self.properties:
                        self.state_subphase = "BUY_DECISION"
                    else:
                        owner = self.properties[str_pos]["owner"]
                        if owner != player_id and not self.properties[str_pos]["mortgaged"]:
                            rent = space.get("rent", [0])[0] if space["type"] == "property" else 25 # simplified
                            self.balances[player_id] -= rent
                            self.balances[owner] += rent
                            self.state_subphase = "END_TURN"
                        else:
                            self.state_subphase = "END_TURN"
                elif space["type"] == "tax":
                    self.balances[player_id] -= space["amount"]
                    self.state_subphase = "END_TURN"
                elif space["type"] == "go_jail":
                    self.positions[player_id] = 10
                    self.jail_turns[player_id] = 3
                    self.state_subphase = "END_TURN"
                else:
                    self.state_subphase = "END_TURN"
                return True
                
            elif action == "BUY_PROPERTY" and self.state_subphase == "BUY_DECISION":
                pos = self.positions[player_id]
                space = BOARD[pos]
                if self.balances[player_id] >= space["price"]:
                    self.balances[player_id] -= space["price"]
                    self.properties[str(pos)] = {"owner": player_id, "buildings": 0, "mortgaged": False}
                self.state_subphase = "END_TURN"
                return True
                
            elif action == "DECLINE_PROPERTY" and self.state_subphase == "BUY_DECISION":
                self.state_subphase = "AUCTION"
                self.auction_state = {
                    "property_idx": self.positions[player_id],
                    "current_bid": 10,
                    "highest_bidder": None,
                    "active_bidders": [p["id"] for p in self.players]
                }
                return True
                
            elif action == "END_TURN" and self.state_subphase == "END_TURN":
                self.turn_index = (self.turn_index + 1) % len(self.players)
                self.state_subphase = "IDLE"
                
                # Check bankruptcy
                solvent_players = [p for p in self.players if self.balances[p["id"]] >= 0]
                if len(solvent_players) == 1:
                    self.state = "FINISHED"
                    self.winner_id = solvent_players[0]["id"]
                return True

        # Global actions like auctions
        if action == "BID" and self.state_subphase == "AUCTION":
            amt = payload.get("amount", 0)
            if player_id in self.auction_state["active_bidders"] and amt > self.auction_state["current_bid"]:
                if self.balances[player_id] >= amt:
                    self.auction_state["current_bid"] = amt
                    self.auction_state["highest_bidder"] = player_id
            return True
            
        if action == "PASS_BID" and self.state_subphase == "AUCTION":
            if player_id in self.auction_state["active_bidders"]:
                self.auction_state["active_bidders"].remove(player_id)
                if len(self.auction_state["active_bidders"]) <= 1:
                    winner = self.auction_state["highest_bidder"]
                    if winner:
                        self.balances[winner] -= self.auction_state["current_bid"]
                        self.properties[str(self.auction_state["property_idx"])] = {"owner": winner, "buildings": 0, "mortgaged": False}
                    self.state_subphase = "END_TURN"
                    self.auction_state = None
            return True

        return False

    def process_bot_turn(self):
        if self.state != "PLAYING": return False
        
        current_player = self.players[self.turn_index]
        if not current_player["is_bot"]: return False
        
        player_id = current_player["id"]
        
        if self.state_subphase == "IDLE":
            self.process_action(player_id, "ROLL_DICE", {})
            return True
        elif self.state_subphase == "BUY_DECISION":
            self.process_action(player_id, "BUY_PROPERTY", {})
            return True
        elif self.state_subphase == "END_TURN":
            self.process_action(player_id, "END_TURN", {})
            return True
            
        return False

    def get_public_state(self, for_player_id: Optional[str] = None) -> Dict[str, Any]:
        base = super().get_public_state(for_player_id)
        if self.state == "PLAYING":
            base.update({
                "board": BOARD,
                "turn_index": self.turn_index,
                "current_turn": self.players[self.turn_index]["id"],
                "balances": self.balances,
                "positions": self.positions,
                "properties": self.properties,
                "state_subphase": self.state_subphase,
                "auction_state": self.auction_state
            })
        return base
"""

with open(r"C:\Users\YOUR_USER\indian-ott-tracker\project\app\core\games\property_empire.py", "w") as f:
    f.write(PROPERTY_EMPIRE)
