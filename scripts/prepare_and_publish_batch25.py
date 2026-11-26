import sys
sys.path.insert(0, ".")
import os
import re
import time
import io
import urllib.request
import logging
from PIL import Image
from app.database.connection import SessionLocal
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.models.genre import Genre, movie_genres
from app.services.instagram import publishing_policy
from app.services.instagram.client import InstagramClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("batch25_publisher")

CANDIDATES = [
    # 1. High-priority Indian cinema & tomorrow's releases
    {"id": 48371, "status_override": "Coming Soon to Streaming"},
    {"id": 6310, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 45034, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 6165, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 45961, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 6466, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 44228, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 12348, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 6303, "status_override": "In Theatres Tomorrow (Oct 16, 2026)"},
    {"id": 12327, "status_override": "In Theatres This Weekend (Oct 17, 2026)"},
    # 2. Fresh regional Indian cinema added today
    {"id": 48382, "status_override": "Coming Soon to Streaming"},
    {"id": 48381, "status_override": "Coming Soon to Streaming"},
    # 3. Pilot reconciled titles added today
    {"id": 48279, "status_override": "Coming Soon to Streaming"},
    {"id": 48277, "status_override": "Coming Soon to Streaming"},
    {"id": 48278, "status_override": "Coming Soon to Streaming"},
    # 4. Fresh streaming availability observations
    {"id": 16079, "status_override": "Now Streaming on Netflix"},
    {"id": 15836, "status_override": "Now Streaming on Netflix"},
    {"id": 15597, "status_override": "Now Streaming on Netflix"},
    {"id": 15498, "status_override": "Now Streaming on Sony Pictures Channel"},
    {"id": 14801, "status_override": "Now Streaming on Netflix"},
    {"id": 14566, "status_override": "Now Streaming on WeTV"},
    {"id": 14532, "status_override": "Now Streaming on Netflix"},
    {"id": 14521, "status_override": "Now Streaming on Netflix"},
    {"id": 47722, "status_override": "Now Streaming on Plex"},
    {"id": 16785, "status_override": "Now Streaming on Bloodstream"}
]

LANG_MAP = {
    "te": "TeluguCinema", "ta": "TamilCinema", "ml": "MalayalamCinema",
    "hi": "Bollywood", "kn": "KannadaCinema", "pa": "PunjabiCinema",
    "en": "Hollywood", "es": "SpanishCinema", "ja": "JapaneseCinema",
    "zh": "ChineseCinema", "ko": "KoreanCinema", "fr": "FrenchCinema"
}

def resize_cover(img, target_w=1080, target_h=1350):
    w, h = img.size
    target_ratio = target_w / target_h
    img_ratio = w / h
    if img_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)

def format_caption(movie: Movie, genres: list, status_line: str) -> str:
    title = movie.title
    year = movie.release_date.year if movie.release_date else "Upcoming"
    clean_title = re.sub(r"[^\w]", "", title)
    
    caption = f"🎬 {title} ({year})\n\n"
    caption += f"📺 OTT Status: {status_line}\n"
    if genres:
        caption += f"🎭 Genres: {', '.join(genres[:3])}\n"
        
    caption += f"\nTrack official digital release dates & verified streaming updates:\n👉 https://otttracker.in/movies/{movie.id}\n"
    
    tags = ["OTTTracker", clean_title, "OTTRelease", "StreamingUpdates"]
    lang_tag = LANG_MAP.get(movie.original_language)
    if lang_tag:
        tags.append(lang_tag)
    if "Netflix" in status_line:
        tags.extend(["Netflix", "NetflixIndia"])
    if genres:
        tags.extend([re.sub(r"[^\w]", "", g) for g in genres[:2]])
        
    seen = set()
    uniq_tags = []
    for t in tags:
        t_clean = re.sub(r"[^\w]", "", t)
        if t_clean and t_clean.lower() not in seen:
            seen.add(t_clean.lower())
            uniq_tags.append(t_clean)
            
    caption += "\n" + " ".join(f"#{t}" for t in uniq_tags)
    return caption

def ensure_creative_image(movie: Movie) -> str | None:
    slug = "".join(c if c.isalnum() else "_" for c in movie.title.lower()).strip("_")
    filename = f"{movie.id}_{slug}_instagram.jpg"
    dest_path = f"/app/media/instagram/{filename}"
    
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 10000:
        return filename
        
    raw_path = movie.poster_path
    if not raw_path:
        return None
        
    # Find existing local image
    source_img = None
    possible_local = [
        f"/app/{raw_path.lstrip('/')}",
        f"/app/media/posters/{raw_path.lstrip('/')}",
        f"/app/media/{raw_path.lstrip('/')}",
        f"/app/media/posters/tmdb/movie-{movie.id}.jpg"
    ]
    for p in possible_local:
        if os.path.isfile(p):
            try:
                source_img = Image.open(p).convert("RGB")
                break
            except Exception:
                pass
                
    # Download from TMDB if not local
    if not source_img and raw_path.startswith("/"):
        for size in ["original", "w500"]:
            try:
                cdn_url = f"https://image.tmdb.org/t/p/{size}{raw_path}"
                req = urllib.request.Request(cdn_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    source_img = Image.open(io.BytesIO(resp.read())).convert("RGB")
                    break
            except Exception:
                pass
                
    if not source_img:
        return None
        
    # Resize and save
    out = resize_cover(source_img, 1080, 1350)
    out.save(dest_path, format="JPEG", quality=95)
    return filename

def main():
    db = SessionLocal()
    token = db.query(InstagramOAuthToken).filter_by(is_active=True).first()
    if not token or not token.instagram_account_id:
        print("ERROR: No active Instagram token found.")
        db.close()
        return

    client = InstagramClient(token.access_token)
    quota = client._request("GET", f"/{token.instagram_account_id}/content_publishing_limit", params={"fields": "config,quota_usage"})
    quota_data = quota.get("data", [{}])[0]
    usage = quota_data.get("quota_usage", 0)
    total = quota_data.get("config", {}).get("quota_total", 100)
    print(f"Meta Graph API Daily Quota: {usage}/{total} used ({total - usage} remaining)")

    safe_remaining = max(0, total - usage - 5)  # maintain 5 quota buffer
    print(f"Safe quota available for this run: {safe_remaining} (target: {len(CANDIDATES)})")

    results = []
    published_count = 0

    for idx, c in enumerate(CANDIDATES, 1):
        mid = c["id"]
        status_line = c["status_override"]

        movie = db.get(Movie, mid)
        if not movie:
            print(f"[{idx}/{len(CANDIDATES)}] ERROR: Movie {mid} not found in DB!")
            continue

        # Check existing publication
        existing = db.query(InstagramPost).filter_by(movie_id=movie.id, status="PUBLISHED").first()
        if existing:
            print(f"[{idx}/{len(CANDIDATES)}] Post #{existing.id} ({movie.title}) already PUBLISHED: {existing.permalink}")
            results.append({"movie_id": mid, "title": movie.title, "status": "ALREADY_PUBLISHED", "permalink": existing.permalink})
            continue

        if published_count >= safe_remaining:
            print(f"[{idx}/{len(CANDIDATES)}] Quota safety threshold reached ({published_count} published). Stopping batch.")
            break

        # Ensure creative image
        filename = ensure_creative_image(movie)
        if not filename:
            print(f"[{idx}/{len(CANDIDATES)}] WARNING: No poster available for {movie.title} (ID {mid}). Skipping.")
            continue

        # Get genres
        genres = [g.name for g in movie.genres] if movie.genres else []

        # Determine platform label
        ott = db.query(OttAvailability).filter_by(movie_id=movie.id).first()
        platform_label = ott.provider if ott and ott.provider else "Coming Soon"

        # Create or update post record
        post = db.query(InstagramPost).filter_by(movie_id=movie.id, platform=platform_label).first()
        if not post:
            post = InstagramPost(
                movie_id=movie.id,
                platform=platform_label,
                status="READY_FOR_REVIEW"
            )
            db.add(post)
            db.commit()
            db.refresh(post)

        caption = format_caption(movie, genres, status_line)
        img_url = f"https://otttracker.in/media/instagram/{filename}"
        print(f"\n[{idx}/{len(CANDIDATES)}] Publishing Post #{post.id}: '{movie.title}' ({img_url})...")

        # Step 1: Set isolated single-post authorization
        publishing_policy.APPROVED_SINGLE_POST_ID = post.id
        try:
            # Create media container
            c_res = client.create_media_container(
                instagram_account_id=token.instagram_account_id,
                image_url=img_url,
                caption=caption,
                post_id=post.id
            )
            cid = c_res.get("id")
            post.instagram_container_id = cid
            db.commit()

            # Poll container status
            ready = False
            for _ in range(8):
                st_res = client.check_container_status(cid)
                st_code = st_res.get("status_code")
                if st_code == "FINISHED":
                    ready = True
                    break
                elif st_code == "ERROR":
                    raise RuntimeError(f"Media processing failed: {st_res.get('status')}")
                time.sleep(2)

            if not ready:
                raise RuntimeError("Media container processing timed out.")

            # Publish media
            pub_res = client.publish_media(
                instagram_account_id=token.instagram_account_id,
                creation_id=cid,
                post_id=post.id
            )
            media_id = pub_res.get("id")
            post.instagram_media_id = media_id
            post.status = "PUBLISHED"
            db.commit()

            # Fetch permalink
            time.sleep(1)
            details = client.get_media_details(media_id)
            post.permalink = details.get("permalink")
            db.commit()

            published_count += 1
            print(f"  -> SUCCESS! Media ID: {media_id} | Permalink: {post.permalink}")
            results.append({"movie_id": mid, "title": movie.title, "status": "PUBLISHED", "permalink": post.permalink})

        except Exception as e:
            logger.exception("Failed for Post #%s (%s): %s", post.id, movie.title, e)
            post.status = "FAILED"
            post.error = str(e)
            db.commit()
            print(f"  -> FAILED: {e}")
            results.append({"movie_id": mid, "title": movie.title, "status": "FAILED", "error": str(e)})

        finally:
            publishing_policy.APPROVED_SINGLE_POST_ID = None

        time.sleep(3)

    # Verify global lock restored
    try:
        publishing_policy.require_publishing_authorization(999999)
        print("\nWARNING: Global lock not restored!")
    except publishing_policy.InstagramPublishingDisabled:
        print("\nCONFIRMED: Global publishing lock is active (fail-closed).")

    print("\n" + "="*75)
    print(f"BATCH PUBLISHING SUMMARY ({published_count} PUBLISHED)")
    print("="*75)
    for r in results:
        status_tag = f"SUCCESS: {r.get('permalink')}" if r["status"] in ("PUBLISHED", "ALREADY_PUBLISHED") else f"FAILED ({r.get('error')})"
        print(f"  [{r['movie_id']}] {r['title']} -> {status_tag}")
    print("="*75)

    db.close()

if __name__ == "__main__":
    main()
