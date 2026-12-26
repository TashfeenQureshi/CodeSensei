from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from app.schemas.review import MAX_CODE_CHARS


class TestGenRequest(BaseModel):
    __test__ = False  # not a pytest test class

    code: str
    language: Literal["python"] = "python"
    instructions: Optional[str] = Field(default=None, max_length=200)

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("code must not be empty")
        if len(v) > MAX_CODE_CHARS:
            raise ValueError(f"code must be at most {MAX_CODE_CHARS} characters")
        return v


class TestCase(BaseModel):
    __test__ = False

    name: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    kind: Literal["normal", "edge", "invalid"]


class TestGenResult(BaseModel):
    __test__ = False

    test_code: str = Field(min_length=1)
    test_cases: list[TestCase] = []
