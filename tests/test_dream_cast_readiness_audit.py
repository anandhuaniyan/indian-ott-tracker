"""Readiness expectations: failures here identify release blockers, not accepted behavior."""
from test_dream_cast import client, login, create, BASE
from app.models.movie import Movie
from app.models.dream_cast import DreamCastReaction
import pytest
from test_dream_cast import proposal, ADMIN


def test_hidden_movie_suggestions_cannot_be_mutated_or_returned(client, database):
    login(client)
    suggestion = create(client).json()
    movie = database.get(Movie, 1)
    movie.safety_public_visibility = "HIDDEN"
    database.commit()
    assert client.get(f"{BASE}/movies/1").status_code == 404
    login(client, 802)
    response = client.put(f"{BASE}/suggestions/{suggestion['id']}/reaction", json={"value": 1})
    assert response.status_code == 404, f"Hidden-movie reaction returned {response.status_code} with public casting data"
    assert database.query(DreamCastReaction).count() == 0


def test_text_only_identity_cannot_vote_for_same_named_canonical_person(client):
    login(client)
    # A homonym is valid only when two distinct canonical people were selected.
    response = create(client, original_person_id=1, replacement_name="EXAMPLE ACTOR")
    assert response.status_code == 422


@pytest.mark.parametrize("visibility", ["HIDDEN", "INTERNAL", "UNAUTHORIZED", ""])
@pytest.mark.parametrize("identity", [None, 801, 802, 803])
def test_all_known_id_routes_deny_non_public_movie(client, database, visibility, identity):
    login(client)
    sid = create(client).json()["id"]
    first = client.get(f"{BASE}/movies/1?page_size=1").json()
    movie = database.get(Movie, 1)
    movie.safety_public_visibility = visibility
    database.commit()
    client.cookies.clear()
    if identity: login(client, identity)
    assert client.get(f"{BASE}/movies/1").status_code == 404
    for method, path, body in [
        ("post", f"{BASE}/movies/1", proposal()),
        ("put", f"{BASE}/suggestions/{sid}", proposal()),
        ("delete", f"{BASE}/suggestions/{sid}", None),
        ("put", f"{BASE}/suggestions/{sid}/reaction", {"value": 1}),
        ("post", f"{BASE}/suggestions/{sid}/reports", {"reason": "Report"}),
    ]:
        options = {"json": body} if body is not None else {}
        response = getattr(client, method)(path, **options)
        assert response.status_code == (404 if identity else 401), (method, path, response.text)
        assert "New Actor" not in response.text and "CinemaFan" not in response.text
    if identity == 803:
        assert client.get(ADMIN).json()["items"] == []
        assert client.get(f"{ADMIN}/users/801/activity").json()["submissions"] == 0
        assert client.put(f"{ADMIN}/{sid}", json={"reason": "Review", "hidden": False}).status_code == 404


@pytest.mark.parametrize("visibility", ["FULL", "DIRECT_ONLY"])
def test_existing_public_policy_remains_available(client, database, visibility):
    database.get(Movie, 1).safety_public_visibility = visibility
    database.commit()
    assert client.get(f"{BASE}/movies/1").status_code == 200
    login(client)
    assert create(client).status_code == 201
