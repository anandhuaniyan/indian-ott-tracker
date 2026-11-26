#!/usr/bin/env python3
"""Diagnostic script for search issues."""
import os, sys
sys.path.insert(0, '/app')
from app.db import SessionLocal
from app.models import Movie, AlternativeTitle
from sqlalchemy import func, text

db = SessionLocal()

# --- Query: xylophone ---
print("=== QUERY: xylophone ===")
term = "xylophone"

# Check movie 29503
m = db.query(Movie).filter(Movie.id == 29503).first()
print(f"Movie 29503: title={m.title!r}, original_title={m.original_title!r}")

# Alt titles for 29503
alts = db.query(AlternativeTitle.title).filter(AlternativeTitle.movie_id == 29503).all()
print(f"Alternative titles for 29503: {[a.title for a in alts]}")

# Similarity of title vs xylophone
sim_title = db.execute(text("SELECT similarity(lower(:title), :term)")).scalar()
print(f"sim(title, xylophone) = {sim_title}")

for a in alts:
    sim_alt = db.execute(
        text("SELECT similarity(lower(:title), :term)"),
        {"title": a.title, "term": term}
    ).scalar()
    print(f"  alt={a.title!r}, sim={sim_alt}")

# --- Query: avesham ---
print("\n=== QUERY: avesham ===")
term = "avesham"
# Find Aavesham
aavesham = db.query(Movie).filter(func.lower(Movie.title) == "aavesham").first()
print(f"Aavesham movie: id={aavesham.id if aavesham else None}, title={aavesham.title if aavesham else None}")

# Find Vedalam
vedalam = db.query(Movie).filter(func.lower(Movie.title) == "vedalam").first()
print(f"Vedalam movie: id={vedalam.id}, title={vedalam.title}")

# Alt titles for Vedalam
vedalam_alts = db.query(AlternativeTitle.title).filter(AlternativeTitle.movie_id == vedalam.id).all()
print(f"Vedalam alt titles: {[a.title for a in vedalam_alts]}")

# Similarity
if aavesham:
    sim = db.execute(text("SELECT similarity(lower(:t), :term)"), {"t": aavesham.title, "term": term}).scalar()
    print(f"sim('aavesham', 'avesham') = {sim}")

for a in vedalam_alts:
    sim = db.execute(text("SELECT similarity(lower(:t), :term)"), {"t": a.title, "term": term}).scalar()
    print(f"sim('{a.title}', 'avesham') = {sim}")

# --- Query: another woman ---
print("\n=== QUERY: another woman ===")
term = "another woman"
# Check for phrase matches
movies = db.query(Movie).filter(
    func.lower(Movie.title).like(f"%{term}%")
).all()
print(f"Title phrase matches: {[m.title for m in movies]}")
movies2 = db.query(Movie).filter(
    func.lower(func.coalesce(Movie.original_title, '')).like(f"%{term}%")
).all()
print(f"Original title phrase matches: {[m.title for m in movies2]}")

# Token-based
from sqlalchemy import and_
movies3 = db.query(Movie).filter(
    and_(
        func.lower(Movie.title).like("%another%"),
        func.lower(Movie.title).like("%woman%")
    )
).all()
print(f"Title all-tokens matches: {[m.title for m in movies3]}")

db.close()
