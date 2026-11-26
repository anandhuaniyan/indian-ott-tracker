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
LOG_FILE = "tmp/publish_top_rated_instagram.log"
os.makedirs("tmp", exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{ts}] {msg}"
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
    rating = item["rating"]
    votes = item["votes"]
    status_text = item["status_text"]
    mid = item["id"]

    caption = f"⭐ {title} ({year}) — IMDb {rating} ★\n\n"
    caption += f"📌 Language: {lang}\n"
    caption += f"🎭 Genres: {genres}\n"
    caption += f"📊 Rating: {rating}/10 ({votes:,} votes)\n"
    caption += f"📺 Availability: {status_text}\n\n"
    caption += f"Track verified digital releases & streaming updates:\n👉 https://otttracker.in/movies/{mid}\n\n"

    clean_tag = re.sub(r"[^\w]", "", title)
    tags = ["OTTTracker", clean_tag, f"{lang}Cinema", "TopRated", "MustWatch", "IMDbTop", "Cinema"]
    caption += " ".join(f"#{t}" for t in tags if t)
    return caption

def get_top_rated_instagram_candidates():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, mr.rating, mr.vote_count,
               m.poster_path, string_agg(DISTINCT g.name, ', ') as genres
        FROM movie_ratings mr
        JOIN movies m ON mr.movie_id = m.id
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE mr.source = 'IMDb'
          AND mr.rating > 8.0
          AND mr.vote_count >= 500
          AND m.poster_path IS NOT NULL
          AND m.poster_path != ''
          AND (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') = 0
        GROUP BY m.id, m.title, m.original_language, m.release_date, mr.rating, mr.vote_count, m.poster_path
        ORDER BY mr.rating DESC, mr.vote_count DESC;
    ''')
    rows = cur.fetchall()

    candidates = []
    for r in rows:
        mid, title, raw_lang, rdate, rating, votes, poster_path, genres_raw = r
        lang_code = (raw_lang or "en").lower()
        full_lang = language_name(lang_code) if lang_code else "Cinema"

        slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")[:30]
        ig_filename = f"{mid}_{slug}_instagram.jpg"
        ig_local_path = os.path.join("media", "instagram", ig_filename)

        # Check if the image was generated and exists
        if not os.path.exists(ig_local_path) or os.path.getsize(ig_local_path) < 5000:
            continue

        cur.execute("SELECT provider, status FROM ott_availability WHERE movie_id = %s ORDER BY id DESC LIMIT 1;", (mid,))
        ott_row = cur.fetchone()
        status_text = f"Streaming on {ott_row[0]}" if ott_row and ott_row[0] else "Streaming / Digital"

        year = str(rdate.year) if rdate else "2026"
        genres = ", ".join(genres_raw.split(", ")[:2]) if genres_raw else "Cinema"

        candidates.append({
            "id": mid,
            "title": title,
            "lang_code": lang_code,
            "language": full_lang,
            "year": year,
            "genres": genres,
            "status_text": status_text,
            "rating": rating,
            "votes": votes,
            "ig_filename": ig_filename,
            "ig_local_path": ig_local_path,
        })

    cur.close()
    conn.close()
    return candidates

def main():
    log("=================================================================")
    log("Starting INSTAGRAM Publishing for Top-Rated Movies (IMDb > 8.0)")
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

    # Check live quota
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
        remaining = 10

    candidates = get_top_rated_instagram_candidates()
    log(f"Found {len(candidates)} unposted top-rated candidates with rendered Instagram cards.")

    def get_priority(item):
        code = item["lang_code"]
        if code in INDIAN_LANG_CODES:
            return 1  # Indian Cinema FIRST
        elif code == "en":
            return 2  # English SECOND
        else:
            return 3  # International THIRD

    candidates.sort(key=lambda x: (get_priority(x), -float(x["rating"]), -x["votes"]))

    log(f"  -> Priority 1 (Indian Languages): {sum(1 for x in candidates if get_priority(x) == 1)}")
    log(f"  -> Priority 2 (English Cinema): {sum(1 for x in candidates if get_priority(x) == 2)}")
    log(f"  -> Priority 3 (International): {sum(1 for x in candidates if get_priority(x) == 3)}")

    if remaining <= 0:
        log("Instagram 24-hour publishing quota reached (100/100). Remaining movies will publish automatically as rolling window clears.")
        cur.close()
        conn.close()
        return

    queue = candidates[:remaining]
    log(f"Proceeding to publish {len(queue)} top-rated titles within available quota...")

    published_count = 0
    for idx, item in enumerate(queue, 1):
        mid = item["id"]
        title = item["title"]
        caption = format_ig_caption(item)
        img_url = f"https://otttracker.in/media/instagram/{item['ig_filename']}"

        log(f"\n[Instagram {idx}/{len(queue)}] Publishing: '{title}' (ID {mid}, IMDb {item['rating']}★) [{item['language']}]")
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
    log(f"INSTAGRAM TOP-RATED PUBLISHING COMPLETED: {published_count} live posts created.")
    log("="*65)

if __name__ == "__main__":
    main()
