from app.config import Settings


def test_is_production_true(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    s = Settings()
    assert s.is_production is True


def test_is_production_false_default():
    s = Settings(environment="development")
    assert s.is_production is False


def test_gemini_api_keys_filters_empty():
    s = Settings(gemini_api_key="k1", gemini_api_key_2="", gemini_api_key_3="k3")
    keys = s.gemini_api_keys()
    assert keys == ["k1", "k3"]


def test_gemini_api_keys_all_empty():
    s = Settings(
        gemini_api_key="",
        gemini_api_key_2="",
        gemini_api_key_3="",
        gemini_api_key_4="",
        gemini_api_key_5="",
        gemini_api_key_6="",
        gemini_api_key_7="",
        gemini_api_key_8="",
        gemini_api_key_9="",
        gemini_api_key_10="",
    )
    keys = s.gemini_api_keys()
    assert keys == []
