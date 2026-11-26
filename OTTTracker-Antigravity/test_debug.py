import sys
sys.path.insert(0, '/app')

from sqlalchemy import create_engine, select, func, union_all, literal, cast, Integer, case
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database.base import Base
from app.models.movie import Movie
from app.api.v1.public import _movie_search_subquery, SEARCH_FUZZY_THRESHOLD
from tests.conftest import register_sqlite_trigram_similarity, _trigram_similarity

engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
register_sqlite_trigram_similarity(engine)
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()

from datetime import date, timedelta
def _m(title, pop, days=0):
    return Movie(tmdb_id=abs(hash(title)) % 1000000, title=title,
                 release_date=date.today() + timedelta(days=days),
                 original_language='ml', status='Released', popularity=pop)

vaazha = _m('Vaazha', 90)
vaazha_ii = _m('Vaazha II', 40)
vaazhai = _m('Vaazhai', 30)
aavesham = _m('Aavesham', 20)
aavesha = _m('Aavesha', 15)
session.add_all([vaazha, vaazha_ii, vaazhai, aavesham, aavesha])
session.flush()
session.commit()

# For query "vaazha":
sq = _movie_search_subquery('vaazha', True)
sql = str(select(sq.c.movie_id, sq.c.relevance_score, sq.c.match_tier, sq.c.match_source).compile(engine))
print("SQL for vaazha dedup:")
print(sql[:3000])
print()

result = session.execute(select(sq.c.movie_id, sq.c.relevance_score, sq.c.match_tier, sq.c.match_source)).all()
print("Dedup results for 'vaazha':")
for r in result:
    print(f"  {r}")
print()

# Now let's get the raw UNION ALL results
from app.models.movie_metadata import AlternativeTitle

lower_term = 'vaazha'
title_l = func.lower(Movie.title)
orig_l = func.lower(func.coalesce(Movie.original_title, ""))
prefix = '\\' + lower_term + '%'

branches = [
    select(Movie.id, literal(10000), literal('exact'), literal('title')).where(title_l == lower_term),
    select(Movie.id, literal(9500), literal('exact'), literal('original')).where(orig_l == lower_term),
    select(Movie.id, literal(9000), literal('exact'), literal('alt')).join(AlternativeTitle, AlternativeTitle.movie_id == Movie.id).where(func.lower(AlternativeTitle.title) == lower_term),
    select(Movie.id, literal(8000), literal('prefix'), literal('title')).where(title_l.like(prefix, escape='\\')),
    select(Movie.id, literal(7500), literal('prefix'), literal('original')).where(orig_l.like(prefix, escape='\\')),
]

title_sim = func.similarity(title_l, lower_term)
canonical_fuzzy_score = case(
    (title_sim > 0.65, 9100 + (title_sim - 0.65) * 500),
    else_=title_sim * 4990,
)
branches.append(
    select(Movie.id, cast(canonical_fuzzy_score, Integer), literal('fuzzy'), literal('title')).where(title_sim >= SEARCH_FUZZY_THRESHOLD)
)
origin_fuzzy_score = case(
    (func.similarity(orig_l, lower_term) > 0.65, 9100 + (func.similarity(orig_l, lower_term) - 0.65) * 500),
    else_=func.similarity(orig_l, lower_term) * 4990,
)
branches.append(
    select(Movie.id, cast(origin_fuzzy_score, Integer), literal('fuzzy'), literal('original')).where(func.similarity(orig_l, lower_term) >= SEARCH_FUZZY_THRESHOLD)
)

union_sq = union_all(*branches).subquery()
result_raw = session.execute(select(union_sq.c.movie_id, union_sq.c.relevance_score, union_sq.c.match_tier, union_sq.c.match_source)).all()
print("Raw UNION ALL results for 'vaazha':")
for r in result_raw:
    movie = session.get(Movie, r[0])
    print(f"  movie_id={r[0]} title={movie.title}, score={r[1]}, tier={r[2]}, source={r[3]}")

print()
print("Similarities:")
print(f"  sim('vaazha', 'vaazha') = {_trigram_similarity('vaazha', 'vaazha')}")
print(f"  sim('vaazha ii', 'vaazha') = {_trigram_similarity('vaazha ii', 'vaazha')}")
print(f"  sim('vaazhai', 'vaazha') = {_trigram_similarity('vaazhai', 'vaazha')}")
print(f"  sim('aavesham', 'vaazha') = {_trigram_similarity('aavesham', 'vaazha')}")
