"""
Test script to generate and preview advanced future film templates for Instagram & Pinterest.
"""

import os
import sys
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

import psycopg2
from PIL import Image
from social_automation.templates.future_films_template import render_advanced_future_template

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

SAMPLE_IDS = [50264, 50265, 6302, 41532]

OUT_DIR = "social_automation/templated_creatives/future_films"
os.makedirs(f"{OUT_DIR}/instagram", exist_ok=True)
os.makedirs(f"{OUT_DIR}/pinterest", exist_ok=True)

def main():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute(f"""
        SELECT 
            m.id, 
            m.title, 
            m.original_title, 
            m.original_language, 
            m.release_date, 
            m.theatrical_release_date,
            m.release_status_code, 
            m.poster_path, 
            m.backdrop_path,
            (SELECT string_agg(g.name, ', ') FROM movie_genres mg JOIN genres g ON mg.genre_id = g.id WHERE mg.movie_id = m.id) as genres
        FROM movies m
        WHERE m.id IN ({','.join(str(i) for i in SAMPLE_IDS)})
        ORDER BY m.theatrical_release_date ASC NULLS LAST;
    """)
    cols = [d[0] for d in cur.description]
    movies = [dict(zip(cols, r)) for r in cur.fetchall()]
    conn.close()

    print(f"Loaded {len(movies)} future film candidates for advanced template generation:")
    for m in movies:
        mid = m["id"]
        title = m["title"]
        lang = m["original_language"]
        t_date = m["theatrical_release_date"]
        print(f"  • [{mid}] {title} ({lang}) -> Theatrical: {t_date}")

        # Find poster file
        p_path = m["poster_path"]
        local_poster = None
        if p_path:
            clean_name = os.path.basename(p_path)
            cand1 = os.path.join("media/posters/tmdb", clean_name)
            cand2 = os.path.join("media/posters/tmdb", f"movie-{mid}.jpg")
            if os.path.exists(cand1):
                local_poster = cand1
            elif os.path.exists(cand2):
                local_poster = cand2

        if not local_poster or not os.path.exists(local_poster):
            print(f"    ⚠️ Poster not found for movie {mid}")
            continue

        poster_img = Image.open(local_poster)

        # Style 1: Hero Stage
        # Instagram Portrait (1080 x 1350)
        ig_hero = render_advanced_future_template(
            poster_source=poster_img,
            movie_data=m,
            target_w=1080,
            target_h=1350,
            style="hero_stage"
        )
        ig_hero_path = f"{OUT_DIR}/instagram/{mid}_{title.lower().replace(' ', '_')[:25]}_hero.jpg"
        ig_hero.save(ig_hero_path, "JPEG", quality=95)
        print(f"    ✅ Instagram (Hero Stage): {ig_hero_path}")

        # Pinterest Tall (1000 x 1500)
        pin_hero = render_advanced_future_template(
            poster_source=poster_img,
            movie_data=m,
            target_w=1000,
            target_h=1500,
            style="hero_stage"
        )
        pin_hero_path = f"{OUT_DIR}/pinterest/{mid}_{title.lower().replace(' ', '_')[:25]}_hero.jpg"
        pin_hero.save(pin_hero_path, "JPEG", quality=95)
        print(f"    ✅ Pinterest (Hero Stage): {pin_hero_path}")

        # Style 2: IMAX Full-Bleed
        # Instagram Portrait (1080 x 1350)
        ig_imax = render_advanced_future_template(
            poster_source=poster_img,
            movie_data=m,
            target_w=1080,
            target_h=1350,
            style="imax_fullbleed"
        )
        ig_imax_path = f"{OUT_DIR}/instagram/{mid}_{title.lower().replace(' ', '_')[:25]}_imax.jpg"
        ig_imax.save(ig_imax_path, "JPEG", quality=95)
        print(f"    ✅ Instagram (IMAX Full-Bleed): {ig_imax_path}")

        # Pinterest Tall (1000 x 1500)
        pin_imax = render_advanced_future_template(
            poster_source=poster_img,
            movie_data=m,
            target_w=1000,
            target_h=1500,
            style="imax_fullbleed"
        )
        pin_imax_path = f"{OUT_DIR}/pinterest/{mid}_{title.lower().replace(' ', '_')[:25]}_imax.jpg"
        pin_imax.save(pin_imax_path, "JPEG", quality=95)
        print(f"    ✅ Pinterest (IMAX Full-Bleed): {pin_imax_path}")

    print("\n🎉 Sample generation complete!")

if __name__ == "__main__":
    main()
