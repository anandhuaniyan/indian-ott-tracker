from datetime import datetime, timedelta, timezone
import hashlib
import pytest

from fastapi.testclient import TestClient

from app.core.session_auth import require_admin_session
from app.core.user_auth import require_user, create_user_session, USER_COOKIE
from app.database.connection import get_db
from app.main import app
from app.models.community_rating import User
from app.models.game import GameScore, GameSession
from app.api.v1.games import GAMES


def _client(database, user=None, admin=False):
    app.dependency_overrides[get_db] = lambda: database
    if user:
        app.dependency_overrides[require_user] = lambda: user
    if admin:
        app.dependency_overrides[require_admin_session] = lambda: "test-admin"
    return TestClient(app)


def _user(database, name):
    user = User(email=f"{name.lower()}@example.com", password_hash="x", display_name=name, is_active=True, role="USER")
    database.add(user); database.commit(); database.refresh(user)
    return user


def _session(database, user, game="snake", token="valid-session-token-12345678901234567890"):
    database.add(GameSession(token_hash=hashlib.sha256(token.encode()).hexdigest(), user_id=user.id, game_key=game, created_at=datetime.now(timezone.utc), expires_at=datetime.now(timezone.utc)+timedelta(hours=1)))
    database.commit(); return token


def teardown_function():
    app.dependency_overrides.clear()


def test_leaderboard_sorts_limits_and_hides_private_fields(database):
    users = [_user(database, name) for name in ["Maya", "Anandhu", "John", "Sam", "Alex", "Six"]]
    for user, points in zip(users, [10, 60, 50, 30, 40, 20]): database.add(GameScore(user_id=user.id, game_key="snake", best_score=points))
    database.commit()
    payload = _client(database).get("/api/v1/games/snake/leaderboard?limit=5").json()
    assert [row["score"] for row in payload["leaders"]] == [60, 50, 40, 30, 20]
    assert len(payload["leaders"]) == 5
    assert "email" not in str(payload).lower() and "user_id" not in str(payload).lower()


def test_higher_score_updates_once_lower_score_does_not(database):
    user = _user(database, "Player")
    client = _client(database, user)
    first = client.post("/api/v1/games/snake/score", json={"score": 500, "session_token": _session(database, user)}); assert first.status_code == 200
    second_token = "second-session-token-12345678901234567890"; _session(database, user, token=second_token)
    assert client.post("/api/v1/games/snake/score", json={"score": 200, "session_token": second_token}).status_code == 200
    rows = database.query(GameScore).filter_by(user_id=user.id, game_key="snake").all()
    assert len(rows) == 1 and rows[0].best_score == 500


def test_games_independent_and_replay_rejected(database):
    user = _user(database, "Player"); client = _client(database, user)
    token = _session(database, user)
    assert client.post("/api/v1/games/snake/score", json={"score": 100, "session_token": token}).status_code == 200
    assert client.post("/api/v1/games/snake/score", json={"score": 100, "session_token": token}).status_code == 409
    farm = "farm-session-token-123456789012345678901"; _session(database, user, game="farm-build", token=farm)
    assert client.post("/api/v1/games/farm-build/score", json={"score": 200, "session_token": farm}).status_code == 200
    assert database.query(GameScore).count() == 2


def test_auth_validation_and_admin_protection(database):
    client = _client(database)
    assert client.post("/api/v1/games/snake/score", json={"score": 50, "session_token": "x"*40}).status_code == 401
    assert client.get("/api/v1/games/not-a-game/leaderboard").status_code == 404
    assert client.post("/api/v1/games/snake/score", json={"score": 999999999, "session_token": "x"*40}).status_code in {401, 422}
    assert client.get("/api/v1/admin/games/scores").status_code in {401, 403}


def test_catalogue_has_25_games_with_separate_room_scoring(database):
    payload = _client(database).get('/api/v1/games').json()['games']
    assert len(payload) == len({g['key'] for g in payload}) == 25
    arcade = [g for g in payload if g['key'] in GAMES]
    rooms = [g for g in payload if g['key'] not in GAMES]
    assert len(arcade) == 19 and len(rooms) == 6
    assert all(g['top_scorer'] is None and g['max_score'] > 0 for g in arcade)
    assert all(g['max_score'] is None for g in rooms)


@pytest.mark.parametrize('key', list(GAMES))
def test_every_game_accepts_score_and_rejects_ceiling(database, key):
    user = _user(database, 'Ceiling'); client = _client(database, user)
    token = _session(database, user, game=key)
    assert client.post(f'/api/v1/games/{key}/score', json={'score': GAMES[key][1]+1, 'session_token': token}).status_code == 422
    assert client.post(f'/api/v1/games/{key}/score', json={'score': 100, 'session_token': token}).status_code == 200
    assert client.get(f'/api/v1/games/{key}/me').json()['personal_best'] == 100
    assert client.get(f'/api/v1/games/{key}/leaderboard').json()['leaders'][0]['score'] == 100


@pytest.mark.parametrize('value', [-1, 1.5, 1.0, '100', True, None, {}, []])
def test_score_requires_strict_nonnegative_integer(database, value):
    user = _user(database, 'Strict'); client = _client(database, user)
    response = client.post('/api/v1/games/snake/score', json={'score': value, 'session_token': 'x'*40})
    assert response.status_code == 422
    assert database.query(GameScore).count() == 0


def test_session_binding_expiry_and_extra_fields(database):
    user = _user(database, 'Owner'); other = _user(database, 'Other'); client = _client(database, user)
    token = _session(database, other)
    assert client.post('/api/v1/games/snake/score', json={'score': 100, 'session_token': token}).status_code == 403
    assert client.post('/api/v1/games/movie-rush/score', json={'score': 100, 'session_token': token}).status_code == 400
    row = database.query(GameSession).first(); row.user_id = user.id; row.expires_at = datetime.now(timezone.utc)-timedelta(seconds=1); database.commit()
    assert client.post('/api/v1/games/snake/score', json={'score': 100, 'session_token': token}).status_code == 400
    assert client.post('/api/v1/games/snake/score', json={'score': 100, 'session_token': token, 'user_id': other.id}).status_code == 422


def test_equal_score_rank_matches_leaderboard_and_no_false_record(database):
    first = _user(database, 'First'); second = _user(database, 'Second')
    client = _client(database, first)
    assert client.post('/api/v1/games/snake/score', json={'score': 100, 'session_token': _session(database, first)}).json()['new_high_score'] is True
    app.dependency_overrides[require_user] = lambda: second
    token = _session(database, second, token='second-tie-session-token-12345678901234567890')
    result = client.post('/api/v1/games/snake/score', json={'score': 100, 'session_token': token}).json()
    assert result['rank'] == 2 and result['new_high_score'] is False
    assert [r['player'] for r in result['leaders']] == ['First', 'Second']


def test_inactive_players_and_email_like_names_are_not_public(database):
    user = _user(database, 'Email'); user.display_name = 'private@example.com'
    inactive = _user(database, 'Inactive'); inactive.is_active = False
    database.add_all([GameScore(user_id=user.id, game_key='snake', best_score=1), GameScore(user_id=inactive.id, game_key='snake', best_score=900)])
    database.commit()
    rows = _client(database).get('/api/v1/games/snake/leaderboard').json()['leaders']
    assert rows == [{'rank': 1, 'player': 'Player', 'score': 1}]


def test_admin_filter_search_delete_and_missing_score(database):
    user = _user(database, 'Searchable')
    database.add_all([GameScore(user_id=user.id, game_key='snake', best_score=200), GameScore(user_id=user.id, game_key='movie-rush', best_score=50)])
    database.commit(); client = _client(database, admin=True)
    rows = client.get('/api/v1/admin/games/scores?game_key=snake&q=200').json()['scores']
    assert len(rows) == 1 and rows[0]['game_key'] == 'snake'
    assert len(client.get('/api/v1/admin/games/scores?q=Searchable').json()['scores']) == 2
    assert client.delete(f"/api/v1/admin/games/scores/{rows[0]['id']}").status_code == 200
    assert client.delete(f"/api/v1/admin/games/scores/{rows[0]['id']}").status_code == 404
    assert database.query(GameScore).count() == 1
    assert client.get('/api/v1/admin/games/scores?game_key=unknown').status_code == 404


def test_cross_origin_score_and_delete_are_rejected(database):
    user = _user(database, 'Origin'); client = _client(database, user, admin=True)
    headers = {'Origin': 'https://untrusted.invalid'}
    assert client.post('/api/v1/games/snake/score', json={'score': 1, 'session_token': 'x'*40}, headers=headers).status_code == 403
    assert client.delete('/api/v1/admin/games/scores/1', headers=headers).status_code == 403


def test_session_rate_limit(database):
    client = _client(database)
    responses = [client.post('/api/v1/games/snake/session') for _ in range(31)]
    assert responses[0].status_code == 200 and responses[-1].status_code == 429
    assert responses[0].json()['can_submit'] is False


def test_real_user_session_can_save_but_cannot_administer(database):
    user = _user(database, 'Authenticated'); client = _client(database)
    client.cookies.set(USER_COOKIE, create_user_session(user.id, user.auth_session_version))
    session = client.post('/api/v1/games/movie-rush/session').json()
    assert session['can_submit'] is True
    response = client.post('/api/v1/games/movie-rush/score', json={'session_token': session['session_token'], 'score': 5})
    assert response.status_code == 200 and response.json()['personal_best'] == 5
    assert client.get('/api/v1/admin/games/scores').status_code == 403
    assert client.delete('/api/v1/admin/games/scores/1').status_code == 403
