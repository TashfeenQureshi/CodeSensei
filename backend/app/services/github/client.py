import base64
from typing import Optional
from urllib.parse import quote

import httpx

from app.schemas.github import RepoFile, RepoFileContent, RepoListing
from app.schemas.review import MAX_CODE_CHARS

API = "https://api.github.com"
MAX_FILE_BYTES = MAX_CODE_CHARS
MAX_LISTED_FILES = 500
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "CodeSensei-student-project",
}


class GitHubError(Exception):
    """Base class for GitHub import failures."""


class GitHubNotFoundError(GitHubError):
    pass


class GitHubRateLimitError(GitHubError):
    pass


class GitHubTimeoutError(GitHubError):
    pass


class GitHubFileTooLargeError(GitHubError):
    pass


class GitHubClient:
    def __init__(self, client: Optional[httpx.Client] = None, timeout: float = 15.0):
        self._client = client or httpx.Client(timeout=timeout)

    def _get(self, url: str, params: Optional[dict] = None):
        try:
            response = self._client.get(url, headers=HEADERS, params=params)
        except httpx.TimeoutException as exc:
            raise GitHubTimeoutError("GitHub request timed out") from exc
        except httpx.HTTPError as exc:
            raise GitHubError("Cannot reach GitHub") from exc
        if response.status_code == 404:
            raise GitHubNotFoundError(
                "Repository or file not found, or the repository is not public"
            )
        if response.status_code == 429 or (
            response.status_code == 403
            and response.headers.get("x-ratelimit-remaining") == "0"
        ):
            raise GitHubRateLimitError("GitHub request limit reached")
        if response.status_code != 200:
            raise GitHubError(f"GitHub returned HTTP {response.status_code}")
        try:
            return response.json()
        except ValueError as exc:
            raise GitHubError("GitHub returned an unexpected response") from exc

    def list_python_files(self, owner: str, repo: str) -> RepoListing:
        base = f"{API}/repos/{owner}/{repo}"
        info = self._get(base)
        branch = info.get("default_branch") if isinstance(info, dict) else None
        if not branch:
            raise GitHubError("Could not determine the default branch")
        tree = self._get(
            f"{base}/git/trees/{quote(branch, safe='/')}", {"recursive": "1"}
        )
        entries = tree.get("tree", []) if isinstance(tree, dict) else []
        files = []
        for entry in entries:
            if not isinstance(entry, dict) or entry.get("type") != "blob":
                continue
            path = str(entry.get("path", ""))
            if not path.endswith(".py"):
                continue
            size = int(entry.get("size") or 0)
            files.append(
                RepoFile(path=path, size=size, too_large=size > MAX_FILE_BYTES)
            )
        files.sort(key=lambda f: f.path)
        truncated = bool(tree.get("truncated")) or len(files) > MAX_LISTED_FILES
        return RepoListing(
            owner=owner,
            repo=repo,
            branch=branch,
            truncated=truncated,
            files=files[:MAX_LISTED_FILES],
        )

    def get_file(
        self, owner: str, repo: str, branch: str, path: str
    ) -> RepoFileContent:
        url = f"{API}/repos/{owner}/{repo}/contents/{quote(path, safe='/')}"
        data = self._get(url, {"ref": branch})
        if not isinstance(data, dict) or data.get("type") != "file":
            raise GitHubError("The requested path is not a file")
        if int(data.get("size") or 0) > MAX_FILE_BYTES:
            raise GitHubFileTooLargeError(
                f"File is larger than {MAX_FILE_BYTES} bytes"
            )
        if data.get("encoding") != "base64" or not isinstance(data.get("content"), str):
            raise GitHubError("GitHub returned the file in an unsupported format")
        try:
            raw = base64.b64decode(data["content"])
        except ValueError as exc:
            raise GitHubError("Could not decode the file") from exc
        if len(raw) > MAX_FILE_BYTES:
            raise GitHubFileTooLargeError(
                f"File is larger than {MAX_FILE_BYTES} bytes"
            )
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise GitHubError("The file is not valid UTF-8 text") from exc
        return RepoFileContent(
            owner=owner,
            repo=repo,
            branch=branch,
            path=path,
            sha=str(data.get("sha", "")),
            size=len(raw),
            content=text,
        )
