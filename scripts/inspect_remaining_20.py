import glob, os, re
from app.database.connection import SessionLocal
from app.models.movie import Movie

db = SessionLocal()
files = sorted(glob.glob("social_automation/social_creatives/instagram/*.jpg"))

posted_files = {
    "12388_zakir_khan__papa_yaar_instagram.jpg",
    "12311_photographer_instagram.jpg",
    "12333_ameer_log_instagram.jpg",
    "12340_karmakhya_instagram.jpg",
    "12471_paris_cafe_instagram.jpg",
    "8909_temper_instagram.jpg",
    "6882_mr__perfect_instagram.jpg",
    "9304_devi_l_instagram.jpg",
    "7008_dum_maaro_dum_instagram.jpg",
    "7959_inkaar_instagram.jpg",
    "12967_demon_slayer__kimetsu_no_yaiba_infinity_castle_instagram.jpg",
    "12509_avatar_aang__the_last_airbender_instagram.jpg",
    "12510_the_death_of_robin_hood_instagram.jpg",
    "158_Pallichattambi_instagram.jpg",
    "10575_Odiyan_instagram.jpg",
    "6449_Drishyam_The_Conclusion_instagram.jpg",
    "22004_Marshall_instagram.jpg",
    "6316_romanchakam_instagram.jpg"
}

remaining = []
for f in files:
    fn = os.path.basename(f)
    if fn in posted_files:
        continue
    match = re.match(r"^(\d+)_(.+)_instagram\.jpg$", fn)
    if not match: continue
    mid = int(match.group(1))
    m = db.get(Movie, mid)
    if not m:
        m = db.query(Movie).filter_by(tmdb_id=mid).first()
    title = m.title if m else match.group(2).replace("_", " ").title()
    movie_id = m.id if m else None
    genres = [g.name for g in m.genres] if m and m.genres else []
    remaining.append({
        "filename": fn,
        "parsed_id": mid,
        "movie_id": movie_id,
        "title": title,
        "genres": genres
    })

print(f"Total remaining to publish: {len(remaining)}")
for idx, r in enumerate(remaining, 1):
    print(f"{idx:2d}. Title: '{r['title']}' | DB ID: {r['movie_id']} | File: {r['filename']} | Genres: {r['genres']}")
db.close()
