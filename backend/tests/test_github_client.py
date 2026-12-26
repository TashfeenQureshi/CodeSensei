import base64

import httpx
import pytest

from app.services.github.client import (
    GitHubClient,
    GitHubError,
    GitHubFileTooLargeError,
    GitHubNotFoundError,
    GitHubRateLimitError,
    GitHubTimeoutError,
)


def make(handler):
    return GitHubClient(client=httpx.Client(transport=httpx.MockTransport(handler)))


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


def file_body(content, size, **overrides):
    body = {
        "type": "file",
        "encoding": "base64",
        "content": content,
        "size": size,
        "sha": "abc123",
    }
    body.update(overrides)
    return body


def listing_handler(tree_body):
    def handler(request):
        path = request.url.path
        if path == "/repos/o/r":
            return httpx.Response(200, json={"default_branch": "dev"})
        if path == "/repos/o/r/git/trees/dev":
            return httpx.Response(200, json=tree_body)
        return httpx.Response(404, json={})

    return handler


def test_list_success():
    tree = {
        "truncated": False,
        "tree": [
            {"path": "README.md", "type": "blob", "size": 10},
            {"path": "b.py", "type": "blob", "size": 100},
            {"path": "a.py", "type": "blob", "size": 50},
            {"path": "big.py", "type": "blob", "size": 30000},
            {"path": "src", "type": "tree"},
            {"path": "weird.py", "type": "tree"},
            {"path": "src/x.py", "type": "blob", "size": 5},
        ],
    }
    listing = make(listing_handler(tree)).list_python_files("o", "r")
    assert listing.branch == "dev"
    assert listing.truncated is False
    assert [f.path for f in listing.files] == ["a.py", "b.py", "big.py", "src/x.py"]
    flags = {f.path: f.too_large for f in listing.files}
    assert flags["big.py"] is True
    assert flags["a.py"] is False


def test_list_truncated_flag():
    tree = {"truncated": True, "tree": []}
    assert make(listing_handler(tree)).list_python_files("o", "r").truncated is True


def test_list_not_found():
    client = make(lambda request: httpx.Response(404, json={"message": "Not Found"}))
    with pytest.raises(GitHubNotFoundError):
        client.list_python_files("o", "r")


def test_rate_limit_403_with_header():
    client = make(
        lambda request: httpx.Response(403, headers={"x-ratelimit-remaining": "0"})
    )
    with pytest.raises(GitHubRateLimitError):
        client.list_python_files("o", "r")


def test_rate_limit_429():
    client = make(lambda request: httpx.Response(429))
    with pytest.raises(GitHubRateLimitError):
        client.list_python_files("o", "r")


def test_403_without_header_is_not_rate_limit():
    client = make(lambda request: httpx.Response(403))
    with pytest.raises(GitHubError) as exc:
        client.list_python_files("o", "r")
    assert not isinstance(exc.value, GitHubRateLimitError)


def test_timeout():
    def handler(request):
        raise httpx.ReadTimeout("slow")

    with pytest.raises(GitHubTimeoutError):
        make(handler).list_python_files("o", "r")


def test_connection_error():
    def handler(request):
        raise httpx.ConnectError("no network")

    with pytest.raises(GitHubError) as exc:
        make(handler).list_python_files("o", "r")
    assert not isinstance(exc.value, GitHubTimeoutError)


def test_missing_default_branch():
    client = make(lambda request: httpx.Response(200, json={}))
    with pytest.raises(GitHubError):
        client.list_python_files("o", "r")


def test_get_file_success():
    seen = {}

    def handler(request):
        seen["ref"] = request.url.params.get("ref")
        seen["path"] = request.url.path
        content = base64.encodebytes(b"print('hi')\n").decode()
        return httpx.Response(200, json=file_body(content, 12))

    result = make(handler).get_file("o", "r", "dev", "src/a.py")
    assert result.content == "print('hi')\n"
    assert result.sha == "abc123"
    assert result.size == 12
    assert result.branch == "dev"
    assert seen["ref"] == "dev"
    assert seen["path"] == "/repos/o/r/contents/src/a.py"


def test_get_file_not_a_file():
    client = make(lambda request: httpx.Response(200, json={"type": "dir"}))
    with pytest.raises(GitHubError):
        client.get_file("o", "r", "dev", "src.py")


def test_get_file_too_large_by_metadata():
    body = file_body(b64(b"x"), 30000)
    client = make(lambda request: httpx.Response(200, json=body))
    with pytest.raises(GitHubFileTooLargeError):
        client.get_file("o", "r", "dev", "a.py")


def test_get_file_too_large_after_decode():
    body = file_body(b64(b"x" * 30000), 5)
    client = make(lambda request: httpx.Response(200, json=body))
    with pytest.raises(GitHubFileTooLargeError):
        client.get_file("o", "r", "dev", "a.py")


def test_get_file_not_utf8():
    body = file_body(b64(b"\xff\xfe"), 2)
    client = make(lambda request: httpx.Response(200, json=body))
    with pytest.raises(GitHubError) as exc:
        client.get_file("o", "r", "dev", "a.py")
    assert "UTF-8" in str(exc.value)


def test_get_file_unsupported_encoding():
    body = file_body("abc", 3, encoding="none")
    client = make(lambda request: httpx.Response(200, json=body))
    with pytest.raises(GitHubError):
        client.get_file("o", "r", "dev", "a.py")


def test_non_json_body():
    client = make(lambda request: httpx.Response(200, content=b"not json"))
    with pytest.raises(GitHubError):
        client.list_python_files("o", "r")
