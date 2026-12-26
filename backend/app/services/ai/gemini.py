from typing import Optional

import httpx

from app.services.ai.base import (
    AIProvider,
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


def _error_message(response: httpx.Response) -> str:
    try:
        return str(response.json()["error"]["message"])[:200]
    except (ValueError, KeyError, TypeError):
        return "no details"


def _extract_text(response: httpx.Response) -> str:
    try:
        parts = response.json()["candidates"][0]["content"]["parts"]
        text = "".join(part.get("text", "") for part in parts)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        raise ProviderError("Gemini returned an unexpected response") from exc
    if not text.strip():
        raise ProviderError("Gemini returned an empty response")
    return text


class GeminiProvider(AIProvider):
    name = "gemini"

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        timeout: float = 30.0,
        client: Optional[httpx.Client] = None,
    ):
        if not api_key:
            raise ProviderError("GEMINI_API_KEY is not set")
        self.api_key = api_key
        self.model = model
        self._client = client or httpx.Client(timeout=timeout)

    def generate(self, prompt: str) -> str:
        url = f"{BASE_URL}/{self.model}:generateContent"
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2},
        }
        try:
            response = self._client.post(
                url, headers={"x-goog-api-key": self.api_key}, json=body
            )
        except httpx.TimeoutException as exc:
            raise ProviderTimeoutError("Gemini request timed out") from exc
        except httpx.HTTPError as exc:
            raise ProviderError(
                f"Gemini request failed: {type(exc).__name__}"
            ) from exc
        if response.status_code == 429:
            raise ProviderRateLimitError("Gemini usage limit reached")
        if response.status_code != 200:
            raise ProviderError(
                f"Gemini returned HTTP {response.status_code}: {_error_message(response)}"
            )
        return _extract_text(response)
