import os
import sys
import time
import re
import psycopg2
import httpx
from datetime import datetime, timezone

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from app.services.languages import language_name

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
LOG_FILE = "tmp/instagram_publish_now.log"
os.makedirs("tmp", exist_ok=True)

def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] {msg}"
    print(formatted, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
    except Exception:
        pass

INDIAN_LANG_CODES = {"ml", "ta", "te", "hi", "kn", "bn", "mr", "pa", "gu", "or", "as"}

def format_ig_caption(item):
    title = item["title"]
    lang = item["language"]
    year = item["year"]
    genres = item["genres"]
    status_text = item["status_text"]
    mid = item["id"]

    caption = f"🎬 {title} ({year})\n\n"
    caption += f"📌 Language: {lang}\n"
    caption += f"🎭 Genres: {genres}\n"
    caption += f"📺 OTT Status: {status_text}\n\n"
    caption += f"Track verified digital release dates & streaming updates:\n👉 https://otttracker.in/movies/{mid}\n\n"

    clean_tag = re.sub(r"[^\w]", "", title)
    tags = ["OTTTracker", clean_tag, f"{lang}Cinema", "OTTRelease", "StreamingNow", "CinemaUpdates"]
    caption += " ".join(f"#{t}" for t in tags if t)
    return caption

def get_candidates():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
               m.poster_path, m.overview, string_agg(DISTINCT g.name, ', ') as genres
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE m.poster_path IS NOT NULL AND m.poster_path != ''
          AND (
            m.created_at >= '2026-10-23 00:00:00+00'
            OR m.id IN (SELECT movie_id FROM ott_availability WHERE created_at >= '2026-10-23 00:00:00+00')
            OR m.id IN (SELECT movie_id FROM movie_release_dates WHERE created_at >= '2026-10-23 00:00:00+00')
            OR m.id IN (51012, 50642, 50641, 50640, 46958, 12328, 12386, 6166, 6167, 6440, 6455)
            OR (m.original_language IN ('hi', 'ta', 'te', 'ml', 'kn', 'bn', 'mr', 'pa') AND m.id >= 47000)
        )
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path, m.overview
        ORDER BY m.id DESC;
    ''')
    rows = cur.fetchall()

    candidates = []
    for r in rows:
        mid, title, raw_lang, rdate, trdate, poster_path, overview, genres_raw = r
        lang_code = (raw_lang or "en").lower()
        full_lang = language_name(lang_code) if lang_code else "Cinema"

        cur.execute("SELECT provider, status FROM ott_availability WHERE movie_id = %s ORDER BY id DESC LIMIT 1;", (mid,))
        ott_row = cur.fetchone()

        status_text = "Coming Soon to Streaming"
        if ott_row and ott_row[0]:
            status_text = f"Now Streaming on {ott_row[0]}"
        elif trdate and trdate >= datetime.now(timezone.utc).date():
            status_text = f"In Theatres {trdate.strftime('%b %d')}"
        elif rdate and rdate >= datetime.now(timezone.utc).date():
            status_text = f"In Theatres {rdate.strftime('%b %d')}"

        t_date = trdate or rdate
        year = str(t_date.year) if t_date else "2026"
        genres = ", ".join(genres_raw.split(", ")[:2]) if genres_raw else "Cinema"
        slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")[:30]

        candidates.append({
            "id": mid,
            "title": title,
            "lang_code": lang_code,
            "language": full_lang,
            "year": year,
            "genres": genres,
            "status_text": status_text,
            "slug": slug,
            "ig_filename": f"{mid}_{slug}_instagram.jpg"
        })

    cur.close()
    conn.close()
    return candidates

def main():
    log("=================================================================")
    log("Starting INSTAGRAM Publishing (Indian & English Priority)")
    log("=================================================================")

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute("SELECT instagram_account_id, access_token FROM instagram_oauth_tokens WHERE is_active = true LIMIT 1;")
    tok = cur.fetchone()
    if not tok:
        log("ERROR: No active Instagram token in database.")
        cur.close()
        conn.close()
        return

    acc_id, access_token = tok
    client = httpx.Client(timeout=60.0)
    headers = {"Authorization": f"Bearer {access_token}"}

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
        log(f"Meta Graph API Daily Quota: {usage}/{total} used ({remaining} remaining today)")
    except Exception as e:
        log(f"Warning checking quota: {e}")
        remaining = 50

    cur.execute("SELECT DISTINCT movie_id FROM instagram_posts WHERE status = 'PUBLISHED';")
    already_posted = set(r[0] for r in cur.fetchall() if r[0])

    all_candidates = get_candidates()
    unposted = [c for c in all_candidates if c["id"] not in already_posted]

    def get_priority(item):
        code = item["lang_code"]
        if code in INDIAN_LANG_CODES:
            return 1  # Indian Cinema FIRST
        elif code == "en":
            return 2  # English SECOND
        else:
            return 3  # Other languages THIRD

    unposted.sort(key=lambda x: (get_priority(x), -x["id"]))

    log(f"Total candidates in batch: {len(all_candidates)}")
    log(f"Already posted to Instagram: {len(all_candidates) - len(unposted)}")
    log(f"Remaining candidates to publish: {len(unposted)}")
    log(f"  -> Priority 1 (Indian Languages): {sum(1 for x in unposted if get_priority(x) == 1)}")
    log(f"  -> Priority 2 (English Cinema): {sum(1 for x in unposted if get_priority(x) == 2)}")
    log(f"  -> Priority 3 (International): {sum(1 for x in unposted if get_priority(x) == 3)}")

    max_posts = min(len(unposted), remaining)
    queue = unposted[:max_posts]

    published_count = 0
    for idx, item in enumerate(queue, 1):
        mid = item["id"]
        title = item["title"]
        caption = format_ig_caption(item)
        img_url = f"https://otttracker.in/media/instagram/{item['ig_filename']}"

        log(f"\n[Instagram {idx}/{len(queue)}] Publishing: '{title}' (ID {mid}) [{item['language']}]")
        try:
            # 1. Create Media Container
            c_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media",
                params={"image_url": img_url, "caption": caption},
                headers=headers
            )
            c_data = c_resp.json()
            if "id" not in c_data:
                err = c_data.get("error", {}).get("message", "Container creation error")
                log(f"  Container creation failed: {err}")
                continue

            cid = c_data["id"]

            # 2. Poll Container Status
            ready = False
            for _ in range(12):
                time.sleep(2.5)
                st_resp = client.get(f"https://graph.facebook.com/v21.0/{cid}", params={"fields": "status_code,status"}, headers=headers)
                st_data = st_resp.json()
                if st_data.get("status_code") == "FINISHED":
                    ready = True
                    break
                elif st_data.get("status_code") == "ERROR":
                    log(f"  Container processing error: {st_data.get('status')}")
                    break

            if not ready:
                log("  Container processing timed out. Skipping.")
                continue

            # 3. Publish Media Container
            pub_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media_publish",
                params={"creation_id": cid},
                headers=headers
            )
            pub_data = pub_resp.json()
            media_id = pub_data.get("id")
            if not media_id:
                err = pub_data.get("error", {}).get("message", "Media publish error")
                log(f"  Publishing failed: {err}")
                continue

            # 4. Fetch Permalink
            plink_resp = client.get(f"https://graph.facebook.com/v21.0/{media_id}", params={"fields": "permalink"}, headers=headers)
            permalink = plink_resp.json().get("permalink")

            # 5. Save to Database
            now = datetime.now(timezone.utc)
            cur.execute("""
                INSERT INTO instagram_posts (movie_id, platform, instagram_media_id, instagram_container_id, permalink, status, published_at, created_at, updated_at)
                VALUES (%s, 'OTT Tracker', %s, %s, %s, 'PUBLISHED', %s, %s, %s);
            """, (mid, media_id, cid, permalink, now, now, now))
            conn.commit()

            published_count += 1
            log(f"  -> SUCCESS! Live on Instagram: {permalink}")
            time.sleep(3)

        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            log(f"  -> ERROR publishing '{title}': {e}")

    cur.close()
    conn.close()
    log("\n" + "="*65)
    log(f"INSTAGRAM PUBLISHING FINISHED: {published_count} posts successfully published live!")
    log("="*65)

if __name__ == "__main__":
    main()
