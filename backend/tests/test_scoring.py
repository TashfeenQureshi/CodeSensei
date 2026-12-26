from app.schemas.metrics import CodeMetrics
from app.schemas.review import Finding
from app.services.review.scoring import compute_score


def make_metrics(**overrides):
    base = dict(
        total_lines=10,
        blank_lines=0,
        comment_lines=0,
        code_lines=10,
        function_count=1,
        class_count=0,
        max_function_length=5,
        complexity=1,
        syntax_error=None,
    )
    base.update(overrides)
    return CodeMetrics(**base)


def finding(severity):
    return Finding(
        line=1,
        severity=severity,
        category="bug",
        title="t",
        explanation="e",
        suggestion="s",
    )


def test_clean_code_scores_100():
    assert compute_score(make_metrics(), []) == 100


def test_high_finding_penalty():
    assert compute_score(make_metrics(), [finding("high")]) == 85


def test_mixed_findings():
    findings = [finding("high"), finding("medium"), finding("low")]
    assert compute_score(make_metrics(), findings) == 74


def test_complexity_at_threshold_no_penalty():
    assert compute_score(make_metrics(complexity=10), []) == 100


def test_complexity_above_threshold():
    assert compute_score(make_metrics(complexity=15), []) == 95


def test_complexity_penalty_capped():
    assert compute_score(make_metrics(complexity=40), []) == 85


def test_long_function_boundary():
    assert compute_score(make_metrics(max_function_length=50), []) == 100
    assert compute_score(make_metrics(max_function_length=51), []) == 95


def test_syntax_error_penalty():
    metrics = make_metrics(syntax_error="invalid syntax (line 1)")
    assert compute_score(metrics, []) == 70


def test_score_never_below_zero():
    findings = [finding("high")] * 10
    assert compute_score(make_metrics(), findings) == 0
