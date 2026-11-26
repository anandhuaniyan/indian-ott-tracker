import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
import httpx
import psycopg2
from psycopg2.extras import RealDictCursor

MANIFEST_FILE = "social_automation/templated_creatives/new_batch_creatives_queue.json"
RESULTS_FILE = "social_automation/templated_creatives/new_batch_instagram_results.json"
DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

# Top Priority list: Indian languages first (ml, te, ta), then top English
PRIORITY_IDS = [50264, 50265, 50226, 50266, 50269, 50142, 50141]

def generate_caption(item):
    title = item["title"]
    lang = item["language"]
    year = item["year"]
    genres = item["genres"]
    status_text = item.get("status_text")
    
    lines = [f"🎬 {title} ({year})"]
    lines.append(f"📌 Language: {lang} | Genres: {genres}")
    if status_text:
        lines.append(f"✨ Status: {status_text}")
    lines.append("")
    lines.append("Track every OTT & theatrical release at otttracker.in! 🍿")
    lines.append("")
    
    clean_tag = "".join(ch for ch in title if ch.isalnum())
    tags = ["#OTTTracker", "#MovieRelease", f"#{lang}Movies", f"#{lang}Cinema", f"#{clean_tag}", "#Cinema", "#WhatToWatch"]
    lines.append(" ".join(tags))
    return "\n".join(lines)

def main():
    if not os.path.exists(MANIFEST_FILE):
        print(f"Error: manifest {MANIFEST_FILE} not found.")
        return

    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        queue = json.load(f)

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
    def request_with_retry(method, url, max_retries=3, **kwargs):
        for attempt in range(max_retries):
            try:
                with httpx.Client(timeout=60.0) as cl:
                    resp = getattr(cl, method.lower())(url, **kwargs)
                    return resp
            except Exception as exc:
                if attempt < max_retries - 1:
                    print(f"  [Retry {attempt+1}/{max_retries}] Transient network error ({exc}). Retrying in 4s...")
                    time.sleep(4)
                else:
                    raise exc

    # Check quota
    quota_resp = request_with_retry(
        "get",
        f"https://graph.facebook.com/v21.0/{acc_id}/content_publishing_limit",
        params={"fields": "config,quota_usage"},
        headers=headers
    )
    quota_data = quota_resp.json().get("data", [{}])[0]
    usage = quota_data.get("quota_usage", 0)
    total = quota_data.get("config", {}).get("quota_total", 100)
    remaining = total - usage
    print(f"Meta Graph API Daily Quota: {usage}/{total} used ({remaining} remaining)")

    # Safe allowance: leave buffer of 3
    safe_allowance = max(0, remaining - 3)
    print(f"Safe allowance for this batch: {safe_allowance}")

    # Check already posted
    cur.execute("SELECT DISTINCT movie_id FROM instagram_posts WHERE status = 'PUBLISHED';")
    already_posted = set(r["movie_id"] for r in cur.fetchall() if r["movie_id"] is not None)

    # Load previous results
    results = {}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as rf:
                results = json.load(rf)
        except Exception:
            results = {}

    # Sort queue: Priority IDs first, then other Indian, then English, then others
    def sort_key(item):
        mid = item["movie_id"]
        if mid in PRIORITY_IDS:
            return (0, PRIORITY_IDS.index(mid))
        lang = item.get("original_language", "").lower()
        if lang in ("ml", "te", "ta", "hi", "kn"):
            return (1, mid)
        if lang == "en":
            return (2, mid)
        return (3, mid)

    queue.sort(key=sort_key)

    to_publish = []
    for item in queue:
        mid = item["movie_id"]
        if mid not in already_posted and (str(mid) not in results or results[str(mid)].get("status") != "PUBLISHED"):
            to_publish.append(item)

    print(f"Found {len(to_publish)} candidates to publish. Will publish up to {safe_allowance}.")

    published_in_batch = 0
    for item in to_publish:
        if published_in_batch >= safe_allowance:
            print(f"\nReached safe daily quota limit ({usage + published_in_batch}/{total}). Stopping Instagram publishing cleanly.")
            break

        mid = item["movie_id"]
        title = item["title"]
        lang = item["language"]
        image_url = item["image_url"]
        caption = generate_caption(item)

        print(f"\n[Instagram {published_in_batch+1}/{safe_allowance}] Publishing {title} ({lang}, ID: {mid})...")
        print(f"  URL: {image_url}")

        try:
            # 1. Create container
            c_resp = request_with_retry(
                "post",
                f"https://graph.facebook.com/v21.0/{acc_id}/media",
                data={
                    "image_url": image_url,
                    "caption": caption
                },
                headers=headers
            )
            c_data = c_resp.json()
            if "id" not in c_data:
                print(f"  ❌ Failed to create media container: {c_data}")
                results[str(mid)] = {"status": "FAILED", "error": c_data}
                continue

            container_id = c_data["id"]
            print(f"  Container created: {container_id}. Waiting for processing...")
            time.sleep(6)

            # Check status
            status_url = f"https://graph.facebook.com/v21.0/{container_id}"
            ready = False
            for attempt in range(6):
                s_resp = request_with_retry("get", status_url, params={"fields": "status_code"}, headers=headers)
                s_data = s_resp.json()
                s_code = s_data.get("status_code")
                if s_code == "FINISHED":
                    ready = True
                    break
                elif s_code == "ERROR":
                    print(f"  Container processing error: {s_data}")
                    break
                time.sleep(3)

            if not ready:
                print(f"  Container not ready. Skipping publish.")
                results[str(mid)] = {"status": "CONTAINER_NOT_READY", "container_id": container_id}
                continue

            # 2. Publish container
            p_resp = request_with_retry(
                "post",
                f"https://graph.facebook.com/v21.0/{acc_id}/media_publish",
                data={"creation_id": container_id},
                headers=headers
            )
            p_data = p_resp.json()
            if "id" not in p_data:
                print(f"  ❌ Failed to publish: {p_data}")
                results[str(mid)] = {"status": "PUBLISH_FAILED", "error": p_data}
                continue

            media_id = p_data["id"]
            time.sleep(2)

            # 3. Get permalink
            perm_resp = request_with_retry(
                "get",
                f"https://graph.facebook.com/v21.0/{media_id}",
                params={"fields": "permalink"},
                headers=headers
            )
            permalink = perm_resp.json().get("permalink", f"https://www.instagram.com/p/{media_id}/")

            print(f"  🎉 SUCCESS! Post Published: {permalink}")

            # Save in database
            now_iso = time.strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("""
                INSERT INTO instagram_posts (
                    movie_id, platform, instagram_container_id, instagram_media_id,
                    status, permalink, published_at, created_at, updated_at
                ) VALUES (
                    %s, 'instagram', %s, %s,
                    'PUBLISHED', %s, NOW(), NOW(), NOW()
                )
                ON CONFLICT (movie_id, platform) DO UPDATE SET
                    instagram_container_id = EXCLUDED.instagram_container_id,
                    instagram_media_id = EXCLUDED.instagram_media_id,
                    status = 'PUBLISHED',
                    permalink = EXCLUDED.permalink,
                    published_at = NOW(),
                    updated_at = NOW();
            """, (mid, container_id, media_id, permalink))
            conn.commit()

            results[str(mid)] = {
                "title": title,
                "language": lang,
                "status": "PUBLISHED",
                "media_id": media_id,
                "permalink": permalink,
                "published_at": now_iso
            }

            published_in_batch += 1
            time.sleep(12) # Safe pacing between Instagram API requests

        except Exception as e:
            print(f"  ❌ Exception publishing {title}: {e}")
            results[str(mid)] = {"status": "EXCEPTION", "error": str(e)}

    # Save results
    with open(RESULTS_FILE, "w", encoding="utf-8") as wf:
        json.dump(results, wf, indent=2, ensure_ascii=False)

    conn.close()
    print(f"\n[DONE] Instagram Batch finished! Total published: {published_in_batch}")

if __name__ == "__main__":
    main()
