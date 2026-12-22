import json

from pydantic import ValidationError

from app.schemas.review import ReviewResult

FENCE = "`" * 3


class ReviewParseError(Exception):
    """The AI response could not be turned into a valid ReviewResult."""


def _strip_fence(text: str) -> str:
    text = text.strip()
    if text.startswith(FENCE):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rstrip()
        if text.endswith(FENCE):
            text = text[: -len(FENCE)]
    return text.strip()


def parse_review_response(raw: str, total_lines: int) -> ReviewResult:
    text = _strip_fence(raw)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ReviewParseError(f"AI response is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ReviewParseError("AI response must be a JSON object")
    try:
        result = ReviewResult(**data)
    except ValidationError as exc:
        raise ReviewParseError(f"AI response has the wrong structure: {exc}") from exc
    result.findings = [f for f in result.findings if f.line <= total_lines]
    return result
