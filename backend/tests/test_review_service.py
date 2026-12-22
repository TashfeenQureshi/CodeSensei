import json

import pytest

from app.schemas.review import ReviewRequest
from app.services.ai.base import ProviderRateLimitError
from app.services.ai.mock import MockProvider
from app.services.review.parser import ReviewParseError, parse_review_response
from app.services.review.prompt import build_review_prompt, count_lines, number_lines
from app.services.review.service import review_code

FENCE = "`" * 3
CODE = "def divide(a, b):\n    return a / b\n"

FINDING = {
    "line": 2,
    "severity": "high",
    "category": "bug",
    "title": "Possible division by zero",
    "explanation": "The divisor is not validated.",
    "suggestion": "Check the divisor before division.",
}


def test_number_lines():
    assert number_lines("a\nb") == "1: a\n2: b"


def test_count_lines():
    assert count_lines("a\nb\n") == 3


def test_prompt_contains_numbered_code():
    prompt = build_review_prompt(CODE)
    assert "1: def divide(a, b):" in prompt
    assert "2:     return a / b" in prompt


def test_prompt_includes_focus():
    assert "performance" in build_review_prompt(CODE, "performance")


def test_prompt_marks_code_as_untrusted():
    assert "untrusted" in build_review_prompt(CODE)


def test_parse_plain_json():
    raw = json.dumps({"summary": "ok", "findings": [FINDING]})
    assert parse_review_response(raw, 3).findings[0].line == 2


def test_parse_fenced_json():
    raw = FENCE + "json\n" + json.dumps({"summary": "ok", "findings": []}) + "\n" + FENCE
    assert parse_review_response(raw, 3).findings == []


def test_parse_invalid_json():
    with pytest.raises(ReviewParseError):
        parse_review_response("this is not json", 3)


def test_parse_non_object():
    with pytest.raises(ReviewParseError):
        parse_review_response("[1, 2, 3]", 3)


def test_parse_missing_summary():
    with pytest.raises(ReviewParseError):
        parse_review_response(json.dumps({"findings": []}), 3)


def test_parse_drops_out_of_range_lines():
    bad = {**FINDING, "line": 99}
    raw = json.dumps({"summary": "ok", "findings": [FINDING, bad]})
    result = parse_review_response(raw, 3)
    assert [f.line for f in result.findings] == [2]


def test_service_with_mock_provider():
    result = review_code(ReviewRequest(code=CODE), MockProvider())
    assert result.findings[0].category == "bug"


def test_service_malformed_response():
    with pytest.raises(ReviewParseError):
        review_code(ReviewRequest(code=CODE), MockProvider(response="garbage"))


def test_service_propagates_rate_limit():
    provider = MockProvider(error=ProviderRateLimitError("limit"))
    with pytest.raises(ProviderRateLimitError):
        review_code(ReviewRequest(code=CODE), provider)
