# Local Dev Data Seeding Script for TV Series
import sys, os
from datetime import date, datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

dev_db_path = REPO_ROOT / "data" / "dev.db"
os.environ["DATABASE_URL"] = f"sqlite:///{dev_db_path.as_posix()}"

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app.database.base import Base
import app.models
from app.models.genre import Genre
from app.models.ott_platform import OttPlatform
from app.models.tv_show import TVShow
from app.models.series import (
    SeriesContentPolicy,
    SeriesSeason,
    SeriesEpisode,
    SeriesReleaseEvent,
    SeriesSubject,
    SeriesSourceAssertion,
)

engine = create_engine(f"sqlite:///{dev_db_path.as_posix()}")

@event.listens_for(engine, "connect")
def register_sqlite_functions(dbapi_connection, _):
    dbapi_connection.create_function("now", 0, lambda: datetime.now(timezone.utc).isoformat())

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
db = Session()

# Reset and re-seed series tables
for tbl in reversed(Base.metadata.sorted_tables):
    if "series" in tbl.name or "tv_" in tbl.name or tbl.name in ("ott_platforms", "genres"):
        db.execute(tbl.delete())
db.commit()

platforms = {
    "prime": OttPlatform(name="Amazon Prime Video", slug="amazon-prime-video", is_active=True),
    "netflix": OttPlatform(name="Netflix", slug="netflix", is_active=True),
    "sonyliv": OttPlatform(name="SonyLIV", slug="sonyliv", is_active=True),
    "hotstar": OttPlatform(name="JioCinema / Hotstar", slug="hotstar", is_active=True),
}
for p in platforms.values():
    db.add(p)
db.flush()

genres = {
    "action": Genre(name="Action & Adventure", slug="action-adventure"),
    "crime": Genre(name="Crime", slug="crime"),
    "drama": Genre(name="Drama", slug="drama"),
    "comedy": Genre(name="Comedy", slug="comedy"),
    "thriller": Genre(name="Thriller", slug="thriller"),
}
for g in genres.values():
    db.add(g)
db.flush()

shows_data = [
    {
        "tmdb_id": 92783,
        "name": "The Family Man",
        "original_name": "The Family Man",
        "overview": "A working man from the National Investigation Agency strives to protect the nation from terrorism while keeping his family safe from his secretive, high-pressure job.",
        "original_language": "hi",
        "first_air_date": date(2019, 9, 20),
        "genres": [genres["action"], genres["crime"], genres["drama"]],
        "provider": platforms["prime"],
        "poster_path": "/i0tPvhjAcGQc82q5vWb1oH3x0Jt.jpg",
        "backdrop_path": "/7aO5qZ7xG43Q0YqQ0c9eC0X0X0.jpg",
        "seasons": [
            {"number": 1, "name": "Season 1", "episodes": 10},
            {"number": 2, "name": "Season 2", "episodes": 9},
        ],
    },
    {
        "tmdb_id": 101290,
        "name": "Panchayat",
        "original_name": "Panchayat",
        "overview": "An engineering graduate takes up a low-paying job as a secretary in a remote rural village Panchayat office, navigating eccentric villagers and rural politics.",
        "original_language": "hi",
        "first_air_date": date(2020, 4, 3),
        "genres": [genres["comedy"], genres["drama"]],
        "provider": platforms["prime"],
        "poster_path": "/bQc82q5vWb1oH3x0Jti0tPvhjAc.jpg",
        "backdrop_path": "/Q0c9eC0X0X07aO5qZ7xG43Q0Yq.jpg",
        "seasons": [
            {"number": 1, "name": "Season 1", "episodes": 8},
            {"number": 2, "name": "Season 2", "episodes": 8},
            {"number": 3, "name": "Season 3", "episodes": 8},
        ],
    },
    {
        "tmdb_id": 204908,
        "name": "Farzi",
        "original_name": "Farzi",
        "overview": "A brilliant small-time artist creates the ultimate counterfeit currency note and finds himself pulled into a high-stakes cat-and-mouse game with a fiery task-force officer.",
        "original_language": "hi",
        "first_air_date": date(2023, 2, 10),
        "genres": [genres["crime"], genres["thriller"], genres["drama"]],
        "provider": platforms["prime"],
        "poster_path": "/54D3gX1sX5aY8qT2gR9vB4wK1zZ.jpg",
        "backdrop_path": "/xX0X07aO5qZ7xG43Q0YqQ0c9eC0.jpg",
        "seasons": [
            {"number": 1, "name": "Season 1", "episodes": 8},
        ],
    },
    {
        "tmdb_id": 84105,
        "name": "Mirzapur",
        "original_name": "Mirzapur",
        "overview": "A shocking incident at a wedding procession ignites a war between two families in the lawless city of Mirzapur, Purvanchal.",
        "original_language": "hi",
        "first_air_date": date(2018, 11, 16),
        "genres": [genres["action"], genres["crime"], genres["drama"]],
        "provider": platforms["prime"],
        "poster_path": "/rT3x0Jti0tPvhjAcGQc82q5vWb1.jpg",
        "backdrop_path": "/43Q0YqQ0c9eC0X0X07aO5qZ7xG4.jpg",
        "seasons": [
            {"number": 1, "name": "Season 1", "episodes": 9},
            {"number": 2, "name": "Season 2", "episodes": 10},
            {"number": 3, "name": "Season 3", "episodes": 10},
        ],
    },
    {
        "tmdb_id": 79352,
        "name": "Sacred Games",
        "original_name": "Sacred Games",
        "overview": "A troubled police officer in Mumbai receives an anonymous phone call from a notorious crime lord giving him 25 days to save the city.",
        "original_language": "hi",
        "first_air_date": date(2018, 7, 6),
        "genres": [genres["crime"], genres["drama"], genres["thriller"]],
        "provider": platforms["netflix"],
        "poster_path": "/aK1zZ54D3gX1sX5aY8qT2gR9vB4.jpg",
        "backdrop_path": "/qQ0c9eC0X0X07aO5qZ7xG43Q0Y.jpg",
        "seasons": [
            {"number": 1, "name": "Season 1", "episodes": 8},
            {"number": 2, "name": "Season 2", "episodes": 8},
        ],
    },
    {
        "tmdb_id": 204364,
        "name": "Suzhal: The Vortex",
        "original_name": "சுழல்: The Vortex",
        "overview": "In a small industrial town in Tamil Nadu, the disappearance of a young girl during an annual festival unravels dark secrets connecting the townspeople.",
        "original_language": "ta",
        "first_air_date": date(2022, 6, 17),
        "genres": [genres["crime"], genres["drama"], genres["thriller"]],
        "provider": platforms["prime"],
        "poster_path": "/vWb1oH3x0Jti0tPvhjAcGQc82q5.jpg",
        "backdrop_path": "/0c9eC0X0X07aO5qZ7xG43Q0YqQ.jpg",
        "seasons": [
            {"number": 1, "name": "Season 1", "episodes": 8},
        ],
    },
]

for s in shows_data:
    show = TVShow(
        tmdb_id=s["tmdb_id"],
        name=s["name"],
        original_name=s["original_name"],
        overview=s["overview"],
        original_language=s["original_language"],
        first_air_date=s["first_air_date"],
        poster_path=s["poster_path"],
        backdrop_path=s["backdrop_path"],
        genres=s["genres"],
        adult=False,
    )
    db.add(show)
    db.flush()
    
    db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))
    
    subj = SeriesSubject(tv_show_id=show.id)
    db.add(subj)
    db.flush()

    assertion = SeriesSourceAssertion(
        subject_id=subj.id,
        source="dev_fixture",
        source_url=f"https://api.themoviedb.org/3/tv/{show.tmdb_id}",
        external_key=str(show.tmdb_id),
        field_name="metadata",
        value={"name": show.name},
        observed_at=datetime.now(timezone.utc),
        payload_digest="0" * 64,
    )
    db.add(assertion)
    db.flush()

    for s_info in s["seasons"]:
        season = SeriesSeason(
            tv_show_id=show.id,
            season_number=s_info["number"],
            name=s_info["name"],
            episode_count=s_info["episodes"],
            visibility="PUBLIC",
        )
        db.add(season)
        db.flush()
        
        for ep_num in range(1, min(s_info["episodes"] + 1, 6)):
            ep = SeriesEpisode(
                season_id=season.id,
                episode_number=ep_num,
                name=f"Episode {ep_num}",
                visibility="PUBLIC",
            )
            db.add(ep)

    rel_event = SeriesReleaseEvent(
        subject_id=subj.id,
        event_key=f"rel_{show.id}",
        kind="STREAMING_RELEASE",
        country="IN",
        provider_id=s["provider"].id,
        year=s["first_air_date"].year,
        month=s["first_air_date"].month,
        day=s["first_air_date"].day,
        precision="DAY",
        state="CONFIRMED",
        is_current=True,
        accepted_assertion_id=assertion.id,
    )
    db.add(rel_event)

db.commit()
print("SUCCESS: Seeded shows:", [s["name"] for s in shows_data])
db.close()
