import sqlite3

from fastapi.testclient import TestClient

from app.main import app
from app.services.ai.base import ProviderError
from app.services.ai.mock import MockProvider

client = TestClient(app)
CODE = "def divide(a, b):\n    return a / b\n"
BODY = {"code": CODE}


def use_provider(monkeypatch, provider):
    monkeypatch.setattr("app.api.review.get_provider", lambda: provider)


def test_empty_history(monkeypatch):
    assert client.get("/api/reviews").json() == []


def test_review_is_saved_and_listed(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    response = client.post("/api/review", json=BODY)
    assert response.json()["review_id"] == 1
    history = client.get("/api/reviews").json()
    assert len(history) == 1
    assert history[0]["id"] == 1
    assert history[0]["provider"] == "mock"
    assert history[0]["score"] == 85
    assert history[0]["finding_count"] == 1


def test_saved_review_can_be_read_back(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    client.post("/api/review", json=BODY)
    data = client.get("/api/reviews/1").json()
    assert data["code"] == CODE
    assert data["score"] == 85
    assert len(data["findings"]) == 1
    assert data["metrics"]["total_lines"] == 2


def test_source_label_is_saved(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    client.post("/api/review", json={**BODY, "source": "o/r@main:a.py"})
    assert client.get("/api/reviews").json()[0]["source"] == "o/r@main:a.py"


def test_history_is_newest_first(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    client.post("/api/review", json=BODY)
    client.post("/api/review", json=BODY)
    assert [r["id"] for r in client.get("/api/reviews").json()] == [2, 1]


def test_provider_name_is_recorded(monkeypatch):
    provider = MockProvider()
    provider.name = "gemini"
    use_provider(monkeypatch, provider)
    client.post("/api/review", json=BODY)
    assert client.get("/api/reviews").json()[0]["provider"] == "gemini"


def test_missing_review_is_404():
    assert client.get("/api/reviews/999").status_code == 404


def test_non_numeric_id_is_422():
    assert client.get("/api/reviews/abc").status_code == 422


def test_limit_is_validated():
    assert client.get("/api/reviews?limit=0").status_code == 422
    assert client.get("/api/reviews?limit=201").status_code == 422


def test_failed_review_is_not_saved(monkeypatch):
    use_provider(monkeypatch, MockProvider(error=ProviderError("down")))
    assert client.post("/api/review", json=BODY).status_code == 502
    assert client.get("/api/reviews").json() == []


def test_database_failure_still_returns_the_review(monkeypatch):
    use_provider(monkeypatch, MockProvider())

    def boom(*args, **kwargs):
        raise sqlite3.OperationalError("disk full")

    monkeypatch.setattr("app.api.review.save_review", boom)
    response = client.post("/api/review", json=BODY)
    assert response.status_code == 200
    data = response.json()
    assert data["review_id"] is None
    assert len(data["findings"]) == 1
