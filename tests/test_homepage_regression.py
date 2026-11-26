from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.api.v1.public import home, _ordering, _page, _movie_query
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating


@pytest.mark.parametrize('sort', ['popular', 'popularity'])
def test_postgres_popularity_explicitly_places_null_last(sort):
    # SQLite DESC already puts NULL last and would miss the production bug.
    sql = str(select(Movie.id).order_by(_ordering(sort)).compile(dialect=postgresql.dialect()))
    assert 'movies.popularity DESC NULLS LAST' in sql


@pytest.mark.parametrize('language', [None, 'ml', 'ta', 'hi', 'en'])
def test_home_metadata_ranking_filters_and_view_more(database, language):
    database.query(Movie).update({Movie.safety_public_visibility: 'HIDDEN'})
    films = []
    for lang in ['ml', 'ta', 'hi', 'en']:
        for i in range(14):
            film = Movie(title=f'{lang} ranked {i}', original_language=lang,
                         popularity=100 - i, vote_count=10, poster_path=f'/poster-{lang}-{i}.jpg',
                         release_date=date(2026, 1, 2))
            film.ratings = [MovieRating(source='IMDb', rating=8.2, vote_count=100, status='AVAILABLE')]
            films.append(film)
        films.append(Movie(title=f'{lang} unranked', original_language=lang, popularity=None))
    films.append(Movie(title='No language research record', popularity=None))
    database.add_all(films)
    database.commit()
    before = database.query(Movie).count()
    payload = home(language=language, db=database)
    for rail in ['popular', 'trending']:
        rows = payload[rail]
        assert len(rows) == 12
        assert all(row['poster_path'] and row['release_date'] == date(2026, 1, 2) and row['rating'] == 8.2 for row in rows)
        assert all(row['popularity'] is not None for row in rows)
        assert [row['popularity'] for row in rows] == sorted([row['popularity'] for row in rows], reverse=True)
        if language:
            assert all(row['language'] == language for row in rows)
    query = _movie_query(database)
    if language:
        query = query.filter(Movie.original_language == language)
    listing = _page(query, 'popularity', 1, 12)
    assert [row['id'] for row in listing['items']] == [row['id'] for row in payload['popular']]
    assert database.query(Movie).count() == before
    assert any(row['title'].endswith('unranked') or row['title'] == 'No language research record' for row in _page(query, 'popularity', 1, 100)['items'])


def test_popularity_ties_zero_and_missing_votes(database):
    database.query(Movie).update({Movie.safety_public_visibility: 'HIDDEN'})
    rows = [Movie(title=title, popularity=popularity, vote_count=votes) for title, popularity, votes in [
        ('unknown', None, 1000), ('zero', 0, None), ('no votes', 5, None), ('votes', 5, 10), ('tie', 5, 10)]]
    database.add_all(rows)
    database.commit()
    assert [row['title'] for row in home(db=database)['popular']] == ['tie', 'votes', 'no votes', 'zero', 'unknown']
