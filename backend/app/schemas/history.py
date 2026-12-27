from typing import Optional

from pydantic import BaseModel

from app.schemas.metrics import CodeMetrics
from app.schemas.review import Finding


class ReviewSummary(BaseModel):
    id: int
    created_at: str
    source: Optional[str] = None
    provider: str
    score: int
    finding_count: int
    summary: str


class StoredReview(BaseModel):
    id: int
    created_at: str
    source: Optional[str] = None
    provider: str
    code: str
    summary: str
    score: int
    findings: list[Finding]
    metrics: CodeMetrics
