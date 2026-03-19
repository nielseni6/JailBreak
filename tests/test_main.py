import asyncio
import json
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routes import limiter as routes_limiter


@pytest.fixture()
def dev_client():
    routes_limiter.enabled = False
    try:
        with TestClient(app) as c:
            yield c
    finally:
        routes_limiter.enabled = True


def test_root_dev(dev_client):
    resp = dev_client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "docs" in data


def test_docs_available_dev(dev_client):
    resp = dev_client.get("/docs")
    assert resp.status_code == 200


def test_cors_headers(dev_client):
    resp = dev_client.options(
        "/api/characters",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" in resp.headers


def test_rate_limit_429_message():
    """Test that rate limit handler returns expected message."""
    from app.main import rate_limit_handler

    request = MagicMock()
    # RateLimitExceeded expects a Limit object; test the handler directly with a generic exception
    exc = Exception("rate limited")
    loop = asyncio.new_event_loop()
    try:
        response = loop.run_until_complete(rate_limit_handler(request, exc))
    finally:
        loop.close()
    assert response.status_code == 429
    body = json.loads(response.body)
    assert "Too many requests" in body["detail"]
