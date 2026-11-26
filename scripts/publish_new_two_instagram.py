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
logger = logging.getLogger("new_two_publisher")

NEW_POSTS = [
    {
        "movie_id": 47991,
        "title": "Pocket Novel",
        "file": "47991_pocket_novel_instagram.jpg",
        "year": "2026",
        "genres": ["Drama", "Thriller", "Crime"]
    },
    {
        "movie_id": 47809,
        "title": "Khosla Ka Ghosla 2",
        "file": "47809_khosla_ka_ghosla_2_instagram.jpg",
        "year": "2027",
        "genres": ["Comedy"]
    }
]

def format_caption(title: str, year: str, genres: list, movie_id: int) -> str:
    clean_title = re.sub(r"[^\w]", "", title)
    caption = f"🎬 {title} ({year})\n\n"
    caption += "📺 OTT Status: Coming Soon to Streaming\n"
    if genres:
        caption += f"🎭 Genres: {', '.join(genres)}\n"

    caption += f"\nTrack official digital release dates & verified streaming updates:\n👉 https://otttracker.in/movies/{movie_id}\n"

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

    results = []

    for idx, item in enumerate(NEW_POSTS, 1):
        mid = item["movie_id"]
        title = item["title"]
        year = item["year"]
        fname = item["file"]
        genres = item["genres"]

        movie = db.get(Movie, mid)
        if not movie:
            print(f"ERROR: Movie {mid} not found in DB!")
            continue

        # Check or create post candidate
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
            print(f"Post #{post.id} ({title}) already PUBLISHED: {post.permalink}")
            results.append({"post_id": post.id, "title": title, "status": "ALREADY_PUBLISHED", "permalink": post.permalink})
            continue

        caption = format_caption(title, year, genres, movie.id)
        img_url = f"https://otttracker.in/media/instagram/{fname}"
        print(f"[{idx}/{len(NEW_POSTS)}] Publishing Post #{post.id}: '{title}' ({img_url})...")

        # Step 1: Set isolated authorization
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
            publishing_policy.APPROVED_SINGLE_POST_ID = None

        if idx < len(NEW_POSTS):
            time.sleep(4)

    # Verify global lock
    try:
        publishing_policy.require_publishing_authorization(999999)
        print("\nWARNING: Global lock not restored!")
    except publishing_policy.InstagramPublishingDisabled:
        print("\nCONFIRMED: Global publishing lock is active (fail-closed).")

    print("\n" + "="*70)
    print("INSTAGRAM PUBLISHING SUMMARY FOR NEW RELEASES")
    print("="*70)
    for r in results:
        status_tag = f"SUCCESS: {r.get('permalink')}" if r["status"] in ("PUBLISHED", "ALREADY_PUBLISHED") else f"FAILED ({r.get('error')})"
        print(f"  Post #{r['post_id']}: {r['title']} -> {status_tag}")
    print("="*70)

    db.close()

if __name__ == "__main__":
    main()
