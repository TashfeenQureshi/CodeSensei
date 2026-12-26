from app.schemas.metrics import CodeMetrics
from app.schemas.review import Finding

SEVERITY_PENALTY = {"high": 15, "medium": 8, "low": 3}
COMPLEXITY_THRESHOLD = 10
MAX_COMPLEXITY_PENALTY = 15
LONG_FUNCTION_LINES = 50
LONG_FUNCTION_PENALTY = 5
SYNTAX_ERROR_PENALTY = 30


def compute_score(metrics: CodeMetrics, findings: list[Finding]) -> int:
    score = 100
    score -= sum(SEVERITY_PENALTY[f.severity] for f in findings)
    if metrics.complexity > COMPLEXITY_THRESHOLD:
        score -= min(
            MAX_COMPLEXITY_PENALTY, metrics.complexity - COMPLEXITY_THRESHOLD
        )
    if metrics.max_function_length > LONG_FUNCTION_LINES:
        score -= LONG_FUNCTION_PENALTY
    if metrics.syntax_error:
        score -= SYNTAX_ERROR_PENALTY
    return max(0, min(100, score))
