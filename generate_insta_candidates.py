import os
import sys
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Setup Django/FastAPI environment path
sys.path.insert(0, r"C:\Users\anadh\indian-ott-tracker\project")

from app.database.connection import get_db
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.models.instagram import InstagramPost
from app.services.instagram.publishing import create_post_candidate

engine = create_engine("postgresql+psycopg://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5432/ott_tracker")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

def create_insta_candidates():
    print("Finding OTT releases in October 2026...")
    start_date = date(2026, 10, 1)
    end_date = date(2026, 10, 31)
    
    releases = db.query(OttAvailability).filter(
        OttAvailability.ott_release_date >= start_date,
        OttAvailability.ott_release_date <= end_date
    ).all()
    
    print(f"Found {len(releases)} OTT releases in October.")
    
    count = 0
    for release in releases:
        post = create_post_candidate(release.movie, release, db)
        if post and post.status == "READY_FOR_REVIEW":
            count += 1
            
    print(f"Created {count} new Instagram post candidates.")

if __name__ == "__main__":
    create_insta_candidates()
