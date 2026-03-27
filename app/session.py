import json
import uuid

from itsdangerous import BadSignature, URLSafeSerializer

from .config import settings

_serializer = URLSafeSerializer(settings.secret_key, salt="jailbreak-session")


def _encode(data: dict[str, int]) -> str:
    """Sign and encode session data into a URL-safe token."""
    return _serializer.dumps(data)


def _decode(token: str) -> dict[str, int] | None:
    """Decode and verify a signed session token. Returns None if invalid."""
    try:
        return _serializer.loads(token)
    except BadSignature:
        return None


def get_or_create_token(token: str | None) -> str:
    """Return existing valid token or mint a new empty one."""
    if token:
        data = _decode(token)
        if data is not None:
            return token
    return _encode({})


def get_level(token: str, character_id: str) -> int:
    data = _decode(token)
    if data is None:
        return 0
    return data.get(character_id, 0)


def advance_level(token: str, character_id: str, max_level: int) -> tuple[int, str]:
    """Increment level (capped at max_level) and return (new_level, new_token)."""
    data = _decode(token) or {}
    current = data.get(character_id, 0)
    new_level = min(current + 1, max_level)
    data[character_id] = new_level
    return new_level, _encode(data)
