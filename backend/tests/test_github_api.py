import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.github import RepoFile, RepoFileContent, RepoListing
from app.services.github.client import (
    GitHubError,
    GitHubFileTooLargeError,
    GitHubNotFoundError,
    GitHubRateLimitError,
    GitHubTimeoutError,
)

client = TestClient(app)
URL = "https://github.com/octocat/Hello-World"
LIST_BODY = {"url": URL}
FILE_BODY = {"url": URL, "path": "src/a.py", "branch": "master"}

ERRORS = [
    (GitHubNotFoundError("nf"), 404),
    (GitHubRateLimitError("rl"), 429),
    (GitHubTimeoutError("t"), 504),
    (GitHubFileTooLargeError("big"), 413),
    (GitHubError("other"), 502),
]


class FakeClient:
    def __init__(self, error=None):
        self.error = error
        self.calls = []

    def list_python_files(self, owner, repo):
        self.calls.append(("list", owner, repo))
        if self.error:
            raise self.error
        return RepoListing(
            owner=owner,
            repo=repo,
            branch="master",
            truncated=False,
            files=[RepoFile(path="a.py", size=10, too_large=False)],
        )

    def get_file(self, owner, repo, branch, path):
        self.calls.append(("file", owner, repo, branch, path))
        if self.error:
            raise self.error
        return RepoFileContent(
            owner=owner,
            repo=repo,
            branch=branch,
            path=path,
            sha="abc",
            size=12,
            content="print('hi')\n",
        )


def use(monkeypatch, fake):
    monkeypatch.setattr("app.api.github.get_github_client", lambda: fake)


def test_files_success(monkeypatch):
    use(monkeypatch, FakeClient())
    response = client.post("/api/github/files", json=LIST_BODY)
    assert response.status_code == 200
    data = response.json()
    assert data["branch"] == "master"
    assert data["files"][0]["path"] == "a.py"


def test_files_url_is_parsed_into_owner_and_repo(monkeypatch):
    fake = FakeClient()
    use(monkeypatch, fake)
    client.post("/api/github/files", json={"url": URL + ".git"})
    assert fake.calls == [("list", "octocat", "Hello-World")]


@pytest.mark.parametrize(
    "bad_url",
    ["https://evil.com/o/r", "http://github.com/o/r", "https://github.com/o"],
)
def test_files_invalid_url_is_422(monkeypatch, bad_url):
    fake = FakeClient()
    use(monkeypatch, fake)
    assert client.post("/api/github/files", json={"url": bad_url}).status_code == 422
    assert fake.calls == []


@pytest.mark.parametrize("error,status", ERRORS)
def test_files_error_mapping(monkeypatch, error, status):
    use(monkeypatch, FakeClient(error=error))
    assert client.post("/api/github/files", json=LIST_BODY).status_code == status


def test_file_success(monkeypatch):
    fake = FakeClient()
    use(monkeypatch, fake)
    response = client.post("/api/github/file", json=FILE_BODY)
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "print('hi')\n"
    assert data["sha"] == "abc"
    assert fake.calls == [("file", "octocat", "Hello-World", "master", "src/a.py")]


@pytest.mark.parametrize("error,status", ERRORS)
def test_file_error_mapping(monkeypatch, error, status):
    use(monkeypatch, FakeClient(error=error))
    assert client.post("/api/github/file", json=FILE_BODY).status_code == status


@pytest.mark.parametrize(
    "bad_path",
    ["../secret.py", "/etc/x.py", "a.txt", "src//a.py", "a/../b.py"],
)
def test_file_invalid_path_is_422(monkeypatch, bad_path):
    fake = FakeClient()
    use(monkeypatch, fake)
    body = {**FILE_BODY, "path": bad_path}
    assert client.post("/api/github/file", json=body).status_code == 422
    assert fake.calls == []


@pytest.mark.parametrize("bad_branch", ["a..b", "bad branch", "x;rm"])
def test_file_invalid_branch_is_422(monkeypatch, bad_branch):
    fake = FakeClient()
    use(monkeypatch, fake)
    body = {**FILE_BODY, "branch": bad_branch}
    assert client.post("/api/github/file", json=body).status_code == 422
    assert fake.calls == []
