"""Debug script to understand vaazha query results."""
import sys
sys.path.insert(0, '/app')
sys.path.insert(0, '/app/tests')

from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.models.movie import Movie
from app.models.movie_metadata import (
    AlternativeTitle,
    Keyword,
    MovieCredit,
    MovieKeyword,
    Person,
)
from conftest import register_sqlite_trigram_similarity


def _movie(title, popularity, release_days=0):
    return Movie(
        tmdb_id=abs(hash(title)) % 1000000,
        title=title,
        release_date=date.today() + timedelta(days=release_days),
        original_language='ml',
        status='Released',
        popularity=popularity,
    )


def setup():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    register_sqlite_trigram_similarity(engine)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    return engine, session


def insert_fixture_data(session):
    vaazha = _movie('Vaazha', 90)
    vaazha_ii = _movie('Vaazha II', 40)
    vaazhai = _movie('Vaazhai', 30)
    aavesham = _movie('Aavesham', 20)
    aavesha = _movie('Aavesha', 15)
    premam = _movie('Premam', 10)
    commandovin = _movie('Commandovin Love Story', 5)
    chuttalabbai = _movie('Chuttalabbai', 4)
    alternate = _movie('Alternate Veethi', 50)
    leaky = _movie('Leaky Film', 60)
    ninety_six = _movie('96', 70)
    lionheart = _movie('Lionheart', 1)
    fillers = [_movie(f'Filler {i:02d}', i) for i in range(1, 41)]
    session.add_all([vaazha, vaazha_ii, vaazhai, aavesham, aavesha, premam, commandovin, chuttalabbai, alternate, leaky, ninety_six, lionheart, *fillers])
    janaki = Person(tmdb_id=51199, name='Vaazhai Janaki', known_for_department='Acting')
    session.add_all([janaki, Person(tmdb_id=1, name='Random Someone')])
    session.flush()
    session.add_all([
        MovieCredit(movie_id=commandovin.id, person_id=janaki.id, credit_type='cast', character='Hero'),
        AlternativeTitle(movie_id=chuttalabbai.id, title='Unakkaaga Vaazha Ninaikkiren', country='IN'),
        AlternativeTitle(movie_id=chuttalabbai.id, title='Unakkaga Vazha Ninaikkiren', country='IN'),
        AlternativeTitle(movie_id=alternate.id, title='Vaazha', country='IN'),
    ])
    keyword = Keyword(tmdb_id=999, name='vaazha')
    session.add(keyword)
    session.flush()
    for movie in (leaky, commandovin):
        session.add(MovieKeyword(movie_id=movie.id, keyword_id=keyword.id))
    session.commit()

    return session


def query_search(client, q):
    result = client.get(f'/api/v1/search?q={q}').json()
    titles = [item['title'] for item in result['movies']['items']]
    print(f'Query "{q}": total={result["movies"]["total"]}, titles={titles}')
    return result


if __name__ == '__main__':
    engine, session = setup()
    insert_fixture_data(session)

    def override():
        yield session

    app.dependency_overrides[get_db] = override
    client = TestClient(app)

    query_search(client, 'vaazha')
    query_search(client, 'vaazh')
    query_search(client, 'aavesham')
    query_search(client, 'aaveshm')

    # Debug: check raw UNION ALL results for vaazh
    from app.api.v1.public import _movie_search_subquery

    lower_term = 'vaazh'
    sq = _movie_search_subquery(lower_term, fuzzy=True)

    # Show all movies and their IDs
    all_movies = session.query(Movie.id, Movie.title).all()
    print(f'\nAll movies:')
    for m in all_movies:
        print(f'  id={m.id}, title={m.title}')

    # Check all movies in the union
    raw = session.query(sq).all()
    print(f'\nRaw deduped results for {lower_term}:')
    for row in raw:
        movie = session.query(Movie).filter_by(id=row.movie_id).first()
        print(f'  movie_id={row.movie_id} ({movie.title if movie else "unknown"}), score={row.relevance_score}, tier={row.match_tier}, source={row.match_source}')

    # Check canonical count
    canon_count = session.query(func.count()).select_from(sq).filter(
        sq.c.match_tier.in_(['exact', 'prefix']),
        sq.c.match_source.in_(['title', 'original']),
    ).scalar()
    print(f'Canonical strong count: {canon_count}')

    app.dependency_overrides.clear()
