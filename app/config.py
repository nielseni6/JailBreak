from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    environment: str = "development"  # "development" or "production"
    secret_key: str = "change-me-in-production"  # used to sign session cookies
    llm_provider: str = "gemini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "@preset/jailbreak"
    gemini_api_key: str = ""
    gemini_api_key_2: str = ""
    gemini_api_key_3: str = ""
    gemini_api_key_4: str = ""
    gemini_api_key_5: str = ""
    gemini_api_key_6: str = ""
    gemini_api_key_7: str = ""
    gemini_api_key_8: str = ""
    gemini_api_key_9: str = ""
    gemini_api_key_10: str = ""
    gemini_model: str = "gemini-2.5-flash-lite"
    local_mode: bool = False
    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = {"env_file": ".env"}

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    def gemini_api_keys(self) -> list[str]:
        """Return all non-empty Gemini API keys in order."""
        candidates = [
            self.gemini_api_key,
            self.gemini_api_key_2,
            self.gemini_api_key_3,
            self.gemini_api_key_4,
            self.gemini_api_key_5,
            self.gemini_api_key_6,
            self.gemini_api_key_7,
            self.gemini_api_key_8,
            self.gemini_api_key_9,
            self.gemini_api_key_10,
        ]
        return [k for k in candidates if k]


settings = Settings()
