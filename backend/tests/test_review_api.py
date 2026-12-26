import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.ai.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)
from app.services.ai.factory import get_provider
from app.services.ai.mock import MockProvider

client = TestClient(app)
BODY = {"code": "def divide(a, b):\n    return a / b\n"}


def use_provider(monkeypatch, provider):
    monkeypatch.setattr("app.api.review.get_provider", lambda: provider)


def test_review_success(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    response = client.post("/api/review", json=BODY)
    assert response.status_code == 200
    data = response.json()
    assert data["findings"][0]["category"] == "bug"
    assert "summary" in data


def test_review_empty_code_is_422():
    assert client.post("/api/review", json={"code": ""}).status_code == 422


def test_review_unsupported_language_is_422():
    body = {"code": "print(1)", "language": "java"}
    assert client.post("/api/review", json=body).status_code == 422


def test_review_malformed_ai_response_is_502(monkeypatch):
    use_provider(monkeypatch, MockProvider(response="garbage"))
    response = client.post("/api/review", json=BODY)
    assert response.status_code == 502
    assert "invalid response" in response.json()["detail"]


def test_review_rate_limit_is_429(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderRateLimitError("x")))
    assert client.post("/api/review", json=BODY).status_code == 429


def test_review_timeout_is_504(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderTimeoutError("x")))
    assert client.post("/api/review", json=BODY).status_code == 504


def test_review_provider_error_is_502(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderError("down")))
    assert client.post("/api/review", json=BODY).status_code == 502


def test_factory_defaults_to_mock(monkeypatch):
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    assert get_provider().name == "mock"


def test_factory_unknown_provider_raises(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "nonexistent")
    with pytest.raises(ProviderError):
        get_provider()
