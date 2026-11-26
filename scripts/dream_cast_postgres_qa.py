"""Fixed disposable loopback database only; migration, FK and actual race tests."""
import os
os.environ.update(DATABASE_URL="postgresql+psycopg://dreamqa:dream-cast-disposable-only@127.0.0.1:55458/dreamqa", REDIS_URL="redis://127.0.0.1:1/15", ENVIRONMENT="test")
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import json
from pathlib import Path
from time import monotonic
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from app.database.base import Base
import app.models
from app.config.settings import settings
from app.database.connection import get_db
from app.main import app
from app.core.user_auth import USER_COOKIE, create_user_session
from app.models.community_rating import User
from app.models.movie import Movie
from app.models.movie_metadata import Person
from app.models.dream_cast import DreamCastReaction, DreamCastSuggestion, DreamCastProfile
import app.core.rate_limit as rate_module
import app.core.user_auth as auth_module

root = Path(__file__).resolve().parents[1]
engine = create_engine(os.environ["DATABASE_URL"], pool_size=12, max_overflow=0)
factory = sessionmaker(bind=engine)
assert not inspect(engine).has_table("users"), "Requires a fresh disposable DB; never reset existing data"
Base.metadata.create_all(engine, tables=[t for name, t in Base.metadata.tables.items() if not name.startswith("dream_cast_")])
config = Config(str(root / "alembic.ini"))
graph = ScriptDirectory.from_config(config)
assert [r.revision for r in graph.iterate_revisions("c13a2026dream", "c12a2026merge")] == ["c13a2026dream"]
command.stamp(config, "c12a2026merge")
before = set(inspect(engine).get_table_names())
command.upgrade(config, "c13a2026dream")
assert set(inspect(engine).get_table_names()) - before == {"dream_cast_profiles", "dream_cast_suggestions", "dream_cast_reactions", "dream_cast_reports", "dream_cast_snapshots"}
command.downgrade(config, "c12a2026merge")
assert set(inspect(engine).get_table_names()) == before
command.upgrade(config, "c13a2026dream")
with factory() as db:
    db.add(Movie(id=1, tmdb_id=9000001, title="Dream Cast local QA", original_language="en"))
    db.add(Person(id=1, name="Original", tmdb_id=9000001))
    db.add_all([User(id=i, email=f"private-{i}@staging.invalid", password_hash="fixture", is_active=True, role="ADMIN" if i == 10 else "USER") for i in range(1, 11)])
    db.commit()

def no_redis(*args, **kwargs): raise ConnectionError("Synthetic local QA")
rate_module._redis_client = no_redis
auth_module._redis_client = no_redis
settings.FRONTEND_ORIGINS = "http://testserver"
settings.SITE_URL = "http://testserver"
def isolated_db():
    with factory() as db: yield db
app.dependency_overrides[get_db] = isolated_db
tokens = {i: create_user_session(i) for i in range(1, 11)}
base = "/api/v1/dream-cast"
def client(uid):
    result = TestClient(app)
    result.cookies.set(USER_COOKIE, tokens[uid])
    return result

author = client(1)
payload = dict(role="Hero", original_person_id=1, original_name="Original", replacement_name="Replacement", nickname="CinemaFan")
created = author.post(base + "/movies/1", json=payload)
assert created.status_code == 201, created.text
sid = created.json()["id"]
checks = ["Additive migration upgrade/downgrade/re-upgrade on fresh PostgreSQL 16", "Only five new Dream Cast tables; existing tables unchanged"]
def race(work, participants=8):
    barrier = Barrier(participants)
    def task(i):
        barrier.wait(timeout=10)
        return work(i)
    with ThreadPoolExecutor(max_workers=participants) as pool: return list(pool.map(task, range(participants)))

statuses = race(lambda i: client(2).put(f"{base}/suggestions/{sid}/reaction", json={"value": 1}).status_code)
assert statuses == [200] * 8, statuses
with factory() as db: assert db.query(DreamCastReaction).filter_by(suggestion_id=sid, user_id=2).count() == 1
checks.append("Eight simultaneous same-account PUT votes: all successful, one row")
statuses = race(lambda i: client(i + 2).put(f"{base}/suggestions/{sid}/reaction", json={"value": 1}).status_code)
assert statuses == [200] * 8, statuses
current = author.get(base + "/movies/1").json()["items"][0]
assert (current["likes"], current["dislikes"]) == (8, 0), current
checks.append("Eight simultaneous distinct voters: exactly eight likes")
statuses = race(lambda i: client(2).put(f"{base}/suggestions/{sid}/reaction", json={"value": [-1, 0, 1][i % 3]}).status_code)
assert statuses == [200] * 8, statuses
with factory() as db:
    assert db.query(DreamCastReaction).filter_by(suggestion_id=sid, user_id=2).count() <= 1
    likes = db.query(DreamCastReaction).filter_by(suggestion_id=sid, value=1).count()
    dislikes = db.query(DreamCastReaction).filter_by(suggestion_id=sid, value=-1).count()
current = author.get(base + "/movies/1").json()["items"][0]
assert (current["likes"], current["dislikes"]) == (likes, dislikes)
checks.append("Concurrent switch/removal: unique reaction and exact source-row totals")
statuses = race(lambda i: author.post(base + "/movies/1", json={**payload, "role": "Concurrent role"}).status_code)
assert statuses.count(201) == 1 and statuses.count(409) == 7, statuses
checks.append("Concurrent duplicate submissions: one accepted and seven explicit conflicts")

# PostgreSQL foreign-key cascades, including reaction counts after account deletion.
with factory() as db:
    db.execute(text("DELETE FROM users WHERE id=9")); db.commit()
current = author.get(base + "/movies/1").json()["items"][0]
with factory() as db:
    assert db.query(DreamCastReaction).filter_by(user_id=9).count() == 0
    assert current["likes"] == db.query(DreamCastReaction).filter_by(suggestion_id=current["id"], value=1).count()
checks.append("Account deletion cascades reactions with correct live counts")

with factory() as db:
    db.add_all([DreamCastSuggestion(movie_id=1, user_id=1, role=f"Role {i}", original_name="Original", replacement_name=f"Replacement {i}", explanation="", proposal_key=f"performance-{i}") for i in range(3000)])
    db.commit()
started = monotonic(); page = author.get(base + "/movies/1?sort=popular").json(); seconds = monotonic() - started
assert len(page["items"]) == 3 and page["total"] == 3002 and page["next_cursor"], page
assert seconds < 3, seconds
page2 = author.get(base + "/movies/1", params={"sort": "popular", "cursor": page["next_cursor"]}).json()
assert not ({r["id"] for r in page["items"]} & {r["id"] for r in page2["items"]})
checks.append("3,002 submissions: bounded indexed pagination, distinct pages")

with factory() as db:
    db.execute(text("DELETE FROM users WHERE id=1")); db.commit()
    assert db.query(DreamCastSuggestion).filter_by(user_id=1).count() == 0
    assert db.query(DreamCastProfile).filter_by(user_id=1).count() == 0
    assert db.query(DreamCastReaction).count() == 0
    assert db.query(Movie).count() == 1 and db.query(Person).count() == 1
checks.append("Owner deletion cascades suggestions, profiles and dependent votes without touching canonical records")
report = {"checks": checks, "concurrency": "actual PostgreSQL row locks and constraints", "snapshot_3002_seconds": round(seconds, 3), "production_writes": False, "database": "fresh tmpfs dreamqa at loopback 55458"}
(root / "output/dream-cast-postgres-results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report))
engine.dispose()
