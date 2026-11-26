import sys
sys.path.insert(0, ".")
import os
import re
import json
import time
import logging
from datetime import datetime, timezone

from app.database.connection import SessionLocal
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.models.movie import Movie
from app.services.instagram import publishing_policy
from app.services.instagram.client import InstagramClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("repost_instagram")

MANIFEST_PATHS = [
    "social_automation/templated_creatives/repost_queue.json",
    "/app/media/instagram/repost_queue.json"
]

def main():
    manifest_path = None
    for p in MANIFEST_PATHS:
        if os.path.exists(p):
            manifest_path = p
            break

    if not manifest_path:
        print(f"ERROR: No manifest found in {MANIFEST_PATHS}!")
        return

    with open(manifest_path, "r", encoding="utf-8") as f:
        queue = json.load(f)

    db = SessionLocal()
    token = db.query(InstagramOAuthToken).filter_by(is_active=True).first()
    if not token or not token.instagram_account_id:
        print("ERROR: No active Instagram token found.")
        db.close()
        return

    client = InstagramClient(token.access_token)
    
    # Check Meta Daily Quota
    quota = client._request("GET", f"/{token.instagram_account_id}/content_publishing_limit", params={"fields": "config,quota_usage"})
    quota_data = quota.get("data", [{}])[0]
    usage = quota_data.get("quota_usage", 0)
    total = quota_data.get("config", {}).get("quota_total", 100)
    remaining = total - usage
    print(f"Meta Graph API Daily Quota: {usage}/{total} used ({remaining} remaining)")

    if remaining < len(queue):
        print(f"WARNING: Remaining quota ({remaining}) is less than queue size ({len(queue)}). Capping batch to {remaining - 5} for safety buffer.")
        queue = queue[:max(0, remaining - 5)]

    print(f"\nStarting Instagram reposting for {len(queue)} templated movies...")
    results = []

    for idx, item in enumerate(queue, 1):
        mid = item["id"]
        title = item["title"]
        caption = item["ig_caption"]
        ig_image_path = item["ig_image"]
        fname = ig_image_path.replace("\\", "/").split("/")[-1]
        img_url = f"https://otttracker.in/media/instagram/{fname}"

        movie = db.get(Movie, mid)
        if not movie:
            print(f"[{idx}/{len(queue)}] Movie {mid} not found in DB.")
            continue

        # Create or update post record with unique platform tag for this templated release
        platform_tag = "Official OTTTracker"
        post = (
            db.query(InstagramPost)
            .filter_by(movie_id=movie.id, platform=platform_tag)
            .first()
        )
        if not post:
            post = InstagramPost(
                movie_id=movie.id,
                platform=platform_tag,
                status="READY_FOR_REVIEW"
            )
            db.add(post)
            db.commit()
            db.refresh(post)

        if post.status == "PUBLISHED" and post.permalink:
            print(f"[{idx}/{len(queue)}] Post #{post.id} ({title}) already PUBLISHED: {post.permalink}")
            results.append({"id": mid, "title": title, "status": "ALREADY_PUBLISHED", "permalink": post.permalink})
            continue

        print(f"\n[{idx}/{len(queue)}] Publishing Post #{post.id}: '{title}' ({img_url})...")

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
            for _ in range(7):
                time.sleep(2)
                st_res = client.check_container_status(cid)
                st_code = st_res.get("status_code")
                if st_code == "FINISHED":
                    ready = True
                    break
                elif st_code == "ERROR":
                    raise RuntimeError(f"Media processing failed: {st_res.get('status')}")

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
            results.append({"id": mid, "title": title, "status": "PUBLISHED", "media_id": media_id, "permalink": post.permalink})

        except Exception as e:
            logger.exception("Failed for Post #%s (%s): %s", post.id, title, e)
            post.status = "FAILED"
            post.error = str(e)
            db.commit()
            print(f"  -> FAILED: {e}")
            results.append({"id": mid, "title": title, "status": "FAILED", "error": str(e)})

        finally:
            publishing_policy.APPROVED_SINGLE_POST_ID = None

        # Space out slightly to be gentle on API
        if idx < len(queue):
            time.sleep(3)

    # Save results
    out_results_path = "/app/media/instagram/instagram_repost_results.json"
    try:
        with open(out_results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
    except Exception:
        pass

    print("\n" + "="*70)
    print("INSTAGRAM TEMPLATED REPOST SUMMARY")
    print("="*70)
    published_count = len([r for r in results if r.get("status") in ("PUBLISHED", "ALREADY_PUBLISHED")])
    print(f"Total Processed: {len(results)} | Successfully Published: {published_count}")
    for r in results:
        status_tag = f"SUCCESS: {r.get('permalink')}" if r["status"] in ("PUBLISHED", "ALREADY_PUBLISHED") else f"FAILED ({r.get('error')})"
        print(f"  Movie {r['id']} ({r['title']}) -> {status_tag}")
    print("="*70)

    db.close()

if __name__ == "__main__":
    main()
