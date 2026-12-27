import json

from fastapi.testclient import TestClient

from app.main import app
from app.services.ai.mock import MockProvider

client = TestClient(app)
BODY = {"code": "def divide(a, b):\n    return a / b\n"}


def use_provider(monkeypatch, provider):
    monkeypatch.setattr("app.api.review.get_provider", lambda: provider)


def test_response_has_all_fields(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    data = client.post("/api/review", json=BODY).json()
    assert set(data) == {"summary", "findings", "metrics", "score", "review_id"}


def test_response_metrics_and_score(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    data = client.post("/api/review", json=BODY).json()
    assert data["score"] == 85
    assert data["metrics"]["total_lines"] == 2
    assert data["metrics"]["function_count"] == 1
    assert data["metrics"]["complexity"] == 1


def test_clean_code_scores_100(monkeypatch):
    clean = json.dumps({"summary": "No issues", "findings": []})
    use_provider(monkeypatch, MockProvider(response=clean))
    data = client.post("/api/review", json=BODY).json()
    assert data["findings"] == []
    assert data["score"] == 100


def test_syntax_error_code_is_still_reviewed(monkeypatch):
    use_provider(monkeypatch, MockProvider())
    response = client.post("/api/review", json={"code": "def broken(:\n"})
    assert response.status_code == 200
    data = response.json()
    assert data["metrics"]["syntax_error"] is not None
    assert data["score"] == 55
