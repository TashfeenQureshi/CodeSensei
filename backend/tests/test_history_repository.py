import json

from app.database.db import get_db_path
from app.database.repository import get_review, list_reviews, save_review
from app.schemas.review import ReviewRequest
from app.services.ai.mock import MockProvider
from app.services.review.service import review_code

CODE = "def divide(a, b):\n    return a / b\n"
CLEAN = json.dumps({"summary": "No issues", "findings": []})


def make_response(code=CODE, provider=None):
    return review_code(ReviewRequest(code=code), provider or MockProvider())


def test_save_and_get_round_trip():
    rid = save_review(CODE, make_response(), "mock", "demo")
    stored = get_review(rid)
    assert stored.code == CODE
    assert stored.score == 85
    assert stored.provider == "mock"
    assert stored.source == "demo"
    assert len(stored.findings) == 1
    assert stored.findings[0].category == "bug"
    assert stored.metrics.total_lines == 2


def test_ids_increment():
    first = save_review(CODE, make_response(), "mock")
    second = save_review(CODE, make_response(), "mock")
    assert (first, second) == (1, 2)


def test_list_is_newest_first_with_counts():
    save_review(CODE, make_response(), "mock")
    save_review(CODE, make_response(), "gemini", "o/r@main:a.py")
    summaries = list_reviews()
    assert [s.id for s in summaries] == [2, 1]
    assert summaries[0].provider == "gemini"
    assert summaries[0].source == "o/r@main:a.py"
    assert summaries[0].finding_count == 1


def test_list_limit():
    for _ in range(3):
        save_review(CODE, make_response(), "mock")
    assert len(list_reviews(limit=2)) == 2


def test_get_missing_returns_none():
    assert get_review(999) is None


def test_reviews_persist_in_database_file():
    rid = save_review(CODE, make_response(), "mock")
    assert get_db_path().exists()
    assert get_review(rid).id == rid


def test_source_is_optional():
    rid = save_review(CODE, make_response(), "mock")
    assert get_review(rid).source is None


def test_code_is_stored_unchanged():
    code = "# café\n  x = 1\n\n"
    rid = save_review(code, make_response(code), "mock")
    assert get_review(rid).code == code


def test_review_with_no_findings():
    response = make_response(provider=MockProvider(response=CLEAN))
    rid = save_review(CODE, response, "mock")
    assert get_review(rid).score == 100
    assert list_reviews()[0].finding_count == 0
