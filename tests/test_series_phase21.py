"""Actual TV HTTP cursor contract, synthetic SQLite only; no external services."""
from test_series_phase2 import series_db, seeded, client
from app.models.series import SeriesSeason, SeriesEpisode


def test_spoiler_cursor_and_season_scopes_remain_enforced(client, seeded):
    db = seeded["db"]
    show = seeded["show"]
    season = SeriesSeason(tv_show_id=show.id, season_number=1, name="Synthetic next season", visibility="PUBLIC")
    db.add(season)
    db.flush()
    # Existing seeded season 0 already has episodes 1 and 2.
    first = seeded["episode"]
    for number in range(3, 62):
        db.add(SeriesEpisode(season_id=first.season_id, episode_number=number,
                             name=f"Synthetic {number}", overview="Synthetic spoiler", visibility="PUBLIC"))
    db.add(SeriesEpisode(season_id=season.id, episode_number=1, name="Other season", visibility="PUBLIC"))
    db.commit()
    path = f"/api/v1/series/{show.id}/seasons/0/episodes"
    initial = client.get(path, params={"limit": 24, "spoilers": False})
    assert initial.status_code == 200
    assert all(x["overview"] is None for x in initial.json()["items"])
    cursor = initial.json()["next_cursor"]
    second = client.get(path, params={"limit": 24, "spoilers": False, "cursor": cursor})
    assert second.status_code == 200 and second.json()["items"][0]["episode_number"] == 25
    assert client.get(path, params={"spoilers": True, "cursor": cursor}).status_code == 422
    assert client.get(f"/api/v1/series/{show.id}/seasons/1/episodes", params={"cursor": cursor}).status_code == 422
    revealed = client.get(path, params={"spoilers": True, "limit": 24})
    assert revealed.status_code == 200
    assert revealed.json()["items"][2]["overview"] == "Synthetic spoiler"
    assert client.get(path, params={"spoilers": True, "cursor": revealed.json()["next_cursor"]}).status_code == 200


def test_direct_episode_default_is_spoiler_safe(client, seeded):
    path = f'/api/v1/series/{seeded["show"].id}/seasons/0/episodes/1'
    hidden = client.get(path)
    revealed = client.get(path, params={"spoilers": True})
    assert hidden.status_code == revealed.status_code == 200
    assert hidden.json()["overview"] is None
    assert revealed.json()["overview"] == "Spoiler"
