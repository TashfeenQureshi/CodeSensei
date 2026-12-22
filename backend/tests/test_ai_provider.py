import json

import pytest

from app.schemas.review import ReviewResult
from app.services.ai.base import (
    AIProvider,
    ProviderError,
    ProviderRateLimitError,
)
from app.services.ai.mock import MockProvider


def test_base_provider_cannot_be_instantiated():
    with pytest.raises(TypeError):
        AIProvider()


def test_mock_implements_interface():
    provider = MockProvider()
    assert isinstance(provider, AIProvider)
    assert provider.name == "mock"


def test_mock_default_response_is_valid_review_json():
    raw = MockProvider().generate("review this")
    result = ReviewResult(**json.loads(raw))
    assert result.findings[0].category == "bug"


def test_mock_raises_configured_error():
    provider = MockProvider(error=ProviderRateLimitError("limit reached"))
    with pytest.raises(ProviderRateLimitError):
        provider.generate("anything")


def test_mock_records_prompts():
    provider = MockProvider(response="not json")
    assert provider.generate("hello") == "not json"
    assert provider.prompts == ["hello"]


def test_rate_limit_error_is_provider_error():
    assert issubclass(ProviderRateLimitError, ProviderError)
