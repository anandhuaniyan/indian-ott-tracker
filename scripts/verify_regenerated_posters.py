import hashlib
import json
import sqlite3
from pathlib import Path
from PIL import Image

db_path = Path("data/mock_pinterest/queue.db")
conn = sqlite3.connect(str(db_path))
conn.row_factory = sqlite3.Row
rows = conn.execute(
    """
    SELECT pin_id, movie_id, movie_title, pin_type, platform, destination_url, image_path, generated_at
    FROM pins
    WHERE status = 'READY'
    ORDER BY created_at ASC, pin_id ASC
    LIMIT 10
    """
).fetchall()

results = []
for r in rows:
    p = Path(r["image_path"])
    assert p.exists(), f"Missing file: {p}"
    with Image.open(p) as img:
        w, h = img.size
        assert (w, h) == (1000, 1500), f"Bad dimensions {img.size} for {p}"
    raw = p.read_bytes()
    hsh = hashlib.sha256(raw).hexdigest()
    results.append({
        "pin_id": r["pin_id"],
        "movie_id": r["movie_id"],
        "movie_title": r["movie_title"],
        "pin_type": r["pin_type"],
        "platform": r["platform"],
        "destination_url": r["destination_url"],
        "image_path": str(p),
        "dimensions": f"{w}x{h}",
        "size_bytes": len(raw),
        "size_kb": round(len(raw) / 1024, 1),
        "sha256": hsh,
        "generated_at": r["generated_at"],
    })

telemetry = {
    "model_name": "ByteDance SDXL-Lightning 4-step (safetensors)",
    "checkpoint_path": r"C:\Users\anadh\Development\indian-ott-tracker-worktree\models\checkpoints\sdxl_lightning_4step.safetensors",
    "device": "NVIDIA GeForce RTX 2080 SUPER",
    "total_regenerated": len(results),
    "pins": results
}

out_path = Path("media/mock_pinterest/logs/sdxl_regeneration_telemetry.json")
out_path.write_text(json.dumps(telemetry, indent=2), encoding="utf-8")
print("Wrote telemetry to:", out_path)
print(f"Total verified pins: {len(results)}\n")
print(f"{'ID':<7} {'Title':<22} {'Platform':<18} {'Dims':<10} {'Size (KB)':<10} {'SHA-256':<64}")
print("-" * 135)
for res in results:
    print(f"{res['movie_id']:<7} {res['movie_title'][:21]:<22} {res['platform'][:17]:<18} {res['dimensions']:<10} {res['size_kb']:<10} {res['sha256']}")
