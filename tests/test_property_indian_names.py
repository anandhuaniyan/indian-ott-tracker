import hashlib
import json

import pytest

from app.core.games.property_empire import BOARD, LEGACY_TILE_NAMES, PropertyEmpireGame, display_activity


def test_board_names_and_mechanics_are_stable():
    groups = [
        ('brown', ['Fort Kochi', 'Munnar']),
        ('blue', ['Mysuru', 'Hampi', 'Puducherry']),
        ('pink', ['Madurai', 'Visakhapatnam', 'Panaji']),
        ('orange', ['Shimla', 'Darjeeling', 'Rishikesh']),
        ('red', ['Varanasi', 'Amritsar', 'Agra']),
        ('yellow', ['Udaipur', 'Jaipur', 'Hyderabad']),
        ('green', ['Chennai', 'Bengaluru', 'New Delhi']),
        ('purple', ['Kolkata', 'Mumbai']),
    ]
    assert len(BOARD) == 40
    for color, names in groups:
        assert [s['name'] for s in BOARD if s.get('color') == color] == names
    assert [s['name'] for s in BOARD if s['type'] == 'transport'] == [
        'Howrah Junction', 'New Delhi Railway Station', 'Chennai Central', 'Mumbai CSMT']
    assert [s['name'] for s in BOARD if s['type'] == 'utility'] == ['Electricity Works', 'Water Works']
    mechanics = [{k: v for k, v in s.items() if k not in ('name', 'short_name')} for s in BOARD]
    # Frozen deployed board fingerprint: every index/type/price/rent/group is unchanged.
    assert hashlib.sha256(json.dumps(mechanics, sort_keys=True, separators=(',', ':')).encode()).hexdigest() == 'c96c21cbae08daef63acee3aff34e1d3b1413c14f33f2d630e7cdb2f283fa9b8'


@pytest.mark.parametrize('index,old', LEGACY_TILE_NAMES.items())
def test_legacy_activity_translates_only_tile_slots(index, old):
    name = BOARD[index]['name']
    for prefix, suffix in [('Slums rolled 7: ', '.'), ('Alley bought ', '.'),
                           ('Park won ', ' for 120.'), ('Slums: mortgage on ', '.')]:
        assert display_activity(prefix + old + suffix) == prefix + name + suffix
    assert display_activity(old + ' bid 40.') == old + ' bid 40.'
    assert display_activity(old + ' accepted a property trade.') == old + ' accepted a property trade.'


@pytest.mark.parametrize('difficulty', ['Easy', 'Normal', 'Hard'])
def test_saved_room_projection_preserves_state_and_player_names(difficulty):
    game = PropertyEmpireGame('INDIA1', '1')
    game.add_player('1', 'Slums')
    game.add_player('2', 'Alley', is_bot=True, bot_difficulty=difficulty)
    assert game.start_game()
    game.positions['1'] = 15
    game.properties = {'1': {'owner': '1', 'buildings': 2, 'mortgaged': False},
                       '35': {'owner': '2', 'buildings': 0, 'mortgaged': True}}
    game.history = ['Slums bought Slums.', 'Alley rolled 7: Station B.', 'Slums bid 40.']
    saved = json.loads(json.dumps(game.to_dict()))
    restored = PropertyEmpireGame.from_dict(saved)
    public = restored.get_public_state('1')
    assert public['board'][15]['name'] == 'New Delhi Railway Station'
    assert public['history'] == ['Slums bought Fort Kochi.', 'Alley rolled 7: New Delhi Railway Station.', 'Slums bid 40.']
    assert restored.to_dict() == saved
    assert public['properties'] == saved['internal_state']['properties']
    assert [p['name'] for p in public['players']] == ['Slums', 'Alley']
