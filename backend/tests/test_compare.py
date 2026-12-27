from app.schemas.history import StoredReview
from app.schemas.review import Finding
from app.services.review.compare import compare_findings, compare_reviews, diff_code
from app.services.review.metrics import compute_metrics


def finding(category, title):
    return Finding(
        line=1,
        severity="low",
        category=category,
        title=title,
        explanation="e",
        suggestion="s",
    )


def stored(review_id, code, score, findings):
    return StoredReview(
        id=review_id,
        created_at="2026-12-26T00:00:00+00:00",
        source=None,
        provider="mock",
        code=code,
        summary="s",
        score=score,
        findings=findings,
        metrics=compute_metrics(code),
    )


def test_fixed_new_unchanged_ignoring_case_and_spacing():
    before = [finding("bug", "Division by zero"), finding("bad_practice", "No docstring")]
    after = [finding("bad_practice", "no docstring "), finding("security", "Hardcoded key")]
    fixed, new, unchanged = compare_findings(before, after)
    assert [f.title for f in fixed] == ["Division by zero"]
    assert [f.title for f in new] == ["Hardcoded key"]
    assert [f.title for f in unchanged] == ["no docstring "]


def test_duplicate_titles_are_matched_one_to_one():
    same = finding("bug", "Same")
    fixed, new, unchanged = compare_findings([same, same], [same])
    assert (len(fixed), len(new), len(unchanged)) == (1, 0, 1)


def test_same_title_in_different_category_is_not_a_match():
    fixed, new, unchanged = compare_findings(
        [finding("bug", "Same")], [finding("security", "Same")]
    )
    assert (len(fixed), len(new), len(unchanged)) == (1, 1, 0)


def test_identical_code_has_empty_diff():
    assert diff_code("a\nb\n", "a\nb\n") == ([], False)


def test_long_diff_is_truncated_to_400_lines():
    after = "\n".join(f"line {i}" for i in range(500))
    lines, truncated = diff_code("", after)
    assert truncated is True
    assert len(lines) == 400


def test_score_change_can_be_negative():
    a = stored(1, "x = 1\n", 90, [])
    b = stored(2, "x = 2\n", 60, [])
    assert compare_reviews(a, b).score_change == -30


def test_summaries_and_diff_in_result():
    a = stored(1, "def f(x):\n    return x\n", 70, [finding("bug", "A")])
    b = stored(2, "def f(x):\n    return x + 1\n", 85, [])
    result = compare_reviews(a, b)
    assert (result.before.id, result.after.id) == (1, 2)
    assert result.before.finding_count == 1
    assert result.after.finding_count == 0
    assert "+    return x + 1" in result.code_diff
    assert result.score_change == 15
