import json

import httpx
import pytest

from app.services.ai.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)
from app.services.ai.factory import get_provider
from app.services.ai.gemini import GeminiProvider

KEY = "test-key-1234567890abcdef"


def make(handler, model="gemini-test"):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return GeminiProvider(api_key=KEY, model=model, client=client)


def ok_body(text="hello"):
    return {"candidates": [{"content": {"parts": [{"text": text}]}}]}


def test_missing_key_rejected():
    with pytest.raises(ProviderError):
        GeminiProvider(api_key="")


def test_success_sends_expected_request():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["key"] = request.headers.get("x-goog-api-key")
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=ok_body("review text"))

    assert make(handler).generate("my prompt") == "review text"
    assert "gemini-test:generateContent" in seen["url"]
    assert seen["key"] == KEY
    assert KEY not in seen["url"]
    assert seen["body"]["contents"][0]["parts"][0]["text"] == "my prompt"


def test_multiple_parts_are_joined():
    body = {"candidates": [{"content": {"parts": [{"text": "a"}, {"text": "b"}]}}]}
    provider = make(lambda request: httpx.Response(200, json=body))
    assert provider.generate("x") == "ab"


def test_rate_limit_429():
    provider = make(
        lambda request: httpx.Response(429, json={"error": {"message": "quota"}})
    )
    with pytest.raises(ProviderRateLimitError):
        provider.generate("x")


def test_http_error_includes_status_and_message():
    provider = make(
        lambda request: httpx.Response(500, json={"error": {"message": "boom"}})
    )
    with pytest.raises(ProviderError) as exc:
        provider.generate("x")
    assert "500" in str(exc.value)
    assert "boom" in str(exc.value)


def test_error_never_contains_key():
    provider = make(
        lambda request: httpx.Response(400, json={"error": {"message": "bad request"}})
    )
    with pytest.raises(ProviderError) as exc:
        provider.generate("x")
    assert KEY not in str(exc.value)


def test_timeout_becomes_timeout_error():
    def handler(request):
        raise httpx.ReadTimeout("slow")

    with pytest.raises(ProviderTimeoutError):
        make(handler).generate("x")


def test_connection_error_becomes_provider_error():
    def handler(request):
        raise httpx.ConnectError("no network")

    with pytest.raises(ProviderError) as exc:
        make(handler).generate("x")
    assert not isinstance(exc.value, ProviderTimeoutError)


def test_no_candidates_is_error():
    provider = make(lambda request: httpx.Response(200, json={"candidates": []}))
    with pytest.raises(ProviderError):
        provider.generate("x")


def test_non_json_body_is_error():
    provider = make(lambda request: httpx.Response(200, content=b"not json"))
    with pytest.raises(ProviderError):
        provider.generate("x")


def test_empty_text_is_error():
    provider = make(lambda request: httpx.Response(200, json=ok_body("   ")))
    with pytest.raises(ProviderError):
        provider.generate("x")


def test_factory_builds_gemini_provider(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODEL", "gemini-x")
    provider = get_provider()
    assert isinstance(provider, GeminiProvider)
    assert provider.model == "gemini-x"


def test_factory_uses_default_model(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    assert get_provider().model == "gemini-3.5-flash-lite"


def test_factory_gemini_without_key_fails(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(ProviderError):
        get_provider()
