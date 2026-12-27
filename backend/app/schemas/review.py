from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

MAX_CODE_CHARS = 20000


class ReviewRequest(BaseModel):
    code: str
    language: Literal["python"] = "python"
    focus: Optional[str] = Field(default=None, max_length=200)
    source: Optional[str] = Field(default=None, max_length=300)

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("code must not be empty")
        if len(v) > MAX_CODE_CHARS:
            raise ValueError(f"code must be at most {MAX_CODE_CHARS} characters")
        return v


class Finding(BaseModel):
    line: int = Field(ge=1)
    severity: Literal["low", "medium", "high"]
    category: Literal["bug", "bad_practice", "security"]
    title: str = Field(min_length=1, max_length=200)
    explanation: str = Field(min_length=1)
    suggestion: str = Field(min_length=1)


class ReviewResult(BaseModel):
    summary: str
    findings: list[Finding] = []
