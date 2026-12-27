import difflib

from app.schemas.compare import ComparisonResult
from app.schemas.history import ReviewSummary, StoredReview
from app.schemas.review import Finding

MAX_DIFF_LINES = 400


def finding_key(finding: Finding) -> tuple[str, str]:
    return (finding.category, finding.title.strip().lower())


def diff_code(before: str, after: str) -> tuple[list[str], bool]:
    lines = list(
        difflib.unified_diff(
            before.splitlines(),
            after.splitlines(),
            fromfile="before",
            tofile="after",
            lineterm="",
            n=2,
        )
    )
    return lines[:MAX_DIFF_LINES], len(lines) > MAX_DIFF_LINES


def compare_findings(
    before: list[Finding], after: list[Finding]
) -> tuple[list[Finding], list[Finding], list[Finding]]:
    remaining = list(before)
    new: list[Finding] = []
    unchanged: list[Finding] = []
    for finding in after:
        match = next(
            (f for f in remaining if finding_key(f) == finding_key(finding)), None
        )
        if match is not None:
            remaining.remove(match)
            unchanged.append(finding)
        else:
            new.append(finding)
    return remaining, new, unchanged


def to_summary(review: StoredReview) -> ReviewSummary:
    return ReviewSummary(
        id=review.id,
        created_at=review.created_at,
        source=review.source,
        provider=review.provider,
        score=review.score,
        finding_count=len(review.findings),
        summary=review.summary,
    )


def compare_reviews(before: StoredReview, after: StoredReview) -> ComparisonResult:
    code_diff, truncated = diff_code(before.code, after.code)
    fixed, new, unchanged = compare_findings(before.findings, after.findings)
    return ComparisonResult(
        before=to_summary(before),
        after=to_summary(after),
        score_change=after.score - before.score,
        metrics_before=before.metrics,
        metrics_after=after.metrics,
        code_diff=code_diff,
        diff_truncated=truncated,
        fixed=fixed,
        new=new,
        unchanged=unchanged,
    )
