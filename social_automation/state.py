import json
from enum import Enum
from pathlib import Path

STATE_FILE = Path(__file__).with_name('state.json')

class JobState(str, Enum):
    AI_PROVIDER_NOT_CONFIGURED = 'AI_PROVIDER_NOT_CONFIGURED'
    READY_FOR_AI = 'READY_FOR_AI'
    WAITING_FOR_APPROVAL = 'WAITING_FOR_APPROVAL'
    GENERATION_FAILED = 'GENERATION_FAILED'
    COLLECTION_FAILED = 'COLLECTION_FAILED',
    GENERATING = 'GENERATING'


def _load_state():
    if STATE_FILE.exists():
        try:
            return json.load(STATE_FILE.open())
        except Exception:
            return {}
    return {}

def _save_state(state_dict):
    STATE_FILE.write_text(json.dumps(state_dict, indent=2))

def get_state(movie_id: int) -> str | None:
    data = _load_state()
    return data.get(str(movie_id))

def set_state(movie_id: int, state: JobState):
    data = _load_state()
    data[str(movie_id)] = state.value
    _save_state(data)
