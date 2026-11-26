
import random
import re
from typing import Any, Dict, List, Optional
from app.core.games.base import MultiplayerGame

BOARD = [
    {"name": "Start", "type": "go"},
    {"name": "Fort Kochi", "type": "property", "color": "brown", "price": 60, "rent": [2, 10, 30, 90, 160, 250]},
    {"name": "Community", "type": "event"},
    {"name": "Munnar", "type": "property", "color": "brown", "price": 60, "rent": [4, 20, 60, 180, 320, 450]},
    {"name": "Income Tax", "type": "tax", "amount": 200},
    {"name": "Howrah Junction", "short_name": "Howrah Jn", "type": "transport", "price": 200},
    {"name": "Mysuru", "type": "property", "color": "blue", "price": 100, "rent": [6, 30, 90, 270, 400, 550]},
    {"name": "Chance", "type": "event"},
    {"name": "Hampi", "type": "property", "color": "blue", "price": 100, "rent": [6, 30, 90, 270, 400, 550]},
    {"name": "Puducherry", "type": "property", "color": "blue", "price": 120, "rent": [8, 40, 100, 300, 450, 600]},
    {"name": "Jail", "type": "jail"},
    {"name": "Madurai", "type": "property", "color": "pink", "price": 140, "rent": [10, 50, 150, 450, 625, 750]},
    {"name": "Electricity Works", "type": "utility", "price": 150},
    {"name": "Visakhapatnam", "type": "property", "color": "pink", "price": 140, "rent": [10, 50, 150, 450, 625, 750]},
    {"name": "Panaji", "type": "property", "color": "pink", "price": 160, "rent": [12, 60, 180, 500, 700, 900]},
    {"name": "New Delhi Railway Station", "short_name": "New Delhi RS", "type": "transport", "price": 200},
    {"name": "Shimla", "type": "property", "color": "orange", "price": 180, "rent": [14, 70, 200, 550, 750, 950]},
    {"name": "Community", "type": "event"},
    {"name": "Darjeeling", "type": "property", "color": "orange", "price": 180, "rent": [14, 70, 200, 550, 750, 950]},
    {"name": "Rishikesh", "type": "property", "color": "orange", "price": 200, "rent": [16, 80, 220, 600, 800, 1000]},
    {"name": "Free Parking", "type": "free"},
    {"name": "Varanasi", "type": "property", "color": "red", "price": 220, "rent": [18, 90, 250, 700, 875, 1050]},
    {"name": "Chance", "type": "event"},
    {"name": "Amritsar", "type": "property", "color": "red", "price": 220, "rent": [18, 90, 250, 700, 875, 1050]},
    {"name": "Agra", "type": "property", "color": "red", "price": 240, "rent": [20, 100, 300, 750, 925, 1100]},
    {"name": "Chennai Central", "short_name": "Chennai Ctl", "type": "transport", "price": 200},
    {"name": "Udaipur", "type": "property", "color": "yellow", "price": 260, "rent": [22, 110, 330, 800, 975, 1150]},
    {"name": "Jaipur", "type": "property", "color": "yellow", "price": 260, "rent": [22, 110, 330, 800, 975, 1150]},
    {"name": "Water Works", "type": "utility", "price": 150},
    {"name": "Hyderabad", "type": "property", "color": "yellow", "price": 280, "rent": [24, 120, 360, 850, 1025, 1200]},
    {"name": "Go To Jail", "type": "go_jail"},
    {"name": "Chennai", "type": "property", "color": "green", "price": 300, "rent": [26, 130, 390, 900, 1100, 1275]},
    {"name": "Bengaluru", "type": "property", "color": "green", "price": 300, "rent": [26, 130, 390, 900, 1100, 1275]},
    {"name": "Community", "type": "event"},
    {"name": "New Delhi", "type": "property", "color": "green", "price": 320, "rent": [28, 150, 450, 1000, 1200, 1400]},
    {"name": "Mumbai CSMT", "short_name": "Mumbai CSMT", "type": "transport", "price": 200},
    {"name": "Chance", "type": "event"},
    {"name": "Kolkata", "type": "property", "color": "purple", "price": 350, "rent": [35, 175, 500, 1100, 1300, 1500]},
    {"name": "Luxury Tax", "type": "tax", "amount": 100},
    {"name": "Mumbai", "type": "property", "color": "purple", "price": 400, "rent": [50, 200, 600, 1400, 1700, 2000]}
]

# Pricing groups are game mechanics, not rankings or real-world property values.
# Stable tile identity remains the existing BOARD index. Rooms never persist BOARD.
LEGACY_TILE_NAMES = {
    1: "Slums", 3: "Alley", 5: "Station A", 6: "Uptown", 8: "Downtown",
    9: "Midtown", 11: "Avenue X", 12: "Utility 1", 13: "Avenue Y",
    14: "Avenue Z", 15: "Station B", 16: "Boulevard", 18: "Street",
    19: "Square", 21: "Road A", 23: "Road B", 24: "Road C", 25: "Station C",
    26: "Way X", 27: "Way Y", 28: "Utility 2", 29: "Way Z", 31: "Lane 1",
    32: "Lane 2", 34: "Lane 3", 35: "Station D", 37: "Park", 39: "Boardwalk",
}
_LEGACY_ACTIVITY = re.compile(
    r"(?P<prefix> rolled \d+: | bought | won |: (?:build|sell building|mortgage|unmortgage) on )"
    r"(?P<name>" + "|".join(re.escape(n) for n in LEGACY_TILE_NAMES.values()) + r")"
    r"(?P<suffix>\.| for \d+\.)$"
)
_CURRENT_NAMES = {old: BOARD[index]["name"] for index, old in LEGACY_TILE_NAMES.items()}


def display_activity(text):
    """Project only known tile-label slots; never rewrite stored history/player names."""
    return _LEGACY_ACTIVITY.sub(
        lambda m: m["prefix"] + _CURRENT_NAMES[m["name"]] + m["suffix"], text
    )

class PropertyEmpireGame(MultiplayerGame):
    """Finite, fully manageable property economy; richest solvent player wins at 80 turns."""
    def __init__(self, room_code, host_id):
        super().__init__(room_code, host_id)
        self.turn_index = 0
        self.balances, self.positions, self.properties, self.jail_turns = {}, {}, {}, {}
        self.state_subphase = "IDLE"
        self.auction_state = None
        self.trade_offers = {}
        self.bankrupt = []
        self.last_dice = [1,1]
        self.creditor = None

    def _get_internal_state(self):
        return {k:getattr(self,k) for k in ("turn_index","balances","positions","properties","jail_turns","state_subphase","auction_state","trade_offers","bankrupt","last_dice","creditor")}

    def _set_internal_state(self,state):
        for k,v in state.items():
            if k in self._get_internal_state():
                setattr(self,k,v)

    def start_game(self):
        if len(self.players) < 2:
            return False
        self.state = "PLAYING"
        for p in self.players:
            self.balances[p["id"]], self.positions[p["id"]], self.jail_turns[p["id"]] = 1500,0,0
        return True

    def worth(self,pid):
        return self.balances[pid] + sum((BOARD[int(i)]["price"] // 2 if a["mortgaged"] else BOARD[int(i)]["price"]) + a["buildings"]*self.build_cost(int(i)) for i,a in self.properties.items() if a["owner"] == pid)

    def build_cost(self,i):
        return 50 * (1 + i//10)

    def tradeable(self, i):
        asset = self.properties.get(str(i))
        color = BOARD[i].get("color")
        return bool(asset) and not asset["buildings"] and not any(
            a["buildings"] for j,a in self.properties.items()
            if color and BOARD[int(j)].get("color") == color
        )

    def full_group(self,pid,i):
        color = BOARD[i].get("color")
        return bool(color) and all(self.properties.get(str(j),{}).get("owner")==pid for j,s in enumerate(BOARD) if s.get("color")==color)

    def rent(self,i,total):
        asset, space = self.properties[str(i)], BOARD[i]
        owner = asset["owner"]
        if asset["mortgaged"]:
            return 0
        if space["type"] == "property":
            n = asset["buildings"]
            return space["rent"][n] * (2 if n==0 and self.full_group(owner,i) else 1)
        count = sum(a["owner"]==owner and BOARD[int(j)]["type"]==space["type"] for j,a in self.properties.items())
        return 25*2**(count-1) if space["type"]=="transport" else total*(10 if count==2 else 4)

    def _end_turn(self):
        self.turns += 1
        alive = [p for p in self.players if p["id"] not in self.bankrupt]
        if len(alive)==1 or self.turns>=80:
            self.state = "FINISHED"
            self.winner_id = max(alive,key=lambda p:self.worth(p["id"]))["id"] if alive else None
            self.note("Match complete: remaining empire value decides the winner.")
            return
        while True:
            self.turn_index = (self.turn_index+1)%len(self.players)
            if self.players[self.turn_index]["id"] not in self.bankrupt:
                break
        self.state_subphase, self.creditor = "IDLE", None

    def _auction_finish(self):
        a = self.auction_state
        if len(a["active_bidders"])<=1:
            if a["highest_bidder"]:
                pid = a["highest_bidder"]
                self.balances[pid] -= a["current_bid"]
                self.properties[str(a["property_idx"])] = {"owner":pid,"buildings":0,"mortgaged":False}
                self.note(f"{self.player_name(pid)} won {BOARD[a['property_idx']]['name']} for {a['current_bid']}.")
            self.auction_state = None
            self.state_subphase = "END_TURN"

    def process_action(self,pid,action,payload):
        if self.state!="PLAYING" or pid not in self.balances or pid in self.bankrupt:
            return False
        if action in {"BID","PASS_BID"} and self.state_subphase=="AUCTION":
            a = self.auction_state
            if pid not in a["active_bidders"]:
                return False
            if action=="BID":
                amt=payload.get("amount")
                if type(amt) is not int or amt<=a["current_bid"] or amt>self.balances[pid]:
                    return False
                a["current_bid"],a["highest_bidder"] = amt,pid
                self.note(f"{self.player_name(pid)} bid {amt}.")
            else:
                if pid==a["highest_bidder"]:
                    return False
                a["active_bidders"].remove(pid)
                self._auction_finish()
            return True
        if action in {"ACCEPT_TRADE","REJECT_TRADE"}:
            offer=self.trade_offers.get(payload.get("trade_id"))
            if not offer or offer["target"]!=pid:
                return False
            if action=="ACCEPT_TRADE":
                asset=self.properties.get(str(offer["property"]))
                if not asset or asset["owner"]!=offer["source"] or not self.tradeable(offer["property"]) or self.balances[pid]<offer["price"]:
                    return False
                asset["owner"]=pid
                self.balances[pid]-=offer["price"]
                self.balances[offer["source"]]+=offer["price"]
                self.note(f"{self.player_name(pid)} accepted a property trade.")
            del self.trade_offers[payload["trade_id"]]
            return True
        if pid!=self.players[self.turn_index]["id"]:
            return False
        if action=="ROLL_DICE" and self.state_subphase=="IDLE" and self.balances[pid]>=0:
            self.last_dice=[random.randint(1,6),random.randint(1,6)]
            total=sum(self.last_dice)
            if self.jail_turns[pid]:
                self.jail_turns[pid]-=1
                if self.last_dice[0]!=self.last_dice[1] and self.jail_turns[pid]>0:
                    self.state_subphase="END_TURN"
                    self.note(f"{self.player_name(pid)} remains in detention.")
                    return True
                if self.last_dice[0]!=self.last_dice[1]:
                    self.balances[pid]-=50
                self.jail_turns[pid]=0
            old=self.positions[pid]
            self.positions[pid]=(old+total)%40
            if old+total>=40:
                self.balances[pid]+=200
                self.note(f"{self.player_name(pid)} passed Start: +200.")
            pos=self.positions[pid]; space=BOARD[pos]
            self.note(f"{self.player_name(pid)} rolled {total}: {space['name']}.")
            self.state_subphase="END_TURN"
            if space["type"] in {"property","transport","utility"}:
                asset=self.properties.get(str(pos))
                if not asset:
                    self.state_subphase="BUY_DECISION"
                elif asset["owner"]!=pid:
                    amount=self.rent(pos,total)
                    self.balances[pid]-=amount; self.balances[asset["owner"]]+=amount
                    self.creditor=asset["owner"]
                    self.note(f"Rent paid: {amount}.")
            elif space["type"]=="tax":
                self.balances[pid]-=space["amount"]
            elif space["type"]=="go_jail":
                self.positions[pid]=10; self.jail_turns[pid]=3
            elif space["type"]=="event":
                amount=random.choice([-100,-50,50,100,150])
                self.balances[pid]+=amount
                self.note(f"City event: {amount:+d}.")
            return True
        if action in {"BUY_PROPERTY","DECLINE_PROPERTY"} and self.state_subphase=="BUY_DECISION":
            pos=self.positions[pid]; price=BOARD[pos]["price"]
            if action=="BUY_PROPERTY":
                if self.balances[pid]<price:
                    return False
                self.balances[pid]-=price
                self.properties[str(pos)]={"owner":pid,"buildings":0,"mortgaged":False}
                self.note(f"{self.player_name(pid)} bought {BOARD[pos]['name']}.")
                self.state_subphase="END_TURN"
            else:
                self.state_subphase="AUCTION"
                self.auction_state={"property_idx":pos,"current_bid":0,"highest_bidder":None,"active_bidders":[p["id"] for p in self.players if p["id"] not in self.bankrupt]}
            return True
        if self.state_subphase not in {"IDLE","END_TURN"}:
            return False
        if action=="END_TURN" and self.state_subphase=="END_TURN" and self.balances[pid]>=0:
            self._end_turn()
            return True
        if action=="DECLARE_BANKRUPTCY" and self.balances[pid]<0:
            self.bankrupt.append(pid)
            for i in list(self.properties):
                if self.properties[i]["owner"]==pid:
                    if self.creditor:
                        self.properties[i]["owner"]=self.creditor
                    else:
                        del self.properties[i]
            self.trade_offers={k:v for k,v in self.trade_offers.items() if pid not in [v["source"],v["target"]]}
            self.note(f"{self.player_name(pid)} declared bankruptcy.")
            self._end_turn()
            return True
        i=payload.get("property_idx")
        if type(i) is not int or not 0<=i<40:
            return False
        asset=self.properties.get(str(i))
        if not asset or asset["owner"]!=pid:
            return False
        price=BOARD[i]["price"]
        if action=="BUILD":
            group=[a for j,a in self.properties.items() if BOARD[int(j)].get("color")==BOARD[i].get("color")]
            if not self.full_group(pid,i) or asset["mortgaged"] or any(a["mortgaged"] for a in group) or asset["buildings"]>=5 or asset["buildings"]>min(a["buildings"] for a in group) or self.balances[pid]<self.build_cost(i):
                return False
            asset["buildings"]+=1; self.balances[pid]-=self.build_cost(i)
        elif action=="SELL_BUILDING":
            group=[a for j,a in self.properties.items() if BOARD[int(j)].get("color")==BOARD[i].get("color")]
            if not asset["buildings"] or asset["buildings"]<max(a["buildings"] for a in group):
                return False
            asset["buildings"]-=1; self.balances[pid]+=self.build_cost(i)//2
        elif action=="MORTGAGE":
            if asset["mortgaged"] or any(a["buildings"] for j,a in self.properties.items() if BOARD[i].get("color") and BOARD[int(j)].get("color")==BOARD[i]["color"]):
                return False
            asset["mortgaged"]=True; self.balances[pid]+=price//2
        elif action=="UNMORTGAGE":
            cost=(price//2)*110//100
            if not asset["mortgaged"] or self.balances[pid]<cost:
                return False
            asset["mortgaged"]=False; self.balances[pid]-=cost
        elif action=="OFFER_TRADE":
            target,amt=payload.get("target_id"),payload.get("price")
            if not self.tradeable(i) or target not in self.balances or target==pid or target in self.bankrupt or type(amt) is not int or amt<1 or amt>10000 or len(self.trade_offers)>=6:
                return False
            self.trade_offers[str(self.action_sequence)+"-"+str(i)]={"source":pid,"target":target,"property":i,"price":amt}
        else:
            return False
        self.note(f"{self.player_name(pid)}: {action.replace('_',' ').lower()} on {BOARD[i]['name']}.")
        return True

    def process_bot_turn(self):
        if self.state!="PLAYING":
            return False
        for tid,offer in list(self.trade_offers.items()):
            p=next(p for p in self.players if p["id"]==offer["target"])
            if p["is_bot"]:
                accept=self.tradeable(offer["property"]) and offer["price"]<=BOARD[offer["property"]]["price"] and self.balances[p["id"]]>=offer["price"]+150
                return self.process_action(p["id"],"ACCEPT_TRADE" if accept else "REJECT_TRADE",{"trade_id":tid})
        if self.auction_state:
            for p in self.players:
                if p["is_bot"] and p["id"] in self.auction_state["active_bidders"] and p["id"]!=self.auction_state["highest_bidder"]:
                    a=self.auction_state; price=BOARD[a["property_idx"]]["price"]
                    color=BOARD[a["property_idx"]].get("color")
                    set_others=[j for j,s in enumerate(BOARD) if color and s.get("color")==color and j!=a["property_idx"]]
                    completes=bool(set_others) and all(self.properties.get(str(j),{}).get("owner")==p["id"] for j in set_others)
                    ceiling=min(price*(1.6 if p["bot_difficulty"]=="Hard" and completes else 1.2 if p["bot_difficulty"]=="Hard" else .8), self.balances[p["id"]]-200)
                    return self.process_action(p["id"],"BID",{"amount":a["current_bid"]+10}) if a["current_bid"]+10<=ceiling else self.process_action(p["id"],"PASS_BID",{})
            return False
        p=self.players[self.turn_index]
        if not p["is_bot"]:
            return False
        pid=p["id"]
        if self.balances[pid]<0:
            for i,a in self.properties.items():
                if a["owner"]==pid and a["buildings"] and self.process_action(pid,"SELL_BUILDING",{"property_idx":int(i)}):
                    return True
            for i,a in self.properties.items():
                if a["owner"]==pid and self.process_action(pid,"MORTGAGE",{"property_idx":int(i)}):
                    return True
            return self.process_action(pid,"DECLARE_BANKRUPTCY",{})
        if self.state_subphase=="IDLE":
            if p["bot_difficulty"]=="Hard" and self.balances[pid]>500:
                for i in self.properties:
                    if self.process_action(pid,"BUILD",{"property_idx":int(i)}):
                        return True
            return self.process_action(pid,"ROLL_DICE",{})
        if self.state_subphase=="BUY_DECISION":
            reserve=0 if p["bot_difficulty"]=="Easy" else 200 if p["bot_difficulty"]=="Normal" else 300
            return self.process_action(pid,"BUY_PROPERTY" if self.balances[pid]>=BOARD[self.positions[pid]]["price"]+reserve else "DECLINE_PROPERTY",{})
        if self.state_subphase=="END_TURN":
            return self.process_action(pid,"END_TURN",{})
        return False

    def get_public_state(self,for_player_id=None):
        state=super().get_public_state(for_player_id)
        state["history"] = [display_activity(text) for text in self.history]
        state.update(board=BOARD, current_turn=self.players[self.turn_index]["id"] if self.players else None, balances=self.balances, positions=self.positions, properties=self.properties, jail_turns=self.jail_turns, state_subphase=self.state_subphase, auction_state=self.auction_state, trade_offers=self.trade_offers, bankrupt=self.bankrupt, last_dice=self.last_dice, turn_limit=80, worths={pid:self.worth(pid) for pid in self.balances}, current_rents={i:self.rent(int(i),sum(self.last_dice)) for i in self.properties})
        return state
