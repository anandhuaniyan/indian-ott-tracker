import sys
import os

sys.path.append(os.getcwd())

from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from datetime import date

db = SessionLocal()
records = db.query(OttAvailability).join(Movie).filter(
    OttAvailability.ott_release_date >= date(2026, 9, 28), 
    OttAvailability.ott_release_date <= date(2026, 10, 31)
).order_by(OttAvailability.ott_release_date).all()

print("Releases found in DB for date range:")
for r in records:
    print(f"{r.movie.id} | {r.movie.title} | {r.movie.original_language} | {r.provider} | {r.ott_release_date} | {r.status} | {r.manually_verified}")
