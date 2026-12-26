import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.testgen import TestGenRequest
from app.services.ai.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)
from app.services.ai.mock import MockProvider
from app.services.review.parser import ReviewParseError
from app.services.review.testgen_parser import parse_testgen_response
from app.services.review.testgen_prompt import build_testgen_prompt
from app.services.review.testgen_service import generate_tests

FENCE = "`" * 3
CODE = "def divide(a, b):\n    return a / b\n"
VALID = {
    "test_code": "from solution import divide\n\n\ndef test_a():\n    assert divide(4, 2) == 2\n",
    "test_cases": [{"name": "test_a", "description": "divides", "kind": "normal"}],
}
client = TestClient(app)
BODY = {"code": CODE}


def use_provider(monkeypatch, provider):
    monkeypatch.setattr("app.api.testgen.get_provider", lambda: provider)


def test_parse_valid():
    result = parse_testgen_response(json.dumps(VALID))
    assert result.test_cases[0].kind == "normal"


def test_parse_fenced():
    raw = FENCE + "json\n" + json.dumps(VALID) + "\n" + FENCE
    assert "def test_a" in parse_testgen_response(raw).test_code


def test_parse_invalid_json():
    with pytest.raises(ReviewParseError):
        parse_testgen_response("not json")


def test_parse_non_object():
    with pytest.raises(ReviewParseError):
        parse_testgen_response("[1]")


def test_parse_syntax_error_in_test_code():
    raw = json.dumps({"test_code": "def test_a(:", "test_cases": []})
    with pytest.raises(ReviewParseError):
        parse_testgen_response(raw)


def test_parse_no_test_functions():
    raw = json.dumps({"test_code": "x = 1\n", "test_cases": []})
    with pytest.raises(ReviewParseError):
        parse_testgen_response(raw)


def test_parse_invalid_kind():
    bad = {**VALID, "test_cases": [{"name": "t", "description": "d", "kind": "weird"}]}
    with pytest.raises(ReviewParseError):
        parse_testgen_response(json.dumps(bad))


def test_prompt_has_code_and_rules():
    prompt = build_testgen_prompt(CODE, "focus on zero")
    assert "def divide(a, b):" in prompt
    assert "solution" in prompt
    assert "untrusted" in prompt
    assert "focus on zero" in prompt


def test_service_with_mock():
    result = generate_tests(TestGenRequest(code=CODE), MockProvider())
    assert len(result.test_cases) == 2
    assert "def test_" in result.test_code


def test_service_malformed_response():
    with pytest.raises(ReviewParseError):
        generate_tests(TestGenRequest(code=CODE), MockProvider(response="garbage"))


def test_api_success(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    response = client.post("/api/tests/generate", json=BODY)
    assert response.status_code == 200
    assert len(response.json()["test_cases"]) == 2


def test_api_empty_code_is_422():
    assert client.post("/api/tests/generate", json={"code": ""}).status_code == 422


def test_api_malformed_ai_response_is_502(monkeypatch):
    use_provider(monkeypatch, MockProvider(response="garbage"))
    assert client.post("/api/tests/generate", json=BODY).status_code == 502


def test_api_rate_limit_is_429(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderRateLimitError("x")))
    assert client.post("/api/tests/generate", json=BODY).status_code == 429


def test_api_timeout_is_504(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderTimeoutError("x")))
    assert client.post("/api/tests/generate", json=BODY).status_code == 504


def test_api_provider_error_is_502(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderError("down")))
    assert client.post("/api/tests/generate", json=BODY).status_code == 502
