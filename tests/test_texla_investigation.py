"""Offline SQLite/captured-provider qualification; no production connection or writes.

Proposal is compiled separately and never installed into application source.
"""
import copy
from datetime import date
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from sqlalchemy import func

from app.api.v1 import public
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId, MovieCredit, MovieRating
from app.models.ott_availability import OttAvailability
from app.services.deep_search import DeepSearchService
from app.services.movie_discovery import MovieDiscoveryService
from app.services.movie_metadata_service import MovieMetadataService
import app.services.movie_discovery as discovery

EVIDENCE = Path(__file__).resolve().parents[1] / 'ops/texla-investigation-20261017'

def payload():
    return copy.deepcopy(json.loads((EVIDENCE / 'tmdb-detail.json').read_text())['data'])

def stub(database):
    movie = Movie(id=47999, tmdb_id=1642924, title='Texla', safety_public_visibility='FULL')
    database.add(movie)
    database.commit()
    return movie

def search(database, q, language=None):
    return public.global_search(None, q=q, language=language, language_region='all', page=1, page_size=20, db=database)['movies']['items']

@pytest.mark.parametrize('query', ['Texla', 'texla', ' Texla ', 'Texl', 'Texlla'])
def test_sparse_record_is_found_without_language(database, monkeypatch, query):
    monkeypatch.setattr(public, 'limit', lambda *a: None)
    stub(database)
    assert 47999 in [x['id'] for x in search(database, query)]

def test_null_language_exclusion_and_targeted_metadata_repair(database, monkeypatch):
    monkeypatch.setattr(public, 'limit', lambda *a: None)
    m = stub(database)
    assert search(database, 'Texla', 'ta') == []
    assert 47999 not in [x['id'] for x in search(database, payload()['original_title'])]
    # Existing service internals, one SQLite transaction; avoid rating/OTT/media side effects.
    service = MovieMetadataService(database, cache_artwork=False, include_ott=False)
    p = payload()
    for key in ('runtime', 'budget', 'revenue', 'vote_average', 'vote_count'):
        p.pop(key, None)  # Provider zeros are not verified runtime/budget/rating.
    service._update_movie_scalars(m, p)
    service._upsert_external_ids(m, p['external_ids'])
    database.commit()
    assert [x['id'] for x in search(database, 'Texla', 'ta')] == [47999]
    assert [x['id'] for x in search(database, p['original_title'], 'ta')] == [47999]
    assert m.release_date is None and m.runtime_minutes is None
    assert m.tmdb_id == 1642924 and database.query(Movie).filter_by(tmdb_id=1642924).count() == 1
    assert database.query(ExternalId).filter_by(movie_id=47999, external_id='tt40240465').count() == 1
    ratings = database.query(MovieRating).filter_by(movie_id=47999).all()
    # Existing IMDb-ID helper creates an honest pending record, never a score.
    assert len(ratings) == 1 and ratings[0].source.lower() == 'imdb'
    assert ratings[0].rating is None
    assert database.query(OttAvailability).filter_by(movie_id=47999).count() == 0
    assert public._apply_filters(public._movie_query(database), q='Texla', year=2026).count() == 0

def test_deep_search_keeps_existing_identity(database, monkeypatch):
    stub(database)
    p = payload()
    class Client:
        def get(self, endpoint, **params):
            assert endpoint == '/search/movie'
            return {'page':1, 'total_pages':1, 'total_results':1, 'results':[p]}
    class Cache:
        def get(self, key): return None
        def setex(self, *a): pass
    service = DeepSearchService(database, client=Client(), cache=Cache())
    monkeypatch.setattr(service, 'configured', lambda: True)
    out = service.search_movies('Texla', language='ta')['results']
    assert len(out) == 1 and out[0]['local_movie_id'] == 47999 and out[0]['in_library']
    assert out[0]['release_date'] is None

def test_undated_movie_is_valid_if_discovery_reaches_it():
    assert MovieDiscoveryService._upcoming_rejection_reason(payload(), 'ta', 2026, {}) is None

def test_current_refresh_does_not_fill_language_alone(database):
    m = stub(database)
    m.poster_path = '/existing.jpg'; m.backdrop_path = '/existing-backdrop.jpg'
    def unexpected_fetch(ident):
        raise AssertionError('Current implementation unexpectedly repaired language')
    service = MovieDiscoveryService(database, tmdb=SimpleNamespace(get_rich_movie_details=unexpected_fetch))
    service._refresh_existing_upcoming(m, {'title':'Texla', 'original_language':'ta'}, 'ta')
    assert m.original_language is None

def test_regular_discovery_request_requires_dates():
    from app.services.tmdb.movie_service import TMDbMovieService
    calls = []
    service = TMDbMovieService.__new__(TMDbMovieService)
    service.client = SimpleNamespace(get=lambda endpoint, **params: calls.append((endpoint, params)))
    service.discover_movies_by_language_and_date_range('ta', date(2026,1,1), date(2026,12,31))
    endpoint, params = calls[0]
    assert endpoint == '/discover/movie' and params['with_original_language'] == 'ta'
    assert params['primary_release_date.gte'] == '2026-01-01'
    assert params['primary_release_date.lte'] == '2026-12-31'
    assert params['vote_count.gte'] == 0 and 'watch_region' not in params

@pytest.mark.parametrize('scenario', ['missing_language', 'complete', 'wrong_id', 'wrong_language', 'adult', 'video'])
def test_proposed_refresh_identity_guards(database, monkeypatch, scenario):
    m = stub(database)
    p = payload()
    m.poster_path = p['poster_path']; m.backdrop_path = p['backdrop_path']
    m.original_title = p['original_title']
    m.original_language = 'ta' if scenario == 'complete' else None
    database.commit()
    if scenario == 'wrong_id': p['id'] = 472053
    if scenario == 'wrong_language': p['original_language'] = 'en'
    if scenario in ('adult', 'video'): p[scenario] = True
    calls = []
    class Metadata:
        def __init__(self, db, **kwargs):
            assert kwargs == dict(cache_artwork=False, include_ott=False)
        def enrich_movie(self, movie, payload):
            calls.append(payload['id'])
            movie.original_language = payload['original_language']
    monkeypatch.setattr(discovery, 'MovieMetadataService', Metadata)
    monkeypatch.setattr(discovery, 'ReleaseStatusService', lambda db: SimpleNamespace(classify_movie=lambda movie: None))
    namespace = dict(vars(discovery))
    exec(compile((EVIDENCE / 'proposed_refresh.py').read_text(), 'proposed_refresh.py', 'exec'), namespace)
    service = MovieDiscoveryService(database, tmdb=SimpleNamespace(get_rich_movie_details=lambda ident: p), enqueue_imports=False, cache_artwork=False)
    namespace['_refresh_existing_upcoming'](service, m, {'title':'Texla', 'popularity':0.9933}, 'ta')
    assert calls == ([1642924] if scenario == 'missing_language' else [])
    assert database.query(Movie).filter_by(tmdb_id=1642924).count() == 1
    assert database.query(OttAvailability).filter_by(movie_id=47999).count() == 0
