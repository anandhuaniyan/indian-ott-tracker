from .color_clash import ColorClashGame
from .reverse_chaos import ReverseChaosGame
from .five_lines import FiveLinesGame
from .property_empire import PropertyEmpireGame

GAME_CLASSES = {
    "color-clash": ColorClashGame,
    "reverse-chaos": ReverseChaosGame,
    "five-lines": FiveLinesGame,
    "property-empire": PropertyEmpireGame
}

def create_game(game_key: str, room_code: str, host_id: str):
    cls = GAME_CLASSES.get(game_key)
    if cls:
        return cls(room_code, host_id)
    return None
