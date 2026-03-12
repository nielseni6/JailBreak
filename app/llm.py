import anthropic
import openai

from .config import settings

_anthropic_client: anthropic.Anthropic | None = None
_openrouter_client: openai.OpenAI | None = None


def _get_anthropic_client() -> anthropic.Anthropic:
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _anthropic_client


def _get_openrouter_client() -> openai.OpenAI:
    global _openrouter_client
    if _openrouter_client is None:
        _openrouter_client = openai.OpenAI(
            base_url=settings.openrouter_base_url,
            api_key=settings.openrouter_api_key,
        )
    return _openrouter_client


def chat(system_prompt: str, user_message: str) -> str:
    """Single-turn LLM call. Returns the assistant text."""
    provider = settings.llm_provider

    if provider == "openrouter":
        response = _get_openrouter_client().chat.completions.create(
            model=settings.openrouter_model,
            max_tokens=200,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return response.choices[0].message.content or "[The AI refused to respond.]"

    if provider == "anthropic":
        response = _get_anthropic_client().messages.create(
            model=settings.anthropic_model,
            max_tokens=200,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    raise ValueError(f"Unknown LLM provider: {provider!r}")
