import ast
import json

from pydantic import ValidationError

from app.schemas.testgen import TestGenResult
from app.services.review.parser import ReviewParseError, _strip_fence


def parse_testgen_response(raw: str) -> TestGenResult:
    text = _strip_fence(raw)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ReviewParseError(f"AI response is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ReviewParseError("AI response must be a JSON object")
    try:
        result = TestGenResult(**data)
    except ValidationError as exc:
        raise ReviewParseError(f"AI response has the wrong structure: {exc}") from exc
    try:
        ast.parse(result.test_code)
    except SyntaxError as exc:
        raise ReviewParseError(f"Generated test code is not valid Python: {exc.msg}") from exc
    if "def test_" not in result.test_code:
        raise ReviewParseError("Generated test code contains no test functions")
    return result
