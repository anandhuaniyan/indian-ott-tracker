import os
from sqlalchemy import create_engine, text
from app.config.settings import settings

# Use the existing secure configuration with the host-forwarded PostgreSQL port.
engine = create_engine(settings.DATABASE_URL.replace("@postgres:5432", "@localhost:5433"))
with engine.connect() as conn:
    # Total movies
    total = conn.execute(text('SELECT COUNT(*) FROM movies')).scalar()
    
    # Movies with valid IMDb ID in external_ids in external_ids
    with_imdb_id = conn.execute(text("""
        SELECT COUNT(DISTINCT movie_id) 
        FROM external_ids 
        WHERE provider = 'imdb' AND external_id ~ '^tt[0-9]{7,10}$'
    """)).scalar()
    
    # Movies without valid IMDb ID but with TMDB ID
    without_imdb_with_tmdb = conn.execute(text("""
        SELECT COUNT(*) 
        FROM movies 
        WHERE tmdb_id IS NOT NULL 
          AND id NOT IN (
              SELECT movie_id 
              FROM external_ids 
              WHERE provider = 'imdb' AND external_id ~ '^tt[0-9]{7,10}$'
          )
    """)).scalar()
    
    # Movies without valid IMDb ID (total)
    without_imdb_total = conn.execute(text("""
        SELECT COUNT(*) 
        FROM movies 
        WHERE id NOT IN (
            SELECT movie_id 
            FROM external_ids 
            WHERE provider = 'imdb' AND external_id ~ '^tt[0-9]{7,10}$'
        )
    """)).scalar()
    
    # Movies without valid IMDb ID and without TMDB ID
    without_imdb_without_tmdb = conn.execute(text("""
        SELECT COUNT(*) 
        FROM movies 
        WHERE tmdb_id IS NULL 
          AND id NOT IN (
              SELECT movie_id 
              FROM external_ids 
              WHERE provider = 'imdb' AND external_id ~ '^tt[0-9]{7,10}$'
          )
    """)).scalar()
    
    # Movies with IMDb rating
    with_imdb_rating = conn.execute(text("""
        SELECT COUNT(DISTINCT movie_id) 
        FROM movie_ratings 
        WHERE LOWER(source) = 'imdb'
    """)).scalar()
    
    # Missing IMDb rating (movies with IMDb ID but no rating in our movie_ratings table)
    missing_imdb_rating = with_imdb_id - with_imdb_rating
    
    print(f'TOTAL_MOVIES: {total}')
    print(f'WITH_VALID_IMDB_ID: {with_imdb_id}')
    print(f'WITHOUT_VALID_IMDB_ID: {without_imdb_total}')
    print(f'WITHOUT_VALID_IMDB_ID_WITH_TMDB_ID: {without_imdb_with_tmdb}')
    print(f'WITHOUT_VALID_IMDB_ID_WITHOUT_TMDB_ID: {without_imdb_without_tmdb}')
    print(f'WITH_IMDB_RATING: {with_imdb_rating}')
    print(f'MISSING_IMDB_RATING: {missing_imdb_rating}')
    print(f'VALID_IMDB_ID_BUT_UNRATED: (unknown, from previous session ~1,747)')
    print(f'MISSING_IMDB_ID_WITH_TMDB_ID: {without_imdb_with_tmdb}')
    print(f'MISSING_IMDB_ID_WITHOUT_TMDB_ID: {without_imdb_without_tmdb}')
    
    # Operation states for imdb_rating_enrichment
    imdb_enrichment_status = conn.execute(text("""
        SELECT status, processed, pending, last_progress, updated_at 
        FROM operation_states 
        WHERE operation_key = 'operations.imdb_rating_enrichment'
    """)).fetchone()
    if imdb_enrichment_status:
        print(f'IMDB_RATING_ENRICHMENT_STATUS: status={imdb_enrichment_status[0]}, processed={imdb_enrichment_status[1]}, pending={imdb_enrichment_status[2]}, last_progress={imdb_enrichment_status[3]}')
    else:
        print('IMDB_RATING_ENRICHMENT_STATUS: not found')
    
    # Check if imdb_identity_resolution operation exists
    imdb_identity_exists = conn.execute(text("""
        SELECT EXISTS (SELECT 1 FROM operation_states WHERE operation_key = 'operations.imdb_identity_resolution')
    """)).scalar()
    print(f'IMDB_IDENTITY_RESOLUTION_EXISTS: {imdb_identity_exists}')
    if imdb_identity_exists:
        imdb_identity_status = conn.execute(text("""
            SELECT status, processed, pending, last_progress, updated_at 
            FROM operation_states 
            WHERE operation_key = 'operations.imdb_identity_resolution'
        """)).fetchone()
        print(f'IMDB_IDENTITY_RESOLUTION_STATUS: status={imdb_identity_status[0]}, processed={imdb_identity_status[1]}, pending={imdb_identity_status[2]}, last_progress={imdb_identity_status[3]}')
    else:
        print('IMDB_IDENTITY_RESOLUTION_STATUS: not found (will be created)')
