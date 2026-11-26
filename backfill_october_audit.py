import os
import sys
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, r"C:\Users\anadh\indian-ott-tracker\project")
from app.database.connection import get_db
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.instagram.publishing import create_post_candidate

from app.config.settings import settings
engine = create_engine("postgresql+psycopg://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@indian_ott_postgres:5432/ott_tracker")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

releases_data = [
    {"title": "Sardar 2", "platform": "Prime Video", "date": date(2026, 10, 1)},
    {"title": "#Love", "platform": "Netflix", "date": date(2026, 10, 2)},
    {"title": "Bethlehem Kudumba Unit", "platform": "JioHotstar", "date": date(2026, 10, 2)},
    {"title": "Eyes", "platform": "SonyLIV", "date": date(2026, 10, 9)},
    {"title": "Romanchakam", "platform": "Netflix", "date": date(2026, 10, 1)},
    {"title": "Mahendragiri Varahi", "platform": "Amazon Prime Video", "date": date(2026, 10, 2)}
]

def backfill():
    for rd in releases_data:
        # Get or create movie
        movie = db.query(Movie).filter(Movie.title == rd["title"]).first()
        if not movie:
            import random
            movie = Movie(
                title=rd["title"],
                tmdb_id=random.randint(900000, 999999),
                original_title=rd["title"],
                overview=f"Added during October 2026 audit.",
                status="Released",
                safety_public_visibility="FULL"
            )
            db.add(movie)
            db.commit()
            db.refresh(movie)
            
        # Add OTT
        existing_ott = db.query(OttAvailability).filter_by(
            movie_id=movie.id,
            provider=rd["platform"],
            country="IN",
            watch_type="subscription"
        ).first()
        
        if not existing_ott:
            ott = OttAvailability(
                movie_id=movie.id,
                provider=rd["platform"],
                country="IN",
                watch_type="subscription",
                ott_release_date=rd["date"],
                status="available",
                source_type="manual",
                verification_status="VERIFIED",
                manually_verified=True
            )
            db.add(ott)
            db.commit()
            db.refresh(ott)
        else:
            ott = existing_ott
            
        post = create_post_candidate(movie, ott, db)
        if post and post.status == "READY_FOR_REVIEW":
            print(f"Created Instagram candidate for {movie.title}")
            
    print("Done")

if __name__ == "__main__":
    backfill()
