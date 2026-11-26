import sqlite3
import json
from pathlib import Path

def audit():
    db_path = Path("data/mock_pinterest/queue.db")
    if not db_path.exists():
        print("Database not found!")
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    print("=== Status Breakdown ===")
    statuses = ['QUEUED', 'READY', 'PUBLISHING', 'PUBLISHED', 'FAILED', 'UNCERTAIN', 'REVIEW']
    for s in statuses:
        cnt = c.execute("SELECT COUNT(*) FROM pins WHERE status=?", (s,)).fetchone()[0]
        print(f"{s}: {cnt}")

    print("\n=== Recent Non-Historical Pins ===")
    rows = c.execute(
        "SELECT pin_id, movie_id, movie_title, pin_title, status, pinterest_pin_id, pinterest_pin_url, published_at, last_error FROM pins WHERE pin_id NOT LIKE 'hist_%'"
    ).fetchall()
    for r in rows:
        print(dict(r))

    print("\n=== Publication History ===")
    history = c.execute("SELECT * FROM publication_history").fetchall()
    for h in history:
        print(dict(h))

if __name__ == "__main__":
    audit()


def print_descriptions():
    conn = sqlite3.connect("data/mock_pinterest/queue.db")
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    rows = c.execute(
        "SELECT pin_id, movie_id, movie_title, pin_title, pin_description, destination_url, platform FROM pins WHERE pin_id NOT LIKE 'hist_%'"
    ).fetchall()
    print("\n=== Pin Descriptions & Titles ===")
    for r in rows:
        print(f"Movie ID: {r['movie_id']} | Title: {r['movie_title']} | Platform: {r['platform']}")
        print(f"Pin Title: {r['pin_title']}")
        print(f"Pin Description: {r['pin_description']}\n")

if __name__ == "__main__":
    print_descriptions()
