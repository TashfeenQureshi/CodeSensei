from app.schemas.review import ReviewRequest, ReviewResult
from app.services.ai.base import AIProvider
from app.services.review.parser import parse_review_response
from app.services.review.prompt import build_review_prompt, count_lines


def review_code(request: ReviewRequest, provider: AIProvider) -> ReviewResult:
    prompt = build_review_prompt(request.code, request.focus)
    raw = provider.generate(prompt)
    return parse_review_response(raw, count_lines(request.code))
