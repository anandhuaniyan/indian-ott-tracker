import os
import sys
sys.path.insert(0, ".")
import glob
import re
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.models.instagram import InstagramPost

def main():
    db = SessionLocal()
    files = glob.glob("social_automation/social_creatives/instagram/*.jpg")
    print(f"Total creative files found on disk: {len(files)}")

    candidates = []
    for f in sorted(files):
        fname = os.path.basename(f)
        match = re.match(r"^(\d+)_(.+)_instagram\.jpg$", fname)
        if not match:
            continue
        movie_id = int(match.group(1))
        movie = db.get(Movie, movie_id)
        if not movie:
            movie = db.query(Movie).filter_by(tmdb_id=movie_id).first()
        if not movie:
            print(f"File {fname}: No Movie record found for ID/TMDB_ID {movie_id}")
            continue
        
        ott_list = db.query(OttAvailability).filter_by(movie_id=movie.id).all()
        if not ott_list:
            print(f"File {fname}: Movie {movie.id} ('{movie.title}') has NO OTT availability records in DB")
            continue
            
        for ott in ott_list:
            existing_post = (
                db.query(InstagramPost)
                .filter_by(movie_id=movie.id, platform=ott.provider)
                .first()
            )
            candidates.append({
                "movie_id": movie.id,
                "tmdb_id": movie.tmdb_id,
                "title": movie.title,
                "file": fname,
                "provider": ott.provider,
                "date": str(ott.ott_release_date),
                "runtime": movie.runtime_minutes,
                "genres": [g.name for g in movie.genres] if movie.genres else [],
                "tagline": movie.tagline,
                "post_status": existing_post.status if existing_post else "NEW",
                "post_id": existing_post.id if existing_post else None,
            })

    print(f"\nCandidates with confirmed OTT availability in DB: {len(candidates)}")
    for i, c in enumerate(candidates, start=1):
        status_tag = f"[Post #{c['post_id']}: {c['post_status']}]" if c['post_id'] else "[New Candidate]"
        print(f"{i:2d}. Movie {c['movie_id']}: \"{c['title']}\" -> {c['provider']} ({c['date']}) {status_tag} (File: {c['file']})")

    db.close()

if __name__ == "__main__":
    main()
