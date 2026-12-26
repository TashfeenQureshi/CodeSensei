from app.schemas.testgen import TestGenRequest, TestGenResult
from app.services.ai.base import AIProvider
from app.services.review.testgen_parser import parse_testgen_response
from app.services.review.testgen_prompt import build_testgen_prompt


def generate_tests(request: TestGenRequest, provider: AIProvider) -> TestGenResult:
    prompt = build_testgen_prompt(request.code, request.instructions)
    raw = provider.generate(prompt)
    return parse_testgen_response(raw)
