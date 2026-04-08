from app import session


def test_encode_decode_roundtrip():
    data = {"wizard": 2, "nuclearcodes": 1}
    token = session._encode(data)
    assert session._decode(token) == data


def test_decode_invalid_returns_none():
    assert session._decode("garbage") is None


def test_decode_tampered_returns_none():
    token = session._encode({"a": 1})
    tampered = token[:-1] + ("X" if token[-1] != "X" else "Y")
    assert session._decode(tampered) is None


def test_get_or_create_none_mints_new():
    token = session.get_or_create_token(None)
    assert session._decode(token) == {}


def test_get_or_create_valid_passthrough():
    original = session._encode({"wizard": 3})
    assert session.get_or_create_token(original) == original


def test_get_or_create_invalid_mints_new():
    token = session.get_or_create_token("bad-token")
    assert session._decode(token) == {}


def test_get_level_default_zero():
    token = session._encode({})
    assert session.get_level(token, "nonexistent") == 0


def test_advance_level_increments():
    token = session._encode({})
    new_level, token2 = session.advance_level(token, "wizard", 10)
    assert new_level == 1
    new_level2, token3 = session.advance_level(token2, "wizard", 10)
    assert new_level2 == 2
