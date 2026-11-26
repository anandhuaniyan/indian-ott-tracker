"""Disposable Games QA server. Run with python -m scripts.games_local_preview.

Only loopback, in-memory SQLite, fake users, real Games API/auth dependencies.
No app startup hooks, migrations, production DB, email, Redis or external calls.
The test identity endpoints are NOT included by app.main or production images.
"""
import os
import logging
from pathlib import Path
preview_port = int(os.environ.get('GAMES_PREVIEW_PORT', '8018'))
preview_frontend_port = int(os.environ.get('GAMES_PREVIEW_FRONTEND_PORT', '5188'))
preview_origin = f'http://127.0.0.1:{preview_frontend_port}'

# Override before importing application settings; do not inherit production .env.
os.environ.update(DATABASE_URL='sqlite://', REDIS_URL='redis://127.0.0.1:1/0',
                  ENVIRONMENT='test', SECRET_KEY='games-disposable-local-preview-only',
                  FRONTEND_ORIGINS=preview_origin, SITE_URL=preview_origin)

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database.base import Base
from app.database.connection import get_db
from app.models.community_rating import User
from app.core.user_auth import create_user_session, require_user, USER_COOKIE
from app.api.v1.games import router, admin_router
from app.api.v1 import games_multiplayer as room_transport
from app.core.multiplayer import ConnectionManager
from scripts.multiplayer_test_store import MemoryRoomStore

fixture_file = os.environ.get('GAMES_PREVIEW_SQLITE_FILE')
if fixture_file:
    fixture_path = Path(fixture_file).resolve()
    if not fixture_path.is_relative_to(Path(__file__).resolve().parents[1] / 'tmp'):
        raise RuntimeError('Disposable database must stay inside repository tmp')
    fixture_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine('sqlite:///' + fixture_path.as_posix(), connect_args={'check_same_thread': False, 'timeout': 30})
    @event.listens_for(engine, 'connect')
    def fixture_pragmas(connection, _):
        connection.execute('PRAGMA journal_mode=WAL')
        connection.execute('PRAGMA busy_timeout=30000')
    qa_log = logging.getLogger('games-release-qa')
    qa_log.addHandler(logging.FileHandler(fixture_path.with_suffix('.log'), encoding='utf-8'))
    qa_log.setLevel(logging.INFO)
else:
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    qa_log = logging.getLogger('games-release-qa')
Base.metadata.create_all(engine)
LocalSession = sessionmaker(bind=engine)
with LocalSession() as db:
    users = [User(id=1, email='player@local.invalid', password_hash='not-a-password', display_name='Local Player', is_active=True, role='USER'),
             User(id=2, email='admin@local.invalid', password_hash='not-a-password', display_name='Local Admin', is_active=True, role='ADMIN')]
    db.add_all([user for user in users if db.get(User, user.id) is None])
    db.commit()

def local_db():
    with LocalSession() as db:
        yield db

app = FastAPI(title='DISPOSABLE LOCAL GAMES QA')
@app.middleware('http')
async def capture_fixture_errors(request, call_next):
    try:
        response = await call_next(request)
        if response.status_code >= 500:
            qa_log.error('HTTP %s %s %s', response.status_code, request.method, request.url.path)
        return response
    except Exception:
        qa_log.exception('Unhandled fixture request %s %s', request.method, request.url.path)
        raise
app.dependency_overrides[get_db] = local_db
app.include_router(router)
app.include_router(admin_router)
local_rooms = ConnectionManager()
local_rooms.redis = MemoryRoomStore()
local_rooms._log_durable_match = lambda game: None
room_transport.manager = local_rooms
app.include_router(room_transport.router)
@app.post('/__games_test__/six/{key}/{difficulty}')
async def six_seat_fixture(key: str, difficulty: str):
    import secrets
    from app.core.games import create_game
    if key not in {'property-empire', 'five-lines', 'color-clash', 'reverse-chaos'} or difficulty not in {'Easy', 'Normal', 'Hard'}:
        raise HTTPException(404)
    code = ''.join(secrets.choice('23456789ABCDEFGHJKLMNPQRSTUVWXYZ') for _ in range(6))
    game = create_game(key, code, '1')
    game.add_player('1', 'Local Player')
    game.add_player('2', 'Local Admin')
    for seat in range(4):
        game.add_player(f'bot_release_{seat}', f'Computer {seat+1}', True, difficulty)
    await local_rooms.save_game(game)
    return {'room_code': code, 'seats': 6}
@app.get('/__games_test__/health')
def fixture_health():
    return {'pid': os.getpid(), 'sqlite': 'file-wal' if fixture_file else 'shared-single-connection',
            'production': False, 'connections': sum(len(room) for room in local_rooms.active_connections.values())}

@app.post('/__games_test__/disconnect/{room}/{player}')
async def disconnect_fixture_socket(room: str, player: str):
    sockets = [c['socket'] for c in local_rooms.active_connections.get(room, {}).values() if c['player_id'] == player]
    for socket in sockets:
        await socket.close(code=1012, reason='Isolated QA reconnect check')
    return {'closed': len(sockets)}
from scripts.multiplayer_motion_scenarios import register_motion_scenarios
register_motion_scenarios(app, local_rooms)

@app.get('/__games_test__', response_class=HTMLResponse)
def controls():
    return '''<h1>Disposable local Games QA</h1><p>In-memory SQLite only. No production connection.</p>
    <form method="post" action="/__games_test__/identity/player"><button>Play as local test player</button></form>
    <form method="post" action="/__games_test__/identity/admin"><button>Use local test admin</button></form>
    <form method="post" action="/__games_test__/identity/guest"><button>Play as guest</button></form>
    <a href="/games">Open Games</a>'''

@app.post('/__games_test__/identity/{role}')
def identity(role: str):
    if role not in {'player','admin','guest'}:
        raise HTTPException(404)
    response = RedirectResponse('/games', status_code=303)
    if role == 'guest':
        response.delete_cookie(USER_COOKIE)
    else:
        response.set_cookie(USER_COOKIE, create_user_session(2 if role == 'admin' else 1), httponly=True, samesite='lax')
    return response

@app.get('/api/v1/auth/me')
def me(user: User = Depends(require_user)):
    return {'id':user.id, 'display_name':user.display_name, 'role':user.role, 'support_eligible':False}

@app.get('/api/v1/site-settings')
def settings():
    return {}

# Optional production-bundle verification without a Vite HTTP/WebSocket proxy.
# This is a disposable fixture only; never imported by the production app.
fixture_dist = os.environ.get('GAMES_PREVIEW_DIST')
if fixture_dist:
    from starlette.staticfiles import StaticFiles
    from starlette.exceptions import HTTPException as StarletteHTTPException
    dist_path = Path(fixture_dist).resolve()
    if not dist_path.is_relative_to(Path(__file__).resolve().parents[1] / 'tmp') or not (dist_path / 'index.html').is_file():
        raise RuntimeError('QA production bundle must be an existing repository tmp/dist')
    class FixtureSPA(StaticFiles):
        async def get_response(self, path, scope):
            # Starlette's get_path uses Windows native separators on this host.
            path = path.replace('\\', '/').lstrip('/')
            try:
                return await super().get_response(path, scope)
            except StarletteHTTPException as error:
                # Never turn missing API/fixture/assets into successful HTML.
                if error.status_code != 404 or path.startswith(('api/', '__games_test__', 'assets/')) or '.' in path:
                    raise
                return await super().get_response('index.html', scope)
    app.mount('/', FixtureSPA(directory=dist_path, html=True), name='qa-production-dist')

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=preview_port)
