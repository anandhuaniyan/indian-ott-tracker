"""
message_builder.py
Utility to construct the ChatGPT draft message from a READY_FOR_AI package.
"""
import json
from pathlib import Path


def load_manifest(package_dir: Path) -> dict:
    manifest_path = package_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"manifest.json not found in {package_dir}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def load_prompt(package_dir: Path) -> str:
    prompt_path = package_dir / "prompt.txt"
    if not prompt_path.is_file():
        raise FileNotFoundError(f"prompt.txt not found in {package_dir}")
    return prompt_path.read_text(encoding="utf-8").strip()


def build_message(package_dir: Path) -> str:
    """Compose the full message to paste into ChatGPT.

    The format follows the specification in the user request.
    """
    manifest = load_manifest(package_dir)
    prompt = load_prompt(package_dir)
    # Pretty‑print manifest JSON with indentation for readability.
    manifest_pretty = json.dumps(manifest, indent=2, ensure_ascii=False)
    message = (
        "Generate the social-media creatives for this movie using the attached source artwork.\n\n"
        "MOVIE METADATA\n"
        f"{manifest_pretty}\n\n"
        "DESIGN INSTRUCTIONS\n"
        f"{prompt}\n"
    )
    return message
