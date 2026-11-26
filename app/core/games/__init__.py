from .color_clash import ColorClashGame
from .reverse_chaos import ReverseChaosGame
from .five_lines import FiveLinesGame
from .property_empire import PropertyEmpireGame
from .chess_game import ChessGame
from .sequence_finder import SequenceFinderGame

GAME_CLASSES = {
    "color-clash": ColorClashGame,
    "reverse-chaos": ReverseChaosGame,
    "five-lines": FiveLinesGame,
    "property-empire": PropertyEmpireGame,
    "chess": ChessGame,
    "sequence-finder": SequenceFinderGame,
}

def create_game(game_key: str, room_code: str, host_id: str):
    cls = GAME_CLASSES.get(game_key)
    if cls:
        return cls(room_code, host_id)
    return None
