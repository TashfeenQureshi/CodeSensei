import json
from typing import Optional

from app.services.ai.base import AIProvider, ProviderError

DEFAULT_RESPONSE = json.dumps(
    {
        "summary": "Potential issues found",
        "findings": [
            {
                "line": 2,
                "severity": "high",
                "category": "bug",
                "title": "Possible division by zero",
                "explanation": "The divisor is not validated.",
                "suggestion": "Check the divisor before division.",
            }
        ],
    }
)


DEFAULT_TESTGEN_RESPONSE = json.dumps(
    {
        "test_code": "import pytest\nfrom solution import divide\n\n\ndef test_divide_normal():\n    assert divide(10, 2) == 5\n\n\ndef test_divide_by_zero():\n    with pytest.raises(ZeroDivisionError):\n        divide(1, 0)\n",
        "test_cases": [
            {
                "name": "test_divide_normal",
                "description": "Dividing 10 by 2 returns 5.",
                "kind": "normal",
            },
            {
                "name": "test_divide_by_zero",
                "description": "Dividing by zero raises ZeroDivisionError.",
                "kind": "invalid",
            },
        ],
    }
)


class MockProvider(AIProvider):
    name = "mock"

    def __init__(
        self,
        response: Optional[str] = None,
        error: Optional[ProviderError] = None,
    ):
        self.response = response
        self.error = error
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if self.error is not None:
            raise self.error
        if self.response is not None:
            return self.response
        if "writing pytest unit tests" in prompt:
            return DEFAULT_TESTGEN_RESPONSE
        return DEFAULT_RESPONSE
