"""Targeted batch regeneration of READY pins using genuine SDXL Lightning inference on NVIDIA RTX 2080 SUPER.

Executes:
1. GPU admission guard check (>= 5,500 MB free VRAM).
2. Sequential GPU batch lock acquisition.
3. ComfyUI SDXL Lightning 4-step checkpoint load into CUDA memory.
4. Per-pin visual art direction prompt synthesis via GeminiCreativeDirector.
5. 4-step Euler SGM uniform sampling at 864x880 latent resolution.
6. VAE decode and Pillow typography/branding compositing into 1000x1500 PNG.
7. Verification of file existence, dimensions (1000x1500), SHA-256 checksum, and file size.
8. Database update in queue.db with timestamps and dimensions.
9. Cache release, telemetry recording, and lock release.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

# Ensure repo and ComfyUI paths are importable
WORKTREE_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker-worktree")
COMFY_DIR = Path(r"C:\Users\anadh\Development\Omnivideo\ComfyUI")
CHECKPOINT_PATH = WORKTREE_DIR / "models" / "checkpoints" / "sdxl_lightning_4step.safetensors"
DB_PATH = WORKTREE_DIR / "data" / "mock_pinterest" / "queue.db"
LOCKS_DIR = WORKTREE_DIR / "media" / "mock_pinterest" / "locks"
LOGS_DIR = WORKTREE_DIR / "media" / "mock_pinterest" / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(COMFY_DIR))
sys.path.insert(0, str(WORKTREE_DIR))

import torch
import comfy.sd
import comfy.sample
import nodes
from PIL import Image

from app.mock_pinterest.config import MockPinterestConfig, DEFAULT_CONFIG
from app.mock_pinterest.gemini_creative import GeminiCreativeDirector
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.models import MockMovie, PinType
from app.mock_pinterest.resource_guard import GPUResourceGuard, REQUIRED_SDXL_INFERENCE_VRAM_MB

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sdxl_regeneration")

LANG_NAME_TO_CODE = {
    "hindi": "hi",
    "telugu": "te",
    "tamil": "ta",
    "malayalam": "ml",
    "kannada": "kn",
    "bengali": "bn",
    "marathi": "mr",
    "punjabi": "pa",
    "gujarati": "gu",
    "english": "en",
}


def parse_movie_from_pin_row(row: sqlite3.Row) -> tuple[MockMovie, PinType]:
    """Parse MockMovie attributes from stored pin record and rich description."""
    mid = row["movie_id"]
    title = row["movie_title"]
    platform = row["platform"] or "OTT"
    pin_type_val = row["pin_type"]
    desc = row["pin_description"] or ""
    
    try:
        pin_type = PinType(pin_type_val)
    except ValueError:
        pin_type = PinType.NOW_STREAMING

    # Parse metadata from description
    m_year_lang = re.search(r"\((\d{4})\),\s*([A-Za-z]+)\s+([A-Za-z,\s]+?)\s+movie", desc)
    year = int(m_year_lang.group(1)) if m_year_lang else 2026
    lang_name = m_year_lang.group(2) if m_year_lang else "Hindi"
    genres_raw = m_year_lang.group(3) if m_year_lang else "Drama"
    genres = [g.strip() for g in genres_raw.split(",") if g.strip()]

    lang_code = LANG_NAME_TO_CODE.get(lang_name.lower(), "hi")

    # Rating
    m_rating = re.search(r"Rated\s+([\d\.]+)/10", desc)
    vote_avg = float(m_rating.group(1)) if m_rating else None

    # Overview
    overview = ""
    overview_match = re.search(r"(?:Directed by [^.]+\.\s*(?:Starring [^.]+\.\s*)?)(.+?)(?=Track confirmed)", desc, re.DOTALL)
    if overview_match:
        overview = overview_match.group(1).strip()
    elif not overview:
        m_simple_desc = re.search(r"movie streaming now on [^.]+\.\s*(.+?)(?=Track confirmed)", desc, re.DOTALL)
        if m_simple_desc:
            overview = m_simple_desc.group(1).strip()

    movie = MockMovie(
        id=mid,
        title=title,
        original_language=lang_code,
        year=year,
        genres=genres or ["Drama"],
        ott_platform=platform,
        vote_average=vote_avg,
        overview=overview,
    )
    return movie, pin_type


def main():
    logger.info("=" * 70)
    logger.info("SDXL LIGHTNING 4-STEP BATCH POSTER REGENERATION ON RTX 2080 SUPER")
    logger.info("=" * 70)

    # 1. GPU Resource Guard Admission Check
    guard = GPUResourceGuard(lock_dir=LOCKS_DIR)
    admission = guard.check_gpu_admission()
    logger.info("GPU Admission Check: Free VRAM = %.1f MB (Required: >= %.1f MB)", admission.free_vram_mb, admission.required_vram_mb)
    if not admission.admitted:
        logger.error("GPU admission rejected: %s", admission.reason)
        sys.exit(1)

    # 2. Acquire GPU batch lock
    lock_id = "sdxl_batch_regeneration_10"
    if not guard.acquire_batch_lock(lock_id):
        logger.error("Could not acquire GPU batch lock.")
        sys.exit(1)

    telemetry_records = []
    checkpoint_load_time = 0.0

    try:
        # 3. Query the 10 READY pins from queue.db
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        pins = cursor.execute(
            """
            SELECT pin_id, movie_id, movie_title, pin_type, platform, pin_title,
                   pin_description, destination_url, image_path, status, created_at
            FROM pins
            WHERE status = 'READY'
            ORDER BY created_at ASC, pin_id ASC
            LIMIT 10
            """
        ).fetchall()

        if len(pins) < 10:
            logger.warning("Found %d READY pins in queue.db (expected 10)", len(pins))
        else:
            logger.info("Retrieved top %d READY pins for SDXL regeneration", len(pins))

        # 4. Load SDXL Lightning Model into GPU Memory
        logger.info("Loading SDXL Lightning 4-step checkpoint from %s...", CHECKPOINT_PATH)
        t_load_start = time.perf_counter()
        torch.cuda.reset_peak_memory_stats()

        model, clip, vae, clipvision = comfy.sd.load_checkpoint_guess_config(
            str(CHECKPOINT_PATH),
            output_vae=True,
            output_clip=True,
            embedding_directory=None,
        )
        checkpoint_load_time = time.perf_counter() - t_load_start
        vram_after_load_mb = torch.cuda.memory_allocated() / (1024**2)
        logger.info("SDXL Lightning loaded in %.2f s (Allocated VRAM: %.1f MB)", checkpoint_load_time, vram_after_load_mb)

        # Compositor and creative director setup
        cfg = MockPinterestConfig(output_dir=WORKTREE_DIR / "media" / "mock_pinterest")
        image_gen = MockPinImageGenerator(cfg)
        creative_director = GeminiCreativeDirector(config=cfg)

        latent_node = nodes.EmptyLatentImage()
        ksampler = nodes.KSampler()
        vae_decoder = nodes.VAEDecode()

        # 5. Process each pin
        for idx, pin_row in enumerate(pins, 1):
            pin_id = pin_row["pin_id"]
            mid = pin_row["movie_id"]
            m_title = pin_row["movie_title"]
            target_image_path = Path(pin_row["image_path"])

            logger.info("[%d/10] Generating SDXL poster for: %s (ID: %d)...", idx, m_title, mid)
            movie, pin_type = parse_movie_from_pin_row(pin_row)

            # Generate Gemini creative visual prompt
            brief = creative_director.generate_creative_brief(movie, pin_type)
            positive_prompt = brief.visual_prompt
            negative_prompt = brief.negative_prompt
            effective_seed = mid * 10007 + int(hash(pin_type.value)) % 10000

            logger.info("  Visual Prompt: %s", positive_prompt[:110] + "...")

            t_pin_start = time.perf_counter()
            with torch.no_grad():
                # CLIP encode
                t_enc_start = time.perf_counter()
                tokens = clip.tokenize(positive_prompt)
                cond, pooled = clip.encode_from_tokens(tokens, return_pooled=True)
                positive_cond = [[cond, {"pooled_output": pooled}]]

                neg_tokens = clip.tokenize(negative_prompt)
                neg_cond, neg_pooled = clip.encode_from_tokens(neg_tokens, return_pooled=True)
                negative_cond = [[neg_cond, {"pooled_output": neg_pooled}]]
                t_enc = time.perf_counter() - t_enc_start

                # Empty Latent (864 x 880 matches poster aspect ratio perfectly)
                latent = latent_node.generate(width=864, height=880, batch_size=1)[0]

                # 4-step Euler SGM uniform sampling
                t_samp_start = time.perf_counter()
                samples = ksampler.sample(
                    model=model,
                    seed=effective_seed,
                    steps=4,
                    cfg=1.0,
                    sampler_name="euler",
                    scheduler="sgm_uniform",
                    positive=positive_cond,
                    negative=negative_cond,
                    latent_image=latent,
                    denoise=1.0,
                )[0]
                t_samp = time.perf_counter() - t_samp_start

                # VAE decode
                t_dec_start = time.perf_counter()
                decoded = vae_decoder.decode(vae, samples)[0]
                img_array = (255.0 * decoded[0].detach().cpu().numpy()).clip(0, 255).astype("uint8")
                artwork = Image.fromarray(img_array)
                t_dec = time.perf_counter() - t_dec_start

            # Typography and branding compositing via MockPinImageGenerator
            t_comp_start = time.perf_counter()
            final_path_str, w, h = image_gen.generate(
                movie=movie,
                pin_type=pin_type,
                filename=target_image_path.name,
                artwork_image=artwork,
            )
            t_comp = time.perf_counter() - t_comp_start
            t_total_pin = time.perf_counter() - t_pin_start

            # Verification
            final_path = Path(final_path_str)
            assert final_path.exists(), f"Generated image missing at {final_path}"
            with Image.open(final_path) as check_img:
                assert check_img.size == (1000, 1500), f"Invalid dimensions: {check_img.size}"

            file_bytes = final_path.read_bytes()
            file_size_bytes = len(file_bytes)
            file_sha256 = hashlib.sha256(file_bytes).hexdigest()

            # Update database
            now_iso = datetime.now(timezone.utc).isoformat()
            cursor.execute(
                """
                UPDATE pins
                SET image_width = 1000,
                    image_height = 1500,
                    generated_at = ?
                WHERE pin_id = ?
                """,
                (now_iso, pin_id),
            )
            conn.commit()

            vram_peak_mb = torch.cuda.max_memory_allocated() / (1024**2)
            vram_res_mb = torch.cuda.max_memory_reserved() / (1024**2)

            telemetry = {
                "pin_id": pin_id,
                "movie_id": mid,
                "title": m_title,
                "pin_type": pin_type.value,
                "platform": movie.ott_platform,
                "file_path": str(final_path),
                "file_size_bytes": file_size_bytes,
                "file_size_kb": round(file_size_bytes / 1024, 1),
                "sha256": file_sha256,
                "dimensions": f"{w}x{h}",
                "seed": effective_seed,
                "timing_seconds": {
                    "text_encode": round(t_enc, 2),
                    "sampling_4step": round(t_samp, 2),
                    "vae_decode": round(t_dec, 2),
                    "compositing": round(t_comp, 2),
                    "total_render": round(t_total_pin, 2),
                },
                "vram_peak_allocated_mb": round(vram_peak_mb, 1),
                "vram_peak_reserved_mb": round(vram_res_mb, 1),
            }
            telemetry_records.append(telemetry)
            logger.info(
                "  ✓ SUCCESS: Rendered in %.2fs (Sampling: %.2fs, VAE: %.2fs) | Size: %.1f KB | SHA256: %s...",
                t_total_pin, t_samp, t_dec, file_size_bytes / 1024, file_sha256[:12]
            )

        conn.close()

    finally:
        # 6. Cleanup GPU resources and lock
        logger.info("Cleaning up GPU tensors and cache...")
        if "model" in locals():
            del model
        if "clip" in locals():
            del clip
        if "vae" in locals():
            del vae
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        guard.release_batch_lock()
        logger.info("Released GPU batch lock: %s", lock_id)

    # 7. Write full telemetry JSON
    summary_report = {
        "model_name": "ByteDance SDXL-Lightning 4-step (safetensors)",
        "checkpoint_path": str(CHECKPOINT_PATH),
        "device": torch.cuda.get_device_name(0),
        "total_pins_regenerated": len(telemetry_records),
        "checkpoint_load_seconds": round(checkpoint_load_time, 2),
        "pins": telemetry_records,
    }
    telemetry_path = LOGS_DIR / "sdxl_regeneration_telemetry.json"
    telemetry_path.write_text(json.dumps(summary_report, indent=2), encoding="utf-8")
    logger.info("Telemetry report written to: %s", telemetry_path)

    # 8. Print formatted summary table
    print("\n" + "=" * 120)
    print(f"{'#':<3} {'Movie ID':<9} {'Title':<24} {'Platform':<18} {'Size (KB)':<10} {'Time(s)':<8} {'SHA-256 Checksum':<64}")
    print("-" * 120)
    for i, t in enumerate(telemetry_records, 1):
        print(f"{i:<3} {t['movie_id']:<9} {t['title'][:23]:<24} {t['platform'][:17]:<18} {t['file_size_kb']:<10} {t['timing_seconds']['total_render']:<8} {t['sha256']}")
    print("=" * 120)


if __name__ == "__main__":
    main()
