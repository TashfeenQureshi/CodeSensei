from pydantic import BaseModel

from app.schemas.history import ReviewSummary
from app.schemas.metrics import CodeMetrics
from app.schemas.review import Finding


class ComparisonResult(BaseModel):
    before: ReviewSummary
    after: ReviewSummary
    score_change: int
    metrics_before: CodeMetrics
    metrics_after: CodeMetrics
    code_diff: list[str]
    diff_truncated: bool
    fixed: list[Finding]
    new: list[Finding]
    unchanged: list[Finding]
