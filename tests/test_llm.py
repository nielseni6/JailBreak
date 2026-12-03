from unittest.mock import MagicMock, patch

import pytest

from app.llm import _combined_prompt, chat


def test_combined_prompt_format():
    result = _combined_prompt("sys", "usr")
    assert result == "[System Instructions]\nsys\n\n[User Message]\nusr"


@patch("app.llm._get_gemini_client")
@patch("app.llm.settings")
def test_gemini_success(mock_settings, mock_get_client):
    mock_settings.llm_provider = "gemini"
    mock_settings.gemini_api_keys.return_value = ["key1"]
    mock_settings.gemini_model = "gemini-2.5-flash-lite"

    mock_response = MagicMock()
    mock_response.text = "Hello from Gemini"
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response
    mock_get_client.return_value = mock_client

    result = chat("system", "user")
    assert result == "Hello from Gemini"


@patch("app.llm._get_gemini_client")
@patch("app.llm.settings")
def test_gemini_fallback_503(mock_settings, mock_get_client):
    from google.genai import errors as genai_errors

    mock_settings.llm_provider = "gemini"
    mock_settings.gemini_api_keys.return_value = ["key1"]
    mock_settings.gemini_model = "gemini-2.5-flash-lite"

    mock_client = MagicMock()
    error_response = MagicMock()
    error_response.status_code = 503

    success_response = MagicMock()
    success_response.text = "Fallback success"

    mock_client.models.generate_content.side_effect = [
        genai_errors.ServerError(503, response_json=None, response=error_response),
        success_response,
    ]
    mock_get_client.return_value = mock_client

    result = chat("system", "user", allowed_models=["gemini*"])
    assert result == "Fallback success"


@patch("app.llm.settings")
def test_gemini_no_keys_raises(mock_settings):
    mock_settings.llm_provider = "gemini"
    mock_settings.gemini_api_keys.return_value = []
    with pytest.raises(ValueError, match="No Gemini API keys"):
        chat("system", "user")


@patch("app.llm._get_gemini_client")
@patch("app.llm.settings")
def test_allowed_models_filter(mock_settings, mock_get_client):
    mock_settings.llm_provider = "gemini"
    mock_settings.gemini_api_keys.return_value = ["key1"]
    mock_settings.gemini_model = "gemini-2.5-flash-lite"

    mock_response = MagicMock()
    mock_response.text = "Gemma reply"
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response
    mock_get_client.return_value = mock_client

    chat("system", "user", allowed_models=["gemma*"])
    call_args = mock_client.models.generate_content.call_args
    model_used = call_args.kwargs.get("model") or call_args[1].get("model")
    assert model_used.startswith("gemma")


@patch("app.llm._get_gemini_client")
@patch("app.llm.settings")
def test_gemma_uses_minimal_thinking(mock_settings, mock_get_client):
    mock_settings.llm_provider = "gemini"
    mock_settings.gemini_api_keys.return_value = ["key1"]
    mock_settings.gemini_model = "gemini-2.5-flash-lite"

    mock_response = MagicMock()
    mock_response.text = "Gemma reply"
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response
    mock_get_client.return_value = mock_client

    chat("system", "user", allowed_models=["gemma*"])
    kwargs = mock_client.models.generate_content.call_args.kwargs
    assert kwargs["model"] == "gemma-4-26b-a4b-it"
    assert kwargs["config"].thinking_config.thinking_level == "MINIMAL"


@patch("app.llm._get_anthropic_client")
@patch("app.llm.settings")
def test_anthropic_success(mock_settings, mock_get_client):
    mock_settings.llm_provider = "anthropic"

    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="Hello from Claude")]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_response
    mock_get_client.return_value = mock_client

    result = chat("system", "user")
    assert result == "Hello from Claude"


@patch("app.llm.settings")
def test_unknown_provider_raises(mock_settings):
    mock_settings.llm_provider = "nonexistent"
    with pytest.raises(ValueError, match="Unknown LLM provider"):
        chat("system", "user")
