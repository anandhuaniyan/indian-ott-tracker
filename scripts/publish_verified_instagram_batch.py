import sys
sys.path.insert(0, ".")
import time
import logging
from app.database.connection import SessionLocal
from app.models.instagram import InstagramPost, InstagramOAuthToken
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.instagram import publishing_policy
from app.services.instagram.publishing import publish_instagram_post
from app.services.instagram.client import InstagramClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("batch_publisher")

POSTS_TO_PUBLISH = [
    # (post_id, movie_id, filename)
    (7, 12388, "12388_zakir_khan__papa_yaar_instagram.jpg"),
    (8, 12311, "12311_photographer_instagram.jpg"),
    (9, 12333, "12333_ameer_log_instagram.jpg"),
    (10, 12340, "12340_karmakhya_instagram.jpg"),
    (11, 12471, "12471_paris_cafe_instagram.jpg"),
    (12, 8909, "8909_temper_instagram.jpg"),
    (13, 6882, "6882_mr__perfect_instagram.jpg"),
    (14, 9304, "9304_devi_l_instagram.jpg"),
    (15, 7008, "7008_dum_maaro_dum_instagram.jpg"),
    (16, 7959, "7959_inkaar_instagram.jpg"),
    (17, 12967, "12967_demon_slayer__kimetsu_no_yaiba_infinity_castle_instagram.jpg"),
    (18, 12509, "12509_avatar_aang__the_last_airbender_instagram.jpg"),
    (19, 12510, "12510_the_death_of_robin_hood_instagram.jpg"),
    (20, 158, "158_Pallichattambi_instagram.jpg"),
    (21, 10575, "10575_Odiyan_instagram.jpg"),
    (22, 6449, "6449_Drishyam_The_Conclusion_instagram.jpg"),
    (23, 22004, "22004_Marshall_instagram.jpg"),
]

def main():
    db = SessionLocal()
    token = db.query(InstagramOAuthToken).filter_by(is_active=True).first()
    if not token or not token.instagram_account_id:
        print("ERROR: No active Instagram connection or account ID found.")
        db.close()
        return

    client = InstagramClient(token.access_token)
    quota = client._request("GET", f"/{token.instagram_account_id}/content_publishing_limit", params={"fields": "config,quota_usage"})
    quota_data = quota.get("data", [{}])[0]
    usage = quota_data.get("quota_usage", 0)
    total = quota_data.get("config", {}).get("quota_total", 100)
    print(f"Meta Graph API Daily Quota: {usage}/{total} used ({total - usage} remaining)")

    if total - usage < len(POSTS_TO_PUBLISH):
        print(f"ERROR: Not enough quota remaining! Needed: {len(POSTS_TO_PUBLISH)}, Remaining: {total - usage}")
        db.close()
        return

    print(f"\nStarting publication of {len(POSTS_TO_PUBLISH)} verified Instagram posts...\n")
    results = []

    for idx, (post_id, movie_id, filename) in enumerate(POSTS_TO_PUBLISH, 1):
        post = db.get(InstagramPost, post_id)
        if not post:
            print(f"[{idx}/{len(POSTS_TO_PUBLISH)}] Post #{post_id} not found in DB! Skipping.")
            continue

        if post.status == "PUBLISHED":
            print(f"[{idx}/{len(POSTS_TO_PUBLISH)}] Post #{post_id} ({post.movie.title}) already PUBLISHED: {post.permalink}")
            results.append({"post_id": post_id, "title": post.movie.title, "status": "ALREADY_PUBLISHED", "permalink": post.permalink})
            continue

        img_url = f"https://otttracker.in/media/instagram/{filename}"
        print(f"[{idx}/{len(POSTS_TO_PUBLISH)}] Publishing Post #{post.id}: '{post.movie.title}' ({post.platform})...")

        # Step 1: Set isolated single-post authorization for this exact post
        publishing_policy.APPROVED_SINGLE_POST_ID = post.id
        success = False
        try:
            success = publish_instagram_post(post, img_url, db)
        except Exception as e:
            logger.exception("Publish exception for Post #%s: %s", post.id, e)
            post.status = "FAILED"
            post.error = str(e)
            db.commit()
        finally:
            # Step 2: Immediately revoke authorization
            publishing_policy.APPROVED_SINGLE_POST_ID = None

        db.refresh(post)
        if success and post.status == "PUBLISHED":
            # Fetch permalink if not populated
            if not post.permalink and post.instagram_media_id:
                try:
                    details = client.get_media_details(post.instagram_media_id)
                    post.permalink = details.get("permalink")
                    db.commit()
                except Exception as e:
                    logger.warning("Could not fetch permalink for %s: %s", post.instagram_media_id, e)

            print(f"  -> SUCCESS! Media ID: {post.instagram_media_id} | Permalink: {post.permalink}")
            results.append({"post_id": post_id, "title": post.movie.title, "status": "PUBLISHED", "media_id": post.instagram_media_id, "permalink": post.permalink})
        else:
            print(f"  -> FAILED: {post.error}")
            results.append({"post_id": post_id, "title": post.movie.title, "status": "FAILED", "error": post.error})

        # Step 3: Gentle pacing between posts (4 seconds)
        if idx < len(POSTS_TO_PUBLISH):
            time.sleep(4)

    # Step 4: Ensure publishing lock is active
    try:
        publishing_policy.require_publishing_authorization(999999)
        print("\nWARNING: Global lock not restored!")
    except publishing_policy.InstagramPublishingDisabled:
        print("\nCONFIRMED: Global publishing lock is active (fail-closed).")

    # Step 5: Summary
    print("\n" + "="*70)
    print("INSTAGRAM BATCH PUBLISHING SUMMARY")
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
