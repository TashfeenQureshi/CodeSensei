from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.database.repository import get_review, list_reviews
from app.schemas.compare import ComparisonResult
from app.schemas.history import ReviewSummary, StoredReview
from app.services.review.compare import compare_reviews

router = APIRouter(prefix="/api")


@router.get("/reviews", response_model=list[ReviewSummary])
def review_history(limit: int = Query(default=50, ge=1, le=200)):
    return list_reviews(limit)


# Must stay above /reviews/{review_id}, or "compare" would be parsed as an id.
@router.get("/reviews/compare", response_model=ComparisonResult)
def compare(
    a: Annotated[int, Query(ge=1)],
    b: Annotated[int, Query(ge=1)],
):
    if a == b:
        raise HTTPException(
            status_code=422, detail="Choose two different reviews to compare"
        )
    before = get_review(a)
    after = get_review(b)
    if before is None or after is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return compare_reviews(before, after)


@router.get("/reviews/{review_id}", response_model=StoredReview)
def read_review(review_id: int):
    review = get_review(review_id)
    if review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return review
