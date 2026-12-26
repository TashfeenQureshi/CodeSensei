from fastapi import APIRouter, HTTPException

from app.schemas.testgen import TestGenRequest, TestGenResult
from app.services.ai.base import (
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
)
from app.services.ai.factory import get_provider
from app.services.review.parser import ReviewParseError
from app.services.review.testgen_service import generate_tests

router = APIRouter(prefix="/api")


@router.post("/tests/generate", response_model=TestGenResult)
def create_tests(request: TestGenRequest):
    try:
        provider = get_provider()
        return generate_tests(request, provider)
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
