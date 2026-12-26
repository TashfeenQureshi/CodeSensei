from app.schemas.response import ReviewResponse
from app.schemas.review import ReviewRequest
from app.services.ai.base import AIProvider
from app.services.review.metrics import compute_metrics
from app.services.review.parser import parse_review_response
from app.services.review.prompt import build_review_prompt, count_lines
from app.services.review.scoring import compute_score


def review_code(request: ReviewRequest, provider: AIProvider) -> ReviewResponse:
    prompt = build_review_prompt(request.code, request.focus)
    raw = provider.generate(prompt)
    result = parse_review_response(raw, count_lines(request.code))
    metrics = compute_metrics(request.code)
    score = compute_score(metrics, result.findings)
    return ReviewResponse(
        summary=result.summary,
        findings=result.findings,
        metrics=metrics,
        score=score,
    )
