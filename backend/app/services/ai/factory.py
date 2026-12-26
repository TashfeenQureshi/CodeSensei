import os

from app.services.ai.base import AIProvider, ProviderError
from app.services.ai.mock import MockProvider


def get_provider() -> AIProvider:
    name = os.getenv("AI_PROVIDER", "mock").strip().lower()
    if name == "mock":
        return MockProvider()
    raise ProviderError(f"AI provider '{name}' is not available yet")
