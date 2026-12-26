from fastapi import APIRouter, HTTPException

from app.schemas.response import ReviewResponse
from app.schemas.review import ReviewRequest
from app.services.ai.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)
from app.services.ai.factory import get_provider
from app.services.review.parser import ReviewParseError
from app.services.review.service import review_code

router = APIRouter(prefix="/api")


@router.post("/review", response_model=ReviewResponse)
def create_review(request: ReviewRequest):
    try:
        provider = get_provider()
        return review_code(request, provider)
    except ProviderRateLimitError:
        raise HTTPException(
            status_code=429,
            detail="The AI service usage limit was reached. Please try again later.",
        )
    except ProviderTimeoutError:
        raise HTTPException(
            status_code=504,
            detail="The AI service took too long to respond. Please try again.",
        )
    except ProviderError as exc:
        raise HTTPException(
            status_code=502, detail=f"The AI service is unavailable: {exc}"
        )
    except ReviewParseError:
        raise HTTPException(
            status_code=502,
            detail="The AI returned an invalid response. Please try again.",
        )
