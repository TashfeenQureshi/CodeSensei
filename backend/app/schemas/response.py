from typing import Optional

from pydantic import Field

from app.schemas.metrics import CodeMetrics
from app.schemas.review import ReviewResult


class ReviewResponse(ReviewResult):
    metrics: CodeMetrics
    score: int = Field(ge=0, le=100)
    review_id: Optional[int] = None
