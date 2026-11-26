import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
import httpx
import psycopg2
from psycopg2.extras import RealDictCursor

MANIFEST = "social_automation/templated_creatives/oct17_creatives_queue.json"
RESULTS_FILE = "social_automation/templated_creatives/instagram_published_results.json"
DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

def main():
    if not os.path.exists(MANIFEST):
        print(f"Error: manifest {MANIFEST} not found.")
        return

    with open(MANIFEST, "r", encoding="utf-8") as f:
        queue = json.load(f)

    # 1. Connect to DB and fetch active Instagram token
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT instagram_account_id, access_token FROM instagram_oauth_tokens WHERE is_active = true LIMIT 1;")
    tok = cur.fetchone()
    if not tok:
        print("ERROR: No active Instagram token in database.")
        conn.close()
        return

    acc_id = tok["instagram_account_id"]
    token = tok["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Check Meta Graph API Daily Quota
    try:
        quota_resp = httpx.get(
            f"https://graph.facebook.com/v21.0/{acc_id}/content_publishing_limit",
            params={"fields": "config,quota_usage"},
            headers=headers,
            timeout=15.0
        )
        quota_data = quota_resp.json().get("data", [{}])[0]
        usage = quota_data.get("quota_usage", 0)
        total = quota_data.get("config", {}).get("quota_total", 100)
        remaining = total - usage
        print(f"Meta Graph API Daily Quota: {usage}/{total} used ({remaining} remaining)")
    except Exception as e:
        print(f"Warning: could not check quota: {e}")
        remaining = 100

    # 3. Check previously published from DB
    cur.execute("SELECT movie_id, permalink FROM instagram_posts WHERE status = 'PUBLISHED';")
    published_map = {r["movie_id"]: r["permalink"] for r in cur.fetchall() if r["movie_id"]}

    results = {}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as rf:
                results = json.load(rf)
        except Exception:
            results = {}

    to_publish = []
    for item in queue:
        mid = item["id"]
        if mid in published_map or (str(mid) in results and results[str(mid)].get("status") == "PUBLISHED"):
            continue
        to_publish.append(item)

    print(f"Total in Oct 17 queue: {len(queue)}")
    print(f"Already published: {len(queue) - len(to_publish)}")
    print(f"Remaining to publish to Instagram: {len(to_publish)}")

    if remaining < len(to_publish):
        print(f"WARNING: Remaining quota ({remaining}) is less than queue size ({len(to_publish)}). Capping to {remaining}.")
        to_publish = to_publish[:remaining]

    client = httpx.Client(timeout=60.0)

    for idx, item in enumerate(to_publish, 1):
        mid = item["id"]
        title = item["title"]
        caption = item["ig_caption"]
        ig_img = item["ig_image"].replace("\\", "/").split("/")[-1]
        img_url = f"https://otttracker.in/media/instagram/{ig_img}"

        print(f"\n[{idx}/{len(to_publish)}] Processing {title} (Movie ID: {mid})...")

        try:
            # Step A: Create media container
            c_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media",
                params={"image_url": img_url, "caption": caption},
                headers=headers
            )
            c_data = c_resp.json()
            if "id" not in c_data:
                err = c_data.get("error", {}).get("message", "Unknown error")
                print(f"  Container creation failed: {err}")
                results[str(mid)] = {"id": mid, "title": title, "status": "FAILED", "error": err}
                continue

            cid = c_data["id"]
            print(f"  Container created: {cid}. Waiting for processing...")

            # Step B: Poll status until FINISHED
            ready = False
            for poll_attempt in range(12):
                time.sleep(2.5)
                st_resp = client.get(
                    f"https://graph.facebook.com/v21.0/{cid}",
                    params={"fields": "status_code,status"},
                    headers=headers
                )
                st_data = st_resp.json()
                code = st_data.get("status_code")
                if code == "FINISHED":
                    ready = True
                    break
                elif code == "ERROR":
                    print(f"  Container processing error: {st_data.get('status')}")
                    break

            if not ready:
                print(f"  Container not ready after polling. Skipping.")
                results[str(mid)] = {"id": mid, "title": title, "status": "FAILED", "error": "Container timeout or error"}
                continue

            # Step C: Publish media container
            pub_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media_publish",
                params={"creation_id": cid},
                headers=headers
            )
            pub_data = pub_resp.json()
            media_id = pub_data.get("id")
            if not media_id:
                err = pub_data.get("error", {}).get("message", "Publish failed")
                print(f"  Publish failed: {err}")
                results[str(mid)] = {"id": mid, "title": title, "status": "FAILED", "error": err}
                continue

            # Step D: Get permalink
            permalink = None
            try:
                time.sleep(1.0)
                dt_resp = client.get(
                    f"https://graph.facebook.com/v21.0/{media_id}",
                    params={"fields": "id,permalink"},
                    headers=headers
                )
                permalink = dt_resp.json().get("permalink")
            except Exception:
                pass

            print(f"  -> SUCCESS! Media ID: {media_id} | Permalink: {permalink}")

            # Step E: Record in database
            cur.execute("""
                INSERT INTO instagram_posts (movie_id, platform, instagram_container_id, instagram_media_id, status, permalink, created_at, updated_at)
                VALUES (%s, 'Official OTTTracker', %s, %s, 'PUBLISHED', %s, NOW(), NOW())
                ON CONFLICT (id) DO NOTHING;
            """, (mid, cid, media_id, permalink))
            conn.commit()

            results[str(mid)] = {
                "id": mid,
                "title": title,
                "media_id": media_id,
                "permalink": permalink,
                "status": "PUBLISHED"
            }

            # Periodic write of results file
            with open(RESULTS_FILE, "w", encoding="utf-8") as rf:
                json.dump(results, rf, indent=2)

            # Polite pacing between Meta API publish operations
            time.sleep(3.0)

        except Exception as e:
            print(f"  Exception publishing {title}: {e}")
            results[str(mid)] = {"id": mid, "title": title, "status": "FAILED", "error": str(e)}

    client.close()
    cur.close()
    conn.close()

    with open(RESULTS_FILE, "w", encoding="utf-8") as rf:
        json.dump(results, rf, indent=2)

    published_count = sum(1 for v in results.values() if v.get("status") == "PUBLISHED")
    print(f"\n==========================================")
    print(f"Instagram Publishing Complete!")
    print(f"Total published in this cycle: {published_count}")
    print(f"Saved results to: {RESULTS_FILE}")
    print(f"==========================================")

if __name__ == "__main__":
    main()
