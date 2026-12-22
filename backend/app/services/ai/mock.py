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


class MockProvider(AIProvider):
    name = "mock"

    def __init__(
        self,
        response: Optional[str] = None,
        error: Optional[ProviderError] = None,
    ):
        self.response = DEFAULT_RESPONSE if response is None else response
        self.error = error
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if self.error is not None:
            raise self.error
        return self.response
