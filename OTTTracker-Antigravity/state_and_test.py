#!/usr/bin/env python
"""Check state and run a 20-movie IMDb ID resolution test using only TMDB external IDs."""

import os
import sys
import re
from datetime import datetime

# Add the app directory to the path
sys.path.insert(0, '/app')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId
from app.services.tmdb.movie_service import TMDbMovieService

db = SessionLocal()
tmdb = TMDbMovieService()

def main():
    print("=== CURRENT STATE ===\n")
    
    # Total movies
    total_movies = db.query(func.count(Movie.id)).scalar()
    
    # Movies with valid IMDb ID
    with_imdb_id = db.query(func.count(func.distinct(Movie.id))).filter(
        Movie.id.in_(db.query(ExternalId.movie_id).filter(
            and_(
                ExternalId.provider == 'imdb',
                ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
            )
        ))
    ).scalar()
    
    # Movies with IMDb rating (case-insensitive)
    with_imdb_rating = db.query(func.count(func.distinct(MovieRating.movie_id))).filter(
        and_(
            func.lower(MovieRating.source) == 'imdb',
            MovieRating.rating.isnot(None),
            MovieRating.rating > 0,
            MovieRating.rating <= 10
        )
    ).scalar()
    
    # Movies without valid IMDb ID but with TMDB ID
    without_imdb_id = db.query(func.count(Movie.id)).filter(
        Movie.tmdb_id.isnot(None),
        ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
            and_(
                ExternalId.provider == 'imdb',
                ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
            )
        ))
    ).scalar()
    
    # Movies with valid IMDb ID but missing rating (in our dataset)
    valid_id_missing_rating = with_imdb_id - with_imdb_rating
    
    # Movies without TMDB ID
    without_tmdb_id = db.query(func.count(Movie.id)).filter(Movie.tmdb_id.is_(None)).scalar()
    
    print(f"TOTAL_MOVIES: {total_movies}")
    print(f"WITH_VALID_IMDB_ID: {with_imdb_id}")
    print(f"WITHOUT_VALID_IMDB_ID: {without_imdb_id}")
    print(f"WITHOUT_VALID_IMDB_ID_WITH_TMDB_ID: {without_imdb_id}")  # Because we already filtered for tmdb_id IS NOT NULL
    print(f"WITHOUT_VALID_IMDB_ID_WITHOUT_TMDB_ID: {without_tmdb_id}")
    print(f"WITH_IMDB_RATING: {with_imdb_rating}")
    print(f"MISSING_IMDB_RATING (movies with IMDb ID but no rating in our ratings): {valid_id_missing_rating}")
    print(f"VALID_IMDB_ID_BUT_UNRATED (from previous session ~1,747): {valid_id_missing_rating}")
    print(f"MISSING_IMDB_ID_WITH_TMDB_ID: {without_imdb_id}")
    print(f"MISSING_IMDB_ID_WITHOUT_TMDB_ID: {without_tmdb_id}")
    
    # Operation states
    from app.models.operation_state import OperationState
    imdb_enrichment = db.query(OperationState).filter(OperationState.name == 'operations.imdb_rating_enrichment').first()
    if imdb_enrichment:
        print(f"IMDB_RATING_ENRICHMENT_STATUS: status={imdb_enrichment.status}, processed={imdb_enrichment.processed_count}, pending={imdb_enrichment.total_count - imdb_enrichment.processed_count}, last_progress={imdb_enrichment.last_success_at}")
    else:
        print("IMDB_RATING_ENRICHMENT_STATUS: not found")
    
    imdb_identity = db.query(OperationState).filter(OperationState.name == 'operations.imdb_identity_resolution').first()
    if imdb_identity:
        print(f"IMDB_IDENTITY_RESOLUTION_STATUS: status={imdb_identity.status}, processed={imdb_identity.processed_count}, pending={imdb_identity.total_count - imdb_identity.processed_count}, last_progress={imdb_identity.last_success_at}")
    else:
        print("IMDB_IDENTITY_RESOLUTION_STATUS: not found (will be created)")
    
    print("\n" + "="*60)
    print("=== 20-MOVIE IDENTITY RESOLUTION TEST (TMDB ONLY) ===\n")
    
    # Select 20 movies: 5 from 2026, 5 from 2025, 5 from 2024, 5 from 2020-2023
    # Prefer ml, ta, te, hi, kn
    indian_languages = ['ml', 'ta', 'te', 'hi', 'kn']
    
    # Get movies without IMDb ID but with TMDB ID
    movies_query = db.query(Movie).filter(
        Movie.tmdb_id.isnot(None),
        ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
            and_(
                ExternalId.provider == 'imdb',
                ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
            )
        ))
    )
    
    # Get all candidates
    all_candidates = movies_query.all()
    print(f"Total candidates without IMDb ID: {len(all_candidates)}")
    
    # Group by year
    candidates_by_year = {}
    for m in all_candidates:
        year = m.release_date.year if m.release_date else 2028
        if year not in candidates_by_year:
            candidates_by_year[year] = []
        candidates_by_year[year].append(m)
    
    # Select movies
    selected = []
    target_years = [2026, 2025, 2024] + list(range(2020, 2024))  # 2020-2023
    
    for year in target_years:
        if year in candidates_by_year:
            # Sort by language preference (Indian languages first), then by tmdb_id descending
            year_movies = candidates_by_year[year]
            year_movies.sort(key=lambda m: (
                0 if m.original_language in indian_languages else 1,
                -m.tmdb_id if m.tmdb_id else 0
            ))
            # Take up to 5 from this year
            to_take = min(5, len(year_movies))
            selected.extend(year_movies[:to_take])
            if len(selected) >= 20:
                break
    
    # If we still need more, fill from any year
    if len(selected) < 20:
        for m in all_candidates:
            if m not in selected:
                selected.append(m)
                if len(selected) >= 20:
                    break
    
    selected = selected[:20]
    print(f"Selected {len(selected)} movies for test:")
    
    results = []
    for i, movie in enumerate(selected, 1):
        print(f"\n--- Movie {i}/20 ---")
        print(f"Movie_ID: {movie.id}")
        print(f"Title: {movie.title}")
        print(f"Original Title: {movie.original_title}")
        print(f"Year: {movie.release_date.year if movie.release_date else 'Unknown'}")
        print(f"Language: {movie.original_language}")
        print(f"TMDB_ID: {movie.tmdb_id}")
        
        # Try to get IMDb ID from TMDB
        imdb_id = None
        source = "TMDB external IDs"
        match_evidence = ""
        try:
            external_ids = tmdb.get_movie_external_ids(movie.tmdb_id)
            if external_ids and 'imdb_id' in external_ids:
                imdb_id_candidate = external_ids['imdb_id']
                if re.match(r'^tt\d{7,10}$', imdb_id_candidate):
                    imdb_id = imdb_id_candidate
                    match_evidence = "Found in TMDB external IDs"
                else:
                    print(f"    TMDB returned invalid IMDb ID format: {imdb_id_candidate}")
            else:
                print(f"    No IMDb ID in TMDB external IDs")
        except Exception as e:
            print(f"    Error fetching TMDB external IDs: {e}")
        
        if imdb_id:
            print(f"    FOUND IMDb ID: {imdb_id}")
            print(f"    Source: {source}")
            print(f"    Evidence: {match_evidence}")
            
            # Check if we already have a rating for this movie in our database
            db_rating_obj = db.query(MovieRating).filter(
                MovieRating.movie_id == movie.id,
                func.lower(MovieRating.source) == 'imdb'
            ).first()
            if db_rating_obj:
                print(f"    Existing IMDb rating in DB: {db_rating_obj.rating} ({db_rating_obj.vote_count} votes)")
                imdb_rating = db_rating_obj.rating
                votes = db_rating_obj.vote_count
                status = "RESOLVED_WITH_RATING"
            else:
                print(f"    No existing IMDb rating in DB")
                # We could try to get rating from OMDb, but for the test we'll just note it's unrated in our DB
                imdb_rating = None
                votes = None
                status = "RESOLVED_BUT_UNRATED"
            
            imdb_url = f"https://www.imdb.com/title/{imdb_id}/"
        else:
            print(f"    NO IMDb ID FOUND via TMDB")
            imdb_id = ""
            imdb_url = ""
            match_evidence = ""
            confidence = "none"
            imdb_rating = None
            votes = None
            status = "NO_IMDB_RESULT"
        
        results.append({
            'movie_id': movie.id,
            'title': movie.title,
            'original_title': movie.original_title,
            'year': movie.release_date.year if movie.release_date else None,
            'language': movie.original_language,
            'tmdb_id': movie.tmdb_id,
            'found_imdb_id': imdb_id,
            'imdb_url': imdb_url,
            'match_evidence': match_evidence,
            'confidence': 'high' if imdb_id else 'none',
            'imdb_rating': imdb_rating,
            'votes': votes,
            'status': status
        })
    
    # Summary
    print("\n" + "="*60)
    print("=== TEST RESULTS SUMMARY ===\n")
    resolved_with_rating = sum(1 for r in results if r['status'] == 'RESOLVED_WITH_RATING')
    resolved_unrated = sum(1 for r in results if r['status'] == 'RESOLVED_BUT_UNRATED')
    no_result = sum(1 for r in results if r['status'] == 'NO_IMDB_RESULT')
    ambiguous = sum(1 for r in results if r['status'] == 'AMBIGUOUS')  # we didn't use this
    
    print(f"RESOLVED_WITH_RATING: {resolved_with_rating}")
    print(f"RESOLVED_BUT_UNRATED: {resolved_unrated}")
    print(f"NO_IMDB_RESULT: {no_result}")
    print(f"AMBIGUOUS: {ambiguous}")
    
    # Detailed results
    print("\n=== DETAILED RESULTS ===")
    for r in results:
        print(f"Movie_ID: {r['movie_id']}")
        print(f"TITLE: {r['title']}")
        print(f"ORIGINAL_TITLE: {r['original_title']}")
        print(f"YEAR: {r['year']}")
        print(f"LANGUAGE: {r['language']}")
        print(f"TMDB_ID: {r['tmdb_id']}")
        print(f"FOUND_IMDB_ID: {r['found_imdb_id']}")
        print(f"IMDB_URL: {r['imdb_url']}")
        print(f"MATCH_EVIDENCE: {r['match_evidence']}")
        print(f"CONFIDENCE: {r['confidence']}")
        print(f"IMDB_RATING: {r['imdb_rating']}")
        print(f"VOTES: {r['votes']}")
        print(f"STATUS: {r['status']}")
        print("-" * 40)
    
    # Save results to file for reference
    import json
    with open('imdb_identity_test_results_tmdb_only.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print("\nResults saved to imdb_identity_test_results_tmdb_only.json")
    
    # Return whether we should continue (at least 8/20 resolved)
    resolved_total = resolved_with_rating + resolved_unrated
    if resolved_total >= 8:
        print(f"\nSUCCESS: {resolved_total}/20 movies resolved (>=8), continuing to production.")
        return True
    else:
        print(f"\nFAILURE: {resolved_total}/20 movies resolved (<8), stopping.")
        return False

if __name__ == '__main__':
    try:
        continue_to_production = main()
        sys.exit(0 if continue_to_production else 1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        db.close()