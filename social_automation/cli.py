#!/usr/bin/env python
"""Command-line interface for social automation pipeline.
Provides commands to collect movie data, generate creatives, and check status.
"""
import argparse
import re
import os
import shutil
import sys
from pathlib import Path

from .collector import run as collect_run
from .state import get_state, set_state, JobState
from .providers.simple_generator import generate_creatives
try:
    from .providers.gemini import GeminiProvider
except ModuleNotFoundError:
    GeminiProvider = None

def cmd_add(movie_id: int):
    """Queue movie for collection and run collector immediately for now."""
    collect_run(movie_id)
    print(f"[INFO] Collected data for movie {movie_id}")

def cmd_generate(movie_id: int, provider: str = 'simple'):
    """Generate creatives for a specific movie ID."""
    """Generate Instagram and Pinterest creatives for the movie."""
    if provider == 'gemini':
        provider_instance = GeminiProvider()
        result = provider_instance.generate(movie_id)
    else:
        result = generate_creatives(movie_id)
    print(f"[INFO] Generated creatives for movie {movie_id}")
    print(f"Instagram: {result['instagram']}")
    print(f"Pinterest: {result['pinterest']}")
    print(f"[INFO] Generated creatives for movie {movie_id}")
    print(f"Instagram: {result['instagram']}")
    print(f"Pinterest: {result['pinterest']}")

def cmd_status(movie_id: int = None):
    """Print job state(s). If movie_id is None, list all states."""
    if movie_id is None:
        # List all states from state file
        from .state import _load_state
        all_states = _load_state()
        for mid, st in all_states.items():
            print(f"Movie {mid}: {st}")
        return
    state_val = get_state(movie_id)
    print(f"Job state for movie {movie_id}: {state_val or 'UNKNOWN'}")
    # Show generated files if exist
    generated_dir = Path(__file__).parent / 'generated'
    for entry in generated_dir.iterdir():
        if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
            insta = entry / 'instagram.jpg'
            pin = entry / 'pinterest.jpg'
            print(f"Instagram file: {insta if insta.exists() else 'Missing'}")
            print(f"Pinterest file: {pin if pin.exists() else 'Missing'}")
            break

def cmd_collect():
    """Process all ready_for_ai folders, generate creatives, and update state to waiting for approval."""
    ready_dir = Path(__file__).parent / "ready_for_ai"
    if not ready_dir.is_dir():
        print("[INFO] No ready_for_ai directory found.")
        return
    for entry in ready_dir.iterdir():
        if entry.is_dir():
            m = re.match(r"^(\\d+)_", entry.name)
            if not m:
                continue
            movie_id = int(m.group(1))
            print(f"[INFO] Generating creatives for movie {movie_id}")
            result = generate_creatives(movie_id)
            # Move generated files to generated/<folder>
            gen_parent = Path(__file__).parent / "generated"
            gen_parent.mkdir(exist_ok=True)
            dest_dir = gen_parent / entry.name
            dest_dir.mkdir(parents=True, exist_ok=True)
            for name in ("instagram.jpg", "pinterest.jpg"):
                src = gen_parent / name
                if src.exists():
                    shutil.move(str(src), str(dest_dir / name))
            set_state(movie_id, JobState.WAITING_FOR_APPROVAL)
    print("[INFO] Collect run completed.")

def main(argv=None):
    parser = argparse.ArgumentParser(prog='social_automation')
    subparsers = parser.add_subparsers(dest='command')

    add_parser = subparsers.add_parser('add', help='Collect movie data')
    add_parser.add_argument('movie_id', type=int)

    gen_parser = subparsers.add_parser('generate', help='Generate creatives')
    gen_parser.add_argument('movie_id', type=int)
    gen_parser.add_argument('--provider', choices=['simple','gemini'], default='simple', help='Select image generation provider')

    # Collect command processes queued ready_for_ai folders
    collect_parser = subparsers.add_parser('collect', help='Process queued movies and generate creatives')

    status_parser = subparsers.add_parser('status', help='Show job status')
    status_parser.add_argument('movie_id', type=int, nargs='?')

    args = parser.parse_args(argv)
    if args.command == 'add':
        cmd_add(args.movie_id)
    elif args.command == 'generate':
        cmd_generate(args.movie_id, provider=args.provider)
    elif args.command == 'collect':
        cmd_collect()
    elif args.command == 'status':
        # status may have optional movie_id
        cmd_status(args.movie_id if hasattr(args, 'movie_id') else None)
    else:
        parser.print_help()
        sys.exit(1)

if __name__ == '__main__':
    main()

