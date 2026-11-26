import sys
sys.path.insert(0, ".")
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.models.instagram import InstagramPost
from app.services.instagram.publishing import create_post_candidate, format_caption

BATCH1_DEFINITIONS = [
    {"movie_id": 12388, "provider": "Netflix", "file": "12388_zakir_khan__papa_yaar_instagram.jpg"},
    {"movie_id": 12311, "provider": "Prime Video", "file": "12311_photographer_instagram.jpg"},
    {"movie_id": 12333, "provider": "Prime Video", "file": "12333_ameer_log_instagram.jpg"},
    {"movie_id": 12340, "provider": "Prime Video", "file": "12340_karmakhya_instagram.jpg"},
    {"movie_id": 12471, "provider": "Prime Video", "file": "12471_paris_cafe_instagram.jpg"},
]

def main():
    db = SessionLocal()
    print("=== PREPARING CURATED BATCH 1 (5 TITLES) ===")
    
    prepared = []
    for item in BATCH1_DEFINITIONS:
        mid = item["movie_id"]
        provider = item["provider"]
        fname = item["file"]
        
        movie = db.get(Movie, mid)
        if not movie:
            print(f"ERROR: Movie {mid} not found in DB!")
            continue
            
        ott = (
            db.query(OttAvailability)
            .filter_by(movie_id=mid, provider=provider)
            .first()
        )
        if not ott:
            ott = db.query(OttAvailability).filter_by(movie_id=mid).first()
            if not ott:
                print(f"ERROR: No OTT record for movie {mid}!")
                continue
            print(f"NOTE: Provider '{provider}' not exact match for movie {mid}, using '{ott.provider}'")
            
        post = create_post_candidate(movie, ott, db)
        caption = format_caption(movie, ott)
        image_url = f"https://otttracker.in/media/instagram/{fname}"
        
        prepared.append({
            "post_id": post.id,
            "movie_id": movie.id,
            "title": movie.title,
            "platform": post.platform,
            "status": post.status,
            "release_date": str(ott.ott_release_date),
            "image_url": image_url,
            "caption": caption
        })
        
    print(f"\nSuccessfully prepared {len(prepared)} candidates:\n")
    for idx, p in enumerate(prepared, 1):
        print(f"--- [#{idx}] Post ID {p['post_id']} | Movie {p['movie_id']}: {p['title']} ({p['platform']}) ---")
        print(f"Status: {p['status']}")
        print(f"Image: {p['image_url']}")
        print(f"Release Date: {p['release_date']}")
        print("Caption Preview:")
        print(p['caption'])
        print("-" * 60)
        
    db.close()

if __name__ == "__main__":
    main()
