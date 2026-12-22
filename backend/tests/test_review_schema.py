import pytest
from pydantic import ValidationError

from app.schemas.review import MAX_CODE_CHARS, Finding, ReviewRequest, ReviewResult

VALID_FINDING = {
    "line": 5,
    "severity": "high",
    "category": "bug",
    "title": "Possible division by zero",
    "explanation": "The divisor is not validated.",
    "suggestion": "Check the divisor before division.",
}


def test_valid_request_defaults_to_python():
    req = ReviewRequest(code="print('hi')")
    assert req.language == "python"
    assert req.focus is None


def test_request_keeps_code_unchanged():
    code = "\n  x = 1\n\n"
    assert ReviewRequest(code=code).code == code


def test_empty_code_rejected():
    with pytest.raises(ValidationError):
        ReviewRequest(code="")


def test_whitespace_only_code_rejected():
    with pytest.raises(ValidationError):
        ReviewRequest(code="   \n\t ")


def test_too_long_code_rejected():
    with pytest.raises(ValidationError):
        ReviewRequest(code="x" * (MAX_CODE_CHARS + 1))


def test_unsupported_language_rejected():
    with pytest.raises(ValidationError):
        ReviewRequest(code="print(1)", language="java")


def test_valid_finding_accepted():
    assert Finding(**VALID_FINDING).line == 5


@pytest.mark.parametrize("field,value", [
    ("severity", "critical"),
    ("category", "style"),
    ("line", 0),
    ("line", -3),
    ("title", ""),
])
def test_invalid_finding_rejected(field, value):
    bad = {**VALID_FINDING, field: value}
    with pytest.raises(ValidationError):
        Finding(**bad)


def test_result_with_no_findings_is_valid():
    result = ReviewResult(summary="No issues found")
    assert result.findings == []


def test_result_with_findings():
    result = ReviewResult(summary="Issues found", findings=[VALID_FINDING])
    assert result.findings[0].category == "bug"
