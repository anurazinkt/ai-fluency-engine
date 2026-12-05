"""Settings: which mode to run in and where the index lives.

The mode is chosen in this order:
1. the HCCHECK_MODE environment variable
2. "defaultMode" in hccheck.config.json (current folder)
3. "lite"
"""
import json
import os
from pathlib import Path

MODES = ("off", "lite", "full")
CONFIG_FILE = "hccheck.config.json"
DEFAULT_INDEX = Path("data") / "hccheck.sqlite"


def _read_config_file() -> dict:
    path = Path(CONFIG_FILE)
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def default_mode() -> str:
    mode = os.environ.get("HCCHECK_MODE") or _read_config_file().get("defaultMode") or "lite"
    mode = str(mode).lower()
    return mode if mode in MODES else "lite"


def index_path() -> Path:
    value = os.environ.get("HCCHECK_INDEX") or _read_config_file().get("indexPath")
    return Path(value) if value else DEFAULT_INDEX
