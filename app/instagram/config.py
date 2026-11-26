"""Configuration for Instagram automated posting."""

from __future__ import annotations

import os
from datetime import timedelta, timezone
from pathlib import Path

# Singapore is UTC+8 (no daylight saving time)
SINGAPORE_TZ = timezone(timedelta(hours=8), name="SGT")

# Project directories
WORKTREE_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker-worktree")
MAIN_REPO_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker")
MEDIA_INSTAGRAM_DIR = MAIN_REPO_DIR / "media" / "instagram"
try:
    MEDIA_INSTAGRAM_DIR.mkdir(parents=True, exist_ok=True)
except (PermissionError, OSError):
    pass

DATA_DIR = WORKTREE_DIR / "data" / "instagram"
try:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
except (PermissionError, OSError):
    pass
DB_PATH = DATA_DIR / "queue.db"

LOGS_DIR = WORKTREE_DIR / "media" / "instagram" / "logs"
try:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
except (PermissionError, OSError):
    pass
AUDIT_LOG_PATH = LOGS_DIR / "automation_audit.jsonl"
PID_FILE_PATH = WORKTREE_DIR / "media" / "instagram" / "instagram_worker.pid"

# Meta Graph API Settings
META_GRAPH_API_VERSION = "v26.0"
GRAPH_API_BASE = f"https://graph.facebook.com/{META_GRAPH_API_VERSION}"
DEFAULT_INSTAGRAM_ACCOUNT_ID = "17841422260781741"
DEFAULT_ACCESS_TOKEN = (
    "EAAPhJMWSFq0BSgZA6bHcJQRKasXQAEQ5o3xIX3h5cgWD6BN0zTyNLpInd6mpx7u0bEGauVGm5DIRbcr4ymNj4JNkxUlg9jlcwkZBZCfYOXiGuShl5ZAfZBFKeBpD9BmodMNSES2RvgE5OwOyIvPQN97BkPNYvUAoXCPphx6wLlYcXXhcCzxNlNx5g70ijZBAKE"
)

# Publishing constraints
DAILY_POST_CAP = 100
MIN_DELAY_SECONDS = 60
MAX_DELAY_SECONDS = 90

# Language prioritizing
INDIAN_LANGUAGES = ["hi", "ml", "ta", "te", "kn", "mr", "bn", "pa", "gu", "or", "as"]

# Blacklisted series / TV titles
EXCLUDED_TITLES = {
    "teen tigada",
    "mr & mrs office",
    "mr and mrs office",
    "campus diaries",
    "manglik",
    "the altruists",
}
