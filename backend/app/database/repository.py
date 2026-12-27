import json
from datetime import datetime, timezone
from typing import Optional

from app.database.db import connect
from app.schemas.history import ReviewSummary, StoredReview
from app.schemas.response import ReviewResponse


def save_review(
    code: str,
    response: ReviewResponse,
    provider: str,
    source: Optional[str] = None,
) -> int:
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO reviews (created_at, source, provider, code, summary, "
            "score, findings_json, metrics_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                created,
                source,
                provider,
                code,
                response.summary,
                response.score,
                json.dumps([f.model_dump() for f in response.findings]),
                response.metrics.model_dump_json(),
            ),
        )
        return cursor.lastrowid


def list_reviews(limit: int = 50) -> list[ReviewSummary]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, created_at, source, provider, score, summary, findings_json "
            "FROM reviews ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        ReviewSummary(
            id=row["id"],
            created_at=row["created_at"],
            source=row["source"],
            provider=row["provider"],
            score=row["score"],
            finding_count=len(json.loads(row["findings_json"])),
            summary=row["summary"],
        )
        for row in rows
    ]


def get_review(review_id: int) -> Optional[StoredReview]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM reviews WHERE id = ?", (review_id,)
        ).fetchone()
    if row is None:
        return None
    return StoredReview(
        id=row["id"],
        created_at=row["created_at"],
        source=row["source"],
        provider=row["provider"],
        code=row["code"],
        summary=row["summary"],
        score=row["score"],
        findings=json.loads(row["findings_json"]),
        metrics=json.loads(row["metrics_json"]),
    )
