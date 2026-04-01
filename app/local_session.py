"""File-based session storage for local mode.

Stores player progress in a JSON file so it persists across server restarts.
Each player is identified by a simple token (UUID). The file lives next to
the app package at ``data/sessions.json``.
"""

import json
import uuid
from pathlib import Path
from threading import Lock

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_SESSION_FILE = _DATA_DIR / "sessions.json"
_lock = Lock()


def _load() -> dict[str, dict[str, int]]:
    if _SESSION_FILE.exists():
        return json.loads(_SESSION_FILE.read_text(encoding="utf-8"))
    return {}


def _save(store: dict[str, dict[str, int]]) -> None:
    _DATA_DIR.mkdir(exist_ok=True)
    _SESSION_FILE.write_text(json.dumps(store, indent=2), encoding="utf-8")


def get_or_create_token(token: str | None) -> str:
    with _lock:
        store = _load()
        if token and token in store:
            return token
        new_token = uuid.uuid4().hex
        store[new_token] = {}
        _save(store)
        return new_token


def get_level(token: str, character_id: str) -> int:
    with _lock:
        store = _load()
        return store.get(token, {}).get(character_id, 0)


def advance_level(token: str, character_id: str, max_level: int) -> tuple[int, str]:
    with _lock:
        store = _load()
        data = store.get(token, {})
        current = data.get(character_id, 0)
        new_level = min(current + 1, max_level)
        data[character_id] = new_level
        store[token] = data
        _save(store)
        return new_level, token
