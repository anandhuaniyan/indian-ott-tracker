"""Isolated HTTP/security tests; never use the production database or Redis."""
from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from app.main import app
from app.database.connection import get_db
from app.core.user_auth import USER_COOKIE, create_user_session
from app.models.community_rating import User
from app.models.movie import Movie
from app.models.movie_metadata import Person
from app.models.dream_cast import DreamCastSuggestion, DreamCastReaction, DreamCastSnapshot
from app.models.operations import AdminAuditLog

BASE = "/api/v1/dream-cast"
ADMIN = "/api/v1/admin/dream-cast"


@pytest.fixture
def client(database):
    for uid in (801, 802, 803):
        database.add(User(id=uid, email=f"private{uid}@example.invalid", display_name=f"private{uid}@example.invalid", password_hash="fixture", is_active=True, role="ADMIN" if uid == 803 else "USER"))
    database.commit()
    app.dependency_overrides[get_db] = lambda: database
    with TestClient(app) as result: yield result
    app.dependency_overrides.clear()


def login(client, uid=801):
    client.cookies.clear()
    client.cookies.set(USER_COOKIE, create_user_session(uid))


def proposal(**changes):
    return {"role": "Hero", "original_name": "Example Actor", "original_person_id": 1, "replacement_name": "New Actor", "nickname": "CinemaFan", "explanation": "A fresh interpretation", **changes}


def create(client, **changes):
    return client.post(f"{BASE}/movies/1", json=proposal(**changes))


def test_anonymous_writes_and_origin(client):
    assert client.get(f"{BASE}/movies/1").status_code == 200
    assert create(client).status_code == 401
    assert client.put(f"{BASE}/me", json={"nickname": "Fan"}).status_code == 401
    assert client.put(f"{BASE}/suggestions/1", json=proposal()).status_code == 401
    assert client.delete(f"{BASE}/suggestions/1").status_code == 401
    assert client.put(f"{BASE}/suggestions/1/reaction", json={"value": 1}).status_code == 401
    assert client.post(f"{BASE}/suggestions/1/reports", json={"reason": "Spam"}).status_code == 401
    login(client)
    assert client.post(f"{BASE}/movies/1", json=proposal(), headers={"Origin": "https://evil.invalid"}).status_code == 403
    assert client.get(ADMIN).status_code == 403


def test_create_edit_delete_and_privacy(client, database):
    login(client)
    default = client.get(f"{BASE}/me").json()["nickname"]
    assert default.startswith("MovieFan_") and "private" not in default and "@" not in default
    response = create(client)
    assert response.status_code == 201, response.text
    row = response.json()
    assert row["is_owner"] and row["nickname"] == "CinemaFan"
    assert "user_id" not in row and "email" not in row
    assert "private801" not in response.text
    assert client.put(f"{BASE}/me", json={"nickname": "ChangedFan"}).status_code == 200
    assert client.get(f"{BASE}/movies/1").json()["items"][0]["nickname"] == "ChangedFan"
    assert client.put(f"{BASE}/suggestions/{row['id']}", json=proposal(role="Uncredited passerby")).status_code == 200
    login(client, 802)
    assert client.put(f"{BASE}/suggestions/{row['id']}", json=proposal()).status_code == 403
    assert client.delete(f"{BASE}/suggestions/{row['id']}").status_code == 403
    login(client)
    assert client.delete(f"{BASE}/suggestions/{row['id']}").json()["deleted"]
    assert client.get(f"{BASE}/movies/1").json()["items"] == []


def test_hidden_movie_and_homonymous_people(client, database):
    movie = database.get(Movie, 2)
    movie.safety_public_visibility = "HIDDEN"
    database.add(Person(id=500, tmdb_id=500, name="Example Actor"))
    database.commit()
    assert client.get(f"{BASE}/movies/2").status_code == 404
    login(client)
    assert client.post(f"{BASE}/movies/2", json=proposal()).status_code == 404
    assert create(client, replacement_person_id=500).status_code == 201


@pytest.mark.parametrize("changes", [{"replacement_person_id": 1}, {"replacement_name": " example ACTOR "}, {"role": " "}, {"nickname": "someone@example.com"}, {"nickname": "Admin"}, {"nickname": "fuck"}, {"explanation": "<script>alert(1)</script>"}, {"explanation": "a" * 501}, {"role": "Hero\u202e"}, {"original_person_id": 9999}, {"user_id": 802}])
def test_validation(client, changes):
    login(client)
    assert create(client, **changes).status_code == 422


def test_actor_search_and_manual_role(client, database):
    data = client.get(f"{BASE}/people?q=Example").json()
    assert data["items"][0]["name"] and "department" in data["items"][0]
    assert client.get(f"{BASE}/people?q=%25%25").json()["items"] == []
    assert client.get(f"{BASE}/people?q=x").status_code == 422
    before = database.query(Person).count()
    login(client)
    assert create(client, original_person_id=None, original_name="Unknown extra", role="Uncredited guard").status_code == 201
    assert database.query(Person).count() == before
    assert client.post(f"{BASE}/movies/2", json=proposal()).status_code == 201
    assert client.post(f"{BASE}/movies/99999", json=proposal()).status_code == 404


def test_duplicates_preserve_attribution(client):
    login(client)
    first = create(client).json()
    assert create(client, role=" hero ", replacement_name="NEW ACTOR").status_code == 409
    login(client, 802)
    second = create(client, nickname="AnotherFan").json()
    assert second["id"] != first["id"] and second["proposal_key"] == first["proposal_key"]
    assert len(client.get(f"{BASE}/movies/1").json()["items"]) == 2


def test_vote_switch_remove_idempotency_and_edit_reset(client, database):
    login(client)
    row = create(client).json(); path = f"{BASE}/suggestions/{row['id']}/reaction"
    assert client.put(path, json={"value": 1}).status_code == 403
    login(client, 802)
    for value, totals in [(1, (1, 0)), (1, (1, 0)), (-1, (0, 1)), (0, (0, 0)), (1, (1, 0))]:
        response = client.put(path, json={"value": value})
        assert response.status_code == 200, response.text
        data = response.json(); assert (data["likes"], data["dislikes"]) == totals
    assert database.query(DreamCastReaction).count() == 1
    login(client)
    assert client.put(f"{BASE}/suggestions/{row['id']}", json=proposal(replacement_name="Different Actor")).json()["likes"] == 0


def test_database_vote_constraint(database):
    database.add(User(id=801, email="x@example.invalid", password_hash="fixture"))
    database.add(DreamCastSuggestion(id=900, user_id=801, movie_id=1, role="Hero", original_name="A", replacement_name="B", explanation="", proposal_key="key"))
    database.commit()
    database.add(DreamCastReaction(suggestion_id=900, user_id=801, value=1)); database.commit()
    database.add(DreamCastReaction(suggestion_id=900, user_id=801, value=-1))
    with pytest.raises(IntegrityError): database.commit()
    database.rollback()


def test_stable_pagination_sorting_and_expiry(client, database):
    login(client)
    ids = [create(client, role=f"Role {i}").json()["id"] for i in range(7)]
    first = client.get(f"{BASE}/movies/1?sort=popular").json()
    assert len(first["items"]) == 3 and first["next_cursor"]
    login(client, 802)
    assert client.put(f"{BASE}/suggestions/{ids[0]}/reaction", json={"value": 1}).status_code == 200
    assert client.get(f"{BASE}/movies/1?sort=popular").json()["items"][0]["id"] == ids[0]
    assert client.get(f"{BASE}/movies/1?sort=liked").json()["items"][0]["id"] == ids[0]
    assert client.get(f"{BASE}/movies/1?sort=newest").json()["items"][0]["id"] == ids[-1]
    seen = [x["id"] for x in first["items"]]; cursor = first["next_cursor"]
    while cursor:
        data = client.get(f"{BASE}/movies/1", params={"cursor": cursor}).json()
        seen.extend(x["id"] for x in data["items"]); cursor = data["next_cursor"]
    assert len(seen) == len(set(seen)) == 7 and set(seen) == set(ids)
    assert client.get(f"{BASE}/movies/1?page_size=100").status_code == 422
    assert client.get(f"{BASE}/movies/1?cursor=invalid").status_code == 422
    database.query(DreamCastSnapshot).update({DreamCastSnapshot.expires_at: datetime.now(timezone.utc) - timedelta(minutes=1)}); database.commit()
    assert client.get(f"{BASE}/movies/1", params={"cursor": first["next_cursor"]}).status_code == 410


def test_reports_moderation_activity_and_suspension(client, database):
    login(client); row = create(client).json()
    login(client, 802)
    path = f"{BASE}/suggestions/{row['id']}/reports"
    assert client.post(path, json={"reason": "Spam content"}).status_code == 201
    assert client.post(path, json={"reason": "Spam again"}).status_code == 409
    login(client, 803)
    assert client.get(f"{ADMIN}?reported=true&q=CinemaFan").json()["items"][0]["user_id"] == 801
    assert client.get(f"{ADMIN}/users/801/activity").json()["submissions"] == 1
    assert client.put(f"{ADMIN}/{row['id']}", json={"reason": "Inappropriate", "suspend_owner": True}).status_code == 200
    assert database.query(AdminAuditLog).filter_by(action="dream_cast_moderate").count() == 1
    assert client.get(f"{BASE}/movies/1").json()["items"] == []
    login(client); assert create(client, role="Other").status_code == 403
    login(client, 803)
    assert client.put(f"{ADMIN}/{row['id']}", json={"reason": "Appeal accepted", "hidden": False, "suspend_owner": False}).status_code == 200
    assert len(client.get(f"{BASE}/movies/1").json()["items"]) == 1


def test_rate_limit(client):
    login(client)
    statuses = [create(client, role=f"Role {i}").status_code for i in range(21)]
    assert statuses[:20] == [201] * 20 and statuses[-1] == 429


def test_snapshot_filters_deleted_entries_and_cache_privacy(client):
    login(client)
    ids = [create(client, role=f"Role {i}").json()["id"] for i in range(6)]
    response = client.get(f"{BASE}/movies/1")
    assert response.headers["cache-control"] == "no-store, private"
    cursor = response.json()["next_cursor"]
    assert client.delete(f"{BASE}/suggestions/{ids[0]}").status_code == 200
    page = client.get(f"{BASE}/movies/1", params={"cursor": cursor}).json()
    assert ids[0] not in [item["id"] for item in page["items"]]
    client.cookies.clear()
    anonymous = client.get(f"{BASE}/movies/1")
    assert "private801" not in anonymous.text
    assert all(not item["is_owner"] and item["my_reaction"] == 0 and "user_id" not in item for item in anonymous.json()["items"])


def test_popularity_penalizes_dislikes(client):
    login(client)
    first = create(client, role="First").json()["id"]
    second = create(client, role="Second").json()["id"]
    login(client, 802)
    client.put(f"{BASE}/suggestions/{second}/reaction", json={"value": -1})
    assert client.get(f"{BASE}/movies/1?sort=popular").json()["items"][0]["id"] == first
    login(client, 803)
    client.put(f"{BASE}/suggestions/{second}/reaction", json={"value": 1})
    # Net-score tie resolves by likes before recency.
    assert client.get(f"{BASE}/movies/1?sort=popular").json()["items"][0]["id"] == second
    assert client.put(f"{ADMIN}/{second}", json={"reason": "Review"}, headers={"Origin": "https://evil.invalid"}).status_code == 403
