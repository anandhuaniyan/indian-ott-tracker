"""Disposable Games QA server. Run with python -m scripts.games_local_preview.

Only loopback, in-memory SQLite, fake users, real Games API/auth dependencies.
No app startup hooks, migrations, production DB, email, Redis or external calls.
The test identity endpoints are NOT included by app.main or production images.
"""
import os
preview_port = int(os.environ.get('GAMES_PREVIEW_PORT', '8018'))
preview_frontend_port = int(os.environ.get('GAMES_PREVIEW_FRONTEND_PORT', '5188'))
preview_origin = f'http://127.0.0.1:{preview_frontend_port}'

# Override before importing application settings; do not inherit production .env.
os.environ.update(DATABASE_URL='sqlite://', REDIS_URL='redis://127.0.0.1:1/0',
                  ENVIRONMENT='test', SECRET_KEY='REPLACE_SECRET',
                  FRONTEND_ORIGINS=preview_origin, SITE_URL=preview_origin)

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import create_engine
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

engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
Base.metadata.create_all(engine)
LocalSession = sessionmaker(bind=engine)
with LocalSession() as db:
    db.add_all([User(id=1, email='player@local.invalid', password_hash='not-a-password', display_name='Local Player', is_active=True, role='USER'),
                User(id=2, email='admin@local.invalid', password_hash='not-a-password', display_name='Local Admin', is_active=True, role='ADMIN')])
    db.commit()

def local_db():
    with LocalSession() as db:
        yield db

app = FastAPI(title='DISPOSABLE LOCAL GAMES QA')
app.dependency_overrides[get_db] = local_db
app.include_router(router)
app.include_router(admin_router)
local_rooms = ConnectionManager()
local_rooms.redis = MemoryRoomStore()
local_rooms._log_durable_match = lambda game: None
room_transport.manager = local_rooms
app.include_router(room_transport.router)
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

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=preview_port)
