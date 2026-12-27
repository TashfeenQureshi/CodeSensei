import json

from fastapi.testclient import TestClient

from app.main import app
from app.services.ai.mock import MockProvider

client = TestClient(app)
CODE_A = "def divide(a, b):\n    return a / b\n"
CODE_B = "def divide(a, b):\n    if b == 0:\n        return 0\n    return a / b\n"


def save(monkeypatch, code, provider=None):
    monkeypatch.setattr("app.api.review.get_provider", lambda: provider or MockProvider())
    return client.post("/api/review", json={"code": code}).json()["review_id"]


def test_compare_success(monkeypatch):
    save(monkeypatch, CODE_A)
    save(monkeypatch, CODE_B)
    response = client.get("/api/reviews/compare?a=1&b=2")
    assert response.status_code == 200
    data = response.json()
    assert (data["before"]["id"], data["after"]["id"]) == (1, 2)
    assert data["score_change"] == 0
    assert data["fixed"] == [] and data["new"] == []
    assert len(data["unchanged"]) == 1
    assert "+    if b == 0:" in data["code_diff"]
    assert data["metrics_before"]["total_lines"] == 2
    assert data["metrics_after"]["total_lines"] == 4


def test_compare_detects_fixed_and_new_findings(monkeypatch):
    save(monkeypatch, CODE_A)
    second = json.dumps(
        {
            "summary": "x",
            "findings": [
                {
                    "line": 1,
                    "severity": "medium",
                    "category": "security",
                    "title": "Hardcoded key",
                    "explanation": "e",
                    "suggestion": "s",
                }
            ],
        }
    )
    save(monkeypatch, CODE_B, MockProvider(response=second))
    data = client.get("/api/reviews/compare?a=1&b=2").json()
    assert [f["title"] for f in data["fixed"]] == ["Possible division by zero"]
    assert [f["title"] for f in data["new"]] == ["Hardcoded key"]
    assert data["score_change"] == 7


def test_compare_route_is_not_shadowed_by_id_route():
    response = client.get("/api/reviews/compare?a=1&b=2")
    assert response.status_code == 404
    assert response.json()["detail"] == "Review not found"


def test_compare_missing_before(monkeypatch):
    save(monkeypatch, CODE_A)
    assert client.get("/api/reviews/compare?a=99&b=1").status_code == 404


def test_compare_missing_after(monkeypatch):
    save(monkeypatch, CODE_A)
    assert client.get("/api/reviews/compare?a=1&b=99").status_code == 404


def test_compare_same_review_is_422(monkeypatch):
    save(monkeypatch, CODE_A)
    assert client.get("/api/reviews/compare?a=1&b=1").status_code == 422


def test_compare_requires_both_ids():
    assert client.get("/api/reviews/compare?a=1").status_code == 422
    assert client.get("/api/reviews/compare").status_code == 422


def test_compare_non_integer_id_is_422():
    assert client.get("/api/reviews/compare?a=x&b=1").status_code == 422
