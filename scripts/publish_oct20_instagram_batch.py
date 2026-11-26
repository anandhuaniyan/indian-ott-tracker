import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
import httpx
import psycopg2
from psycopg2.extras import RealDictCursor

MANIFEST_FILE = "social_automation/templated_creatives/oct20_creatives_queue.json"
RESULTS_FILE = "social_automation/templated_creatives/oct20_instagram_results.json"
DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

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
    tags = ["#OTTTracker", "#MovieRelease", f"#{lang}Movies", f"#{clean_tag}", "#Cinema", "#WhatToWatch"]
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
    client = httpx.Client(timeout=60.0)

    # Check quota
    try:
        quota_resp = client.get(
            f"https://graph.facebook.com/v21.0/{acc_id}/content_publishing_limit",
            params={"fields": "config,quota_usage"},
            headers=headers
        )
        quota_data = quota_resp.json().get("data", [{}])[0]
        usage = quota_data.get("quota_usage", 0)
        total = quota_data.get("config", {}).get("quota_total", 100)
        remaining = total - usage
        print(f"Meta Graph API Daily Quota: {usage}/{total} used ({remaining} remaining)")
    except Exception as e:
        print(f"Warning: could not fetch quota: {e}")
        remaining = 90

    # Check already published
    cur.execute("SELECT DISTINCT movie_id FROM instagram_posts WHERE status = 'PUBLISHED';")
    already_posted = set(r["movie_id"] for r in cur.fetchall() if r["movie_id"])

    results = {}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as rf:
                results = json.load(rf)
        except Exception:
            results = {}

    to_publish = []
    INDIAN_LANGUAGES = {"Hindi", "Tamil", "Telugu", "Malayalam", "Kannada", "Bengali", "Marathi", "Punjabi", "Gujarati"}

    def get_lang_priority(item):
        lang = item.get("language", "")
        if lang in INDIAN_LANGUAGES:
            return 1
        elif lang == "English":
            return 2
        else:
            return 3

    for item in queue:
        mid = item["movie_id"]
        if mid not in already_posted and (str(mid) not in results or results[str(mid)].get("status") != "PUBLISHED"):
            to_publish.append(item)

    # Sort queue: Indian languages FIRST, English SECOND, Others THIRD
    to_publish.sort(key=lambda x: (get_lang_priority(x), x["movie_id"]))

    indian_count = sum(1 for x in to_publish if get_lang_priority(x) == 1)
    english_count = sum(1 for x in to_publish if get_lang_priority(x) == 2)
    other_count = sum(1 for x in to_publish if get_lang_priority(x) == 3)

    print(f"Total in queue: {len(queue)}")
    print(f"Already posted to Instagram: {len(queue) - len(to_publish)}")
    print(f"Remaining candidates to publish: {len(to_publish)}")
    print(f"  -> Indian languages (Priority 1): {indian_count}")
    print(f"  -> English languages (Priority 2): {english_count}")
    print(f"  -> Other languages   (Priority 3): {other_count}")

    # Leave a 10 post safety buffer
    max_to_publish = max(0, remaining - 10)
    if len(to_publish) > max_to_publish:
        print(f"Capping Instagram batch to {max_to_publish} posts to strictly honor Meta daily quota.")
        to_publish = to_publish[:max_to_publish]

    for idx, item in enumerate(to_publish, 1):
        mid = item["movie_id"]
        title = item["title"]
        caption = generate_caption(item)
        img_url = item["instagram_url"]

        print(f"\n[Instagram {idx}/{len(to_publish)}] Publishing: {title} (ID: {mid})...")

        try:
            # Step 1: Create media container
            c_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media",
                params={"image_url": img_url, "caption": caption},
                headers=headers
            )
            c_data = c_resp.json()
            if "id" not in c_data:
                err = c_data.get("error", {}).get("message", "Container creation error")
                print(f"  Container creation error: {err}")
                results[str(mid)] = {"status": "FAILED", "error": err}
                continue

            cid = c_data["id"]
            print(f"  Container ID: {cid}. Waiting for processing...")

            # Step 2: Poll container status
            ready = False
            for _ in range(12):
                time.sleep(2.5)
                st_resp = client.get(
                    f"https://graph.facebook.com/v21.0/{cid}",
                    params={"fields": "status_code,status"},
                    headers=headers
                )
                st_data = st_resp.json()
                if st_data.get("status_code") == "FINISHED":
                    ready = True
                    break
                elif st_data.get("status_code") == "ERROR":
                    print(f"  Container processing error: {st_data.get('status')}")
                    break

            if not ready:
                print("  Processing timed out. Skipping.")
                results[str(mid)] = {"status": "FAILED", "error": "Processing timeout"}
                continue

            # Step 3: Publish container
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
                results[str(mid)] = {"status": "FAILED", "error": err}
                continue

            # Step 4: Get permalink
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

            # Step 5: Save to database
            cur.execute("""
                INSERT INTO instagram_posts (movie_id, platform, instagram_container_id, instagram_media_id, status, permalink, published_at, created_at, updated_at)
                VALUES (%s, 'Official OTTTracker', %s, %s, 'PUBLISHED', %s, NOW(), NOW(), NOW())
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

            # Save results progress
            with open(RESULTS_FILE, "w", encoding="utf-8") as rf:
                json.dump(results, rf, indent=2)

            time.sleep(3.0)

        except Exception as ex:
            print(f"  Exception publishing ID {mid}: {ex}")
            results[str(mid)] = {"status": "ERROR", "error": str(ex)}
            with open(RESULTS_FILE, "w", encoding="utf-8") as rf:
                json.dump(results, rf, indent=2)

    conn.close()
    print(f"\n[ALL DONE] Finished batch! Total published in this session: {len([v for v in results.values() if v.get('status') == 'PUBLISHED'])}")

if __name__ == "__main__":
    main()
