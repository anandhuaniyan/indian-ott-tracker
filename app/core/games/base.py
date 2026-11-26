import time
import uuid
import logging
import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

class MultiplayerGame(ABC):
    """Base class for all multiplayer games (Color Clash, Property Empire, etc)."""
    
    def __init__(self, room_code: str, host_id: str):
        self.room_code = room_code
        self.host_id = host_id
        # Players: {"id": str, "name": str, "is_bot": bool, "connected": bool, "ready": bool, "bot_difficulty": str}
        self.players: List[Dict[str, Any]] = []
        self.state = "LOBBY" # LOBBY, PLAYING, FINISHED
        self.winner_id = None
        self.created_at = time.time()
        self.options = {"timer": "No Timer"} # No Timer, 30 sec, 60 sec, 90 sec
        self.action_sequence = 0
        self.history = []
        self.turns = 0
        
    def to_dict(self) -> dict:
        return {
            "game_type": self.__class__.__name__,
            "room_code": self.room_code,
            "host_id": self.host_id,
            "players": self.players,
            "state": self.state,
            "winner_id": self.winner_id,
            "created_at": self.created_at,
            "options": self.options,
            "action_sequence": self.action_sequence,
            "history": self.history,
            "turns": self.turns,
            "internal_state": self._get_internal_state()
        }
        
    @classmethod
    def from_dict(cls, data: dict):
        game = cls(data["room_code"], data["host_id"])
        game.players = data["players"]
        game.state = data["state"]
        game.winner_id = data["winner_id"]
        game.created_at = data["created_at"]
        game.options = data["options"]
        game.action_sequence = data.get("action_sequence", 0)
        game.history = data.get("history", [])
        game.turns = data.get("turns", 0)
        game._set_internal_state(data.get("internal_state", {}))
        return game
        
    @abstractmethod
    def _get_internal_state(self) -> dict:
        pass
        
    @abstractmethod
    def _set_internal_state(self, state: dict):
        pass

    def add_player(self, player_id: str, name: str, is_bot: bool = False, bot_difficulty: str = "Normal"):
        if self.state != "LOBBY":
            # Allow reconnect if player exists
            for p in self.players:
                if p["id"] == player_id:
                    p["connected"] = True
                    return True
            return False
            
        if any(p["id"] == player_id for p in self.players):
            for p in self.players:
                if p["id"] == player_id:
                    p["connected"] = True
            return True
            
        if len(self.players) >= 6:
            return False
        self.players.append({
            "id": player_id, 
            "name": name, 
            "is_bot": is_bot, 
            "connected": True,
            "ready": False,
            "bot_difficulty": bot_difficulty
        })
        return True
        
    def remove_player(self, player_id: str):
        for p in self.players:
            if p["id"] == player_id:
                p["connected"] = False
                if self.state == "LOBBY":
                    self.players.remove(p)
                    # Reassign host if host left
                    if self.players and player_id == self.host_id:
                        human_players = [pl for pl in self.players if not pl["is_bot"]]
                        if human_players:
                            self.host_id = human_players[0]["id"]
                        else:
                            self.host_id = self.players[0]["id"]
                return True
        return False

    def handle_lobby_action(self, player_id: str, action: str, payload: Dict[str, Any]) -> bool:
        if self.state != "LOBBY":
            return False
            
        if action == "TOGGLE_READY" and not payload.get("is_bot", False):
            for p in self.players:
                if p["id"] == player_id:
                    p["ready"] = not p["ready"]
                    self.action_sequence += 1
                    return True
                    
        if player_id != self.host_id:
            return False
            
        if action == "ADD_BOT":
            if len(self.players) >= 6 or payload.get("difficulty", "Normal") not in {"Easy", "Normal", "Hard"}:
                return False
            bot_id = f"bot_{uuid.uuid4().hex[:8]}"
            name = payload.get("name", "Computer")
            if not isinstance(name, str) or not name.strip():
                return False
            name = name.strip()[:60]
            difficulty = payload.get("difficulty", "Normal")
            self.add_player(bot_id, name, is_bot=True, bot_difficulty=difficulty)
            self.action_sequence += 1
            return True
            
        if action == "REMOVE_PLAYER":
            target_id = payload.get("target_id")
            if target_id == self.host_id or not self.remove_player(target_id):
                return False
            self.action_sequence += 1
            return True
            
        if action == "CHANGE_OPTIONS":
            # Timed rooms are not implemented; never advertise unenforced rules.
            return False
            
        if action == "START_GAME":
            # Check if all human players are ready (optional policy, or just host can start)
            if len(self.players) >= 2:
                started = self.start_game()
                if started:
                    self.action_sequence += 1
                    self.note("The match has started.")
                return started
                
        return False
        
    @abstractmethod
    def start_game(self) -> bool:
        """Initialize the game state and transition to PLAYING."""
        pass
        
    @abstractmethod
    def process_action(self, player_id: str, action: str, payload: Dict[str, Any]) -> bool:
        """Process a game action from a player."""
        pass

    @abstractmethod
    def process_bot_turn(self):
        """Called by the game manager if it's a bot's turn."""
        pass
        
    def get_public_state(self, for_player_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Return the game state, masking hidden information.
        """
        return {
            "room_code": self.room_code,
            "host_id": self.host_id,
            "state": self.state,
            "players": self.players,
            "winner_id": self.winner_id,
            "options": self.options,
            "action_sequence": self.action_sequence,
            "you": for_player_id, "history": self.history, "turns": self.turns
        }

    def note(self, text):
        self.history = (self.history + [text])[-12:]

    def player_name(self, player_id):
        return next((p["name"] for p in self.players if p["id"] == player_id), "Player")
