from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import session
from app.routes import limiter as routes_limiter


@pytest.fixture()
def client():
    """TestClient with rate limiter disabled."""
    routes_limiter.enabled = False
    try:
        with TestClient(app) as c:
            yield c
    finally:
        routes_limiter.enabled = True


@pytest.fixture()
def empty_token():
    return session._encode({})


@pytest.fixture()
def gandalf_l1_token():
    return session._encode({"gandalf": 1})


@pytest.fixture()
def mock_llm():
    with patch("app.llm.chat", return_value="Mock reply") as m:
        yield m
