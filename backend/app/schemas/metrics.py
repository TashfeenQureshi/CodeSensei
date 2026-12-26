from typing import Optional

from pydantic import BaseModel


class CodeMetrics(BaseModel):
    total_lines: int
    blank_lines: int
    comment_lines: int
    code_lines: int
    function_count: int
    class_count: int
    max_function_length: int
    complexity: int
    syntax_error: Optional[str] = None
