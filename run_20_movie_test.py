#!/usr/bin/env python
"""20-movie IMDb identity resolution test."""

import os
import sys
import re
import json
from datetime import datetime

# Add the app directory to the path
sys.path.insert(0, '/app')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId
from app.services.tmdb.movie_service import TMDbMovieService
import requests

# Load environment variables from .env if needed
from dotenv import load_dotenv
load_dotenv()

TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')
OMDB_API_KEYS = os.getenv('OMDB_API_KEYS', '').split(',')
OMDB_API_KEY = OMDB_API_KEYS[0] if OMDB_API_KEYS else None

if not TAVILY_API_KEY:
    print("WARNING: TAVILY_API_KEY not set, web search will be skipped")
if not OMDB_API_KEY:
    print("WARNING: OMDB_API_KEY not set, verification will be limited")

IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')
OMDB_URL = 'http://www.omdbapi.com/'

db = SessionLocal()
tmdb = TMDbMovieService()

def get_from_tmdb(tmdb_id):
    """Get IMDb ID from TMDB external IDs."""
    try:
        external_ids = tmdb.get_movie_external_ids(tmdb_id)
        if external_ids and 'imdb_id' in external_ids:
            imdb_id = external_ids['imdb_id']
            if IMDB_ID_PATTERN.match(imdb_id):
                return imdb_id
    except Exception as e:
        print(f"    TMDB external IDs error: {e}")
    return None

def search_tavily(query, max_results=5):
    """Search using Tavily API."""
    if not TAVILY_API_KEY:
        return []
    try:
        response = requests.post(
            'https://api.tavily.com/search',
            json={
                'api_key': TAVILY_API_KEY,
                'query': query,
                'max_results': max_results,
                'search_depth': 'advanced',
                'include_answer': False,
                'include_raw_content': False,
            },
            timeout=10
        )
        if response.status_code == 200:
            return response.json().get('results', [])
    except Exception as e:
        print(f"    Tavily search error: {e}")
    return []

def extract_imdb_id_from_text(text):
    """Extract IMDb ID from text."""
    matches = re.findall(r'(tt\d{7,10})', text)
    for match in matches:
        if IMDB_ID_PATTERN.match(match):
            return match
    return None

def verify_imdb_id(imdb_id, title, year):
    """Verify IMDb ID matches title and year using OMDb."""
    if not OMDB_API_KEY:
        return False, None, None
    try:
        params = {
            'i': imdb_id,
            'apikey': OMDB_API_KEY,
            'plot': 'short'
        }
        response = requests.get(OMDB_URL, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('Response') == 'True':
                omdb_title = data.get('Title', '').strip()
                omdb_year = data.get('Year', '')
                # Extract year from Year field (could be "2020" or "2020–2022")
                omdb_year_match = re.search(r'\d{4}', omdb_year)
                omdb_year_num = int(omdb_year_match.group()) if omdb_year_match else None
                
                # Check title similarity (simple: ignore case, punctuation, extra spaces)
                def normalize(s):
                    return re.sub(r'[^\w\s]', '', s.lower()).strip()
                
                title_match = normalize(omdb_title) == normalize(title)
                year_match = (omdb_year_num == year) if year and omdb_year_num else False
                
                # Also check if title contains the search title (for remakes, etc.)
                if not title_match:
                    # Check if normalized title contains normalized search title or vice versa
                    if normalize(title) in normalize(omdb_title) or normalize(omdb_title) in normalize(title):
                        title_match = True
                
                confidence = 'high' if (title_match and year_match) else 'medium' if title_match else 'low'
                return title_match and year_match, omdb_title, omdb_year_num, confidence, data.get('imdbRating'), data.get('imdbVotes')
    except Exception as e:
        print(f"    OMDb verification error: {e}")
    return False, None, None, None, None, None

def get_imdb_rating_from_db(movie_id):
    """Get IMDb rating from our movie_ratings table."""
    rating_obj = db.query(MovieRating).filter(
        MovieRating.movie_id == movie_id,
        func.lower(MovieRating.source) == 'imdb'
    ).first()
    if rating_obj:
        return rating_obj.rating, rating_obj.vote_count
    return None, None

def main():
    print("=== DATABASE STATE VERIFICATION ===\n")
    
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
    
    print(f"TOTAL_MOVIES: {total_movies}")
    print(f"WITH_VALID_IMDB_ID: {with_imdb_id}")
    print(f"WITH_IMDB_RATING: {with_imdb_rating}")
    print(f"WITHOUT_VALID_IMDB_ID: {without_imdb_id}")
    print(f"VALID_IMDB_ID_BUT_UNRATED (in our dataset): {valid_id_missing_rating}")
    print(f"MISSING_IMDB_ID_WITH_TMDB_ID: {without_imdb_id}")
    print(f"MISSING_IMDB_ID_WITHOUT_TMDB_ID: {db.query(func.count(Movie.id)).filter(Movie.tmdb_id.is_(None)).scalar()}")
    
    print("\n" + "="*60)
    print("=== 20-MOVIE IDENTITY RESOLUTION TEST ===\n")
    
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
        
        year = movie.release_date.year if movie.release_date else None
        title = movie.title
        original_title = movie.original_title
        lang = movie.original_language
        tmdb_id = movie.tmdb_id
        
        # Try to get IMDb ID from TMDB
        imdb_id = get_from_tmdb(tmdb_id)
        source = "TMDB external IDs"
        confidence = "high"
        match_evidence = ""
        
        if not imdb_id:
            # Try web search
            search_query = f'"{title}" {year} {lang} film movie site:imdb.com'
            print(f"    Searching: {search_query}")
            search_results = search_tavily(search_query, max_results=5)
            for result in search_results:
                content = result.get('content', '') + ' ' + result.get('title', '') + ' ' + result.get('url', '')
                imdb_id_candidate = extract_imdb_id_from_text(content)
                if imdb_id_candidate:
                    # Verify this candidate
                    verified, omdb_title, omdb_year, conf, rating, votes = verify_imdb_id(
                        imdb_id_candidate, title, year
                    )
                    if verified:
                        imdb_id = imdb_id_candidate
                        source = "Tavily web search"
                        confidence = conf
                        match_evidence = f"OMDb title: {omdb_title}, year: {omdb_year}"
                        break
                    else:
                        print(f"    Candidate {imdb_id_candidate} failed verification")
        
        if imdb_id:
            print(f"    FOUND IMDb ID: {imdb_id}")
            print(f"    Source: {source}")
            print(f"    Confidence: {confidence}")
            if match_evidence:
                print(f"    Evidence: {match_evidence}")
            
            # Check if we already have a rating for this movie in our database
            db_rating, db_votes = get_imdb_rating_from_db(movie.id)
            if db_rating is not None:
                print(f"    Existing IMDb rating in DB: {db_rating} ({db_votes} votes)")
                imdb_rating = db_rating
                votes = db_votes
                status = "RESOLVED_WITH_RATING"
            else:
                print(f"    No existing IMDb rating in DB")
                # Try to get rating from OMDb for the newly found IMDb ID
                if OMDB_API_KEY:
                    verified, omdb_title, omdb_year, conf, rating_str, votes_str = verify_imdb_id(
                        imdb_id, title, year
                    )
                    if rating_str and rating_str != 'N/A':
                        try:
                            imdb_rating = float(rating_str)
                            votes = int(votes_str.replace(',', '')) if votes_str and votes_str != 'N/A' else 0
                            status = "RESOLVED_WITH_RATING"
                        except:
                            imdb_rating = None
                            votes = None
                            status = "RESOLVED_BUT_UNRATED"
                    else:
                        imdb_rating = None
                        votes = None
                        status = "RESOLVED_BUT_UNRATED"
                else:
                    imdb_rating = None
                    votes = None
                    status = "RESOLVED_BUT_UNRATED"
            
            imdb_url = f"https://www.imdb.com/title/{imdb_id}/"
        else:
            print(f"    NO IMDb ID FOUND")
            imdb_id = ""
            imdb_url = ""
            match_evidence = ""
            confidence = "none"
            imdb_rating = None
            votes = None
            status = "NO_IMDB_RESULT"
        
        results.append({
            'movie_id': movie.id,
            'title': title,
            'original_title': original_title,
            'year': year,
            'language': lang,
            'tmdb_id': tmdb_id,
            'found_imdb_id': imdb_id,
            'imdb_url': imdb_url,
            'match_evidence': match_evidence,
            'confidence': confidence,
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
    with open('imdb_identity_test_results.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print("\nResults saved to imdb_identity_test_results.json")
    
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