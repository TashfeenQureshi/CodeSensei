import os

from app.services.ai.base import AIProvider, ProviderError
from app.services.ai.gemini import GeminiProvider
from app.services.ai.mock import MockProvider

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"


def get_provider() -> AIProvider:
    name = os.getenv("AI_PROVIDER", "mock").strip().lower()
    if name == "mock":
        return MockProvider()
    if name == "gemini":
        model = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODEL
        return GeminiProvider(
            api_key=os.getenv("GEMINI_API_KEY", "").strip(), model=model
        )
    raise ProviderError(f"Unknown AI provider '{name}'")
