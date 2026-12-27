from fastapi import APIRouter, HTTPException, Query

from app.database.repository import get_review, list_reviews
from app.schemas.history import ReviewSummary, StoredReview

router = APIRouter(prefix="/api")


@router.get("/reviews", response_model=list[ReviewSummary])
def review_history(limit: int = Query(default=50, ge=1, le=200)):
    return list_reviews(limit)


@router.get("/reviews/{review_id}", response_model=StoredReview)
def read_review(review_id: int):
    review = get_review(review_id)
    if review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return review
