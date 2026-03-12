import uuid

# session_token -> { character_id -> current_level (0-indexed) }
_sessions: dict[str, dict[str, int]] = {}


def get_or_create_token(token: str | None) -> str:
    """Return existing token or mint a new one."""
    if token and token in _sessions:
        return token
    new = uuid.uuid4().hex
    _sessions[new] = {}
    return new


def get_level(token: str, character_id: str) -> int:
    return _sessions.get(token, {}).get(character_id, 0)


def advance_level(token: str, character_id: str) -> int:
    """Increment and return the new level."""
    session = _sessions.setdefault(token, {})
    current = session.get(character_id, 0)
    session[character_id] = current + 1
    return current + 1
