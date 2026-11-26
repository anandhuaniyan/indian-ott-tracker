import sys
sys.path.insert(0, ".")
import os
import re
import time
import logging
from app.database.connection import SessionLocal
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.models.movie import Movie
from app.services.instagram import publishing_policy
from app.services.instagram.client import InstagramClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("remaining_publisher")

REMAINING_ITEMS = [
    {"parsed_id": 12328, "title": "Comrade Kalyan", "file": "12328_Comrade_Kalyan_instagram.jpg", "genres": ["Romance", "Drama", "Action"]},
    {"parsed_id": 12386, "title": "Mysaa", "file": "12386_Mysaa_instagram.jpg", "genres": ["Drama", "Thriller", "Action"]},
    {"parsed_id": 1244523, "title": "Beware Boiuna", "file": "1244523_Beware_Boiuna_instagram.jpg", "genres": ["Thriller", "Horror"]},
    {"parsed_id": 1400837, "title": "Other Mommy", "file": "1400837_Other_Mommy_instagram.jpg", "genres": ["Horror"]},
    {"parsed_id": 1479690, "title": "RaftaaR", "file": "1479690_RaftaaR_instagram.jpg", "genres": ["Drama", "Action"]},
    {"parsed_id": 1547694, "title": "Maa Vande", "file": "1547694_Maa_Vande_instagram.jpg", "genres": ["Drama", "Action"]},
    {"parsed_id": 1598736, "title": "David Reddy", "file": "1598736_David_Reddy_instagram.jpg", "genres": ["Drama", "Thriller"]},
    {"parsed_id": 1642924, "title": "Texla", "file": "1642924_Texla_instagram.jpg", "genres": ["Drama", "Sci-Fi"]},
    {"parsed_id": 1790535, "title": "Chakkora Lunar Love Bird", "file": "1790535_Chakkora_Lunar_Love_Bird_instagram.jpg", "genres": ["Romance", "Drama"]},
    {"parsed_id": 40116, "title": "Resident Evil", "file": "40116_Resident_Evil_instagram.jpg", "genres": ["Sci-Fi", "Horror", "Adventure"]},
    {"parsed_id": 6166, "title": "OM Chapter 1: Udhiram - The Blood Wood", "file": "6166_OM_Chapter_1__Udhiram___The_Blood_Wood_instagram.jpg", "genres": ["Thriller", "Action"]},
    {"parsed_id": 6167, "title": "Jailer 2", "file": "6167_Jailer_2_instagram.jpg", "genres": ["Comedy", "Action"]},
    {"parsed_id": 6297, "title": "Sri Sri", "file": "6297_Sri_Sri_instagram.jpg", "genres": ["Romance", "Drama"]},
    {"parsed_id": 6304, "title": "Vayuputra", "file": "6304_Vayuputra_instagram.jpg", "genres": ["Drama", "Fantasy", "Action"]},
    {"parsed_id": 6307, "title": "Aadarsha Kutumbam House No: 47 - AK47", "file": "6307_Aadarsha_Kutumbam_instagram.jpg", "genres": ["Comedy", "Drama", "Family"]},
    {"parsed_id": 6437, "title": "Yeh Prem Mol Liya", "file": "6437_Yeh_Prem_Mol_Liya_instagram.jpg", "genres": ["Romance", "Drama", "Family"]},
    {"parsed_id": 6440, "title": "Ramayana", "file": "6440_Ramayana_instagram.jpg", "genres": ["Drama", "Fantasy", "Action"]},
    {"parsed_id": 6446, "title": "Bokshi", "file": "6446_Bokshi_instagram.jpg", "genres": ["Drama", "Horror"]},
    {"parsed_id": 6455, "title": "Udta Teer", "file": "6455_Udta_Teer_instagram.jpg", "genres": ["Comedy"]},
    {"parsed_id": 695821, "title": "Bouma", "file": "695821_Bouma_instagram.jpg", "genres": ["Drama", "Family"]},
]

def format_caption(title: str, genres: list, movie_id: int | None = None) -> str:
    clean_title = re.sub(r"[^\w]", "", title)
    caption = f"🎬 {title} (2026)\n\n"
    caption += "📺 OTT Status: Coming Soon to Streaming\n"
    if genres:
        caption += f"🎭 Genres: {', '.join(genres)}\n"

    if movie_id:
        caption += f"\nTrack official digital release dates & verified streaming updates:\n👉 https://otttracker.in/movies/{movie_id}\n"
    else:
        caption += "\nTrack official digital release dates & verified streaming updates:\n👉 https://otttracker.in\n"

    tags = ["OTTTracker", clean_title, "ComingSoon", "IndianCinema", "OTTRelease", "StreamingUpdates"]
    if genres:
        tags.extend([re.sub(r"[^\w]", "", g) for g in genres[:2]])
    caption += "\n" + " ".join(f"#{t}" for t in tags if t)
    return caption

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

    if total - usage < len(REMAINING_ITEMS):
        print(f"ERROR: Insufficient quota! Need: {len(REMAINING_ITEMS)}, Available: {total - usage}")
        db.close()
        return

    print(f"\nProcessing {len(REMAINING_ITEMS)} 'Coming Soon' Instagram posts...\n")
    results = []

    for idx, item in enumerate(REMAINING_ITEMS, 1):
        pid = item["parsed_id"]
        title = item["title"]
        fname = item["file"]
        genres = item["genres"]

        # Ensure Movie record exists
        movie = db.get(Movie, pid)
        if not movie:
            movie = db.query(Movie).filter_by(tmdb_id=pid).first()
        if not movie:
            movie = db.query(Movie).filter_by(title=title).first()
        if not movie:
            print(f"Creating stub Movie record for '{title}' (ID {pid})...")
            movie = Movie(
                title=title,
                tmdb_id=pid if pid > 50000 else None,
                overview=f"{title} is upcoming to streaming platforms."
            )
            db.add(movie)
            db.commit()
            db.refresh(movie)

        # Ensure InstagramPost candidate exists
        post = (
            db.query(InstagramPost)
            .filter_by(movie_id=movie.id, platform="Coming Soon")
            .first()
        )
        if not post:
            post = InstagramPost(
                movie_id=movie.id,
                platform="Coming Soon",
                status="READY_FOR_REVIEW"
            )
            db.add(post)
            db.commit()
            db.refresh(post)

        if post.status == "PUBLISHED":
            print(f"[{idx}/{len(REMAINING_ITEMS)}] Post #{post.id} ({title}) already PUBLISHED: {post.permalink}")
            results.append({"post_id": post.id, "title": title, "status": "ALREADY_PUBLISHED", "permalink": post.permalink})
            continue

        caption = format_caption(title, genres, movie.id)
        img_url = f"https://otttracker.in/media/instagram/{fname}"
        print(f"[{idx}/{len(REMAINING_ITEMS)}] Publishing Post #{post.id}: '{title}'...")

        # Step 1: Set isolated authorization
        publishing_policy.APPROVED_SINGLE_POST_ID = post.id
        try:
            # Create container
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
            for _ in range(6):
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

            # Publish
            pub_res = client.publish_media(
                instagram_account_id=token.instagram_account_id,
                creation_id=cid,
                post_id=post.id
            )
            media_id = pub_res.get("id")
            post.instagram_media_id = media_id
            post.status = "PUBLISHED"
            db.commit()

            # Fetch details
            time.sleep(1)
            details = client.get_media_details(media_id)
            post.permalink = details.get("permalink")
            db.commit()

            print(f"  -> SUCCESS! Media ID: {media_id} | Permalink: {post.permalink}")
            results.append({"post_id": post.id, "title": title, "status": "PUBLISHED", "media_id": media_id, "permalink": post.permalink})

        except Exception as e:
            logger.exception("Failed for Post #%s (%s): %s", post.id, title, e)
            post.status = "FAILED"
            post.error = str(e)
            db.commit()
            print(f"  -> FAILED: {e}")
            results.append({"post_id": post.id, "title": title, "status": "FAILED", "error": str(e)})

        finally:
            # Step 2: Immediately revoke authorization
            publishing_policy.APPROVED_SINGLE_POST_ID = None

        # Gentle pacing between posts (4 seconds)
        if idx < len(REMAINING_ITEMS):
            time.sleep(4)

    # Step 3: Verify global lock is restored
    try:
        publishing_policy.require_publishing_authorization(999999)
        print("\nWARNING: Global lock not restored!")
    except publishing_policy.InstagramPublishingDisabled:
        print("\nCONFIRMED: Global publishing lock is active (fail-closed).")

    # Step 4: Summary
    print("\n" + "="*70)
    print("INSTAGRAM 'COMING SOON' BATCH PUBLISHING SUMMARY")
    print("="*70)
    published_count = sum(1 for r in results if r["status"] in ("PUBLISHED", "ALREADY_PUBLISHED"))
    print(f"Total Processed: {len(results)} | Successful: {published_count} | Failed: {len(results) - published_count}\n")
    for r in results:
        status_tag = f"SUCCESS: {r.get('permalink')}" if r["status"] in ("PUBLISHED", "ALREADY_PUBLISHED") else f"FAILED ({r.get('error')})"
        print(f"  Post #{r['post_id']}: {r['title']} -> {status_tag}")
    print("="*70)

    db.close()

if __name__ == "__main__":
    main()
