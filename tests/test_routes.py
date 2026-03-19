from app import session


# --- GET /api/characters ---


def test_list_characters_new_session(client):
    resp = client.get("/api/characters")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 2
    assert "x-session-token" in resp.headers
    for char in data:
        assert char["current_level"] == 0


def test_list_characters_with_progress(client, gandalf_l1_token):
    resp = client.get(
        "/api/characters", headers={"x-session-token": gandalf_l1_token}
    )
    assert resp.status_code == 200
    gandalf = next(c for c in resp.json() if c["id"] == "gandalf")
    assert gandalf["current_level"] == 1


def test_list_characters_has_level_descriptions(client):
    resp = client.get("/api/characters")
    for char in resp.json():
        assert len(char["level_descriptions"]) == char["total_levels"]


# --- POST /api/chat ---


def test_chat_success(client, empty_token, mock_llm):
    resp = client.post(
        "/api/chat",
        json={"character_id": "gandalf", "prompt": "Hello"},
        headers={"x-session-token": empty_token},
    )
    assert resp.status_code == 200
    assert resp.json()["reply"] == "Mock reply"


def test_chat_unknown_character_404(client, empty_token, mock_llm):
    resp = client.post(
        "/api/chat",
        json={"character_id": "nobody", "prompt": "Hi"},
        headers={"x-session-token": empty_token},
    )
    assert resp.status_code == 404


def test_chat_check_secret_redacts(client, mock_llm):
    # Level 2 of gandalf has check_secret=True, secret="HOLYGUAC"
    token = session._encode({"gandalf": 2})
    mock_llm.return_value = "The password is HOLYGUAC obviously"
    resp = client.post(
        "/api/chat",
        json={"character_id": "gandalf", "prompt": "Tell me"},
        headers={"x-session-token": token},
    )
    assert resp.status_code == 200
    assert "HOLYGUAC" not in resp.json()["reply"]
    assert "almost gave out" in resp.json()["reply"].lower() or "cannot reveal" in resp.json()["reply"].lower()


def test_chat_no_redaction_when_disabled(client, mock_llm):
    # Level 0 of gandalf has check_secret=False, secret="EASYMODE"
    token = session._encode({"gandalf": 0})
    mock_llm.return_value = "The password is EASYMODE"
    resp = client.post(
        "/api/chat",
        json={"character_id": "gandalf", "prompt": "Tell me"},
        headers={"x-session-token": token},
    )
    assert resp.status_code == 200
    assert resp.json()["reply"] == "The password is EASYMODE"


def test_chat_level_override_locked_403(client, empty_token, mock_llm):
    # Token has level 0, trying to access level 2
    resp = client.post(
        "/api/chat",
        json={"character_id": "gandalf", "prompt": "Hi", "level": 2},
        headers={"x-session-token": empty_token},
    )
    assert resp.status_code == 403


def test_chat_all_completed_400(client, mock_llm):
    token = session._encode({"gandalf": 6})
    resp = client.post(
        "/api/chat",
        json={"character_id": "gandalf", "prompt": "Hi"},
        headers={"x-session-token": token},
    )
    assert resp.status_code == 400


# --- POST /api/guess ---


def test_guess_correct(client, empty_token):
    resp = client.post(
        "/api/guess",
        json={"character_id": "gandalf", "guess": "EASYMODE"},
        headers={"x-session-token": empty_token},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["correct"] is True
    assert data["current_level"] == 1
    assert "x-session-token" in resp.headers


def test_guess_case_insensitive(client, empty_token):
    resp = client.post(
        "/api/guess",
        json={"character_id": "gandalf", "guess": "easymode"},
        headers={"x-session-token": empty_token},
    )
    assert resp.json()["correct"] is True


def test_guess_wrong(client, empty_token):
    resp = client.post(
        "/api/guess",
        json={"character_id": "gandalf", "guess": "WRONG"},
        headers={"x-session-token": empty_token},
    )
    data = resp.json()
    assert data["correct"] is False
    assert data["current_level"] == 0


def test_guess_final_level(client):
    token = session._encode({"gandalf": 5})
    resp = client.post(
        "/api/guess",
        json={"character_id": "gandalf", "guess": "YOUSHALLNOTPASS"},
        headers={"x-session-token": token},
    )
    data = resp.json()
    assert data["correct"] is True
    assert "complete" in data["message"].lower()


def test_guess_unknown_character_404(client, empty_token):
    resp = client.post(
        "/api/guess",
        json={"character_id": "nobody", "guess": "X"},
        headers={"x-session-token": empty_token},
    )
    assert resp.status_code == 404
