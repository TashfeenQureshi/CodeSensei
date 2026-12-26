from functools import lru_cache

from fastapi import APIRouter, HTTPException

from app.schemas.github import (
    FileRequest,
    RepoFileContent,
    RepoListing,
    RepoRequest,
    parse_repo_url,
)
from app.services.github.client import (
    GitHubClient,
    GitHubError,
    GitHubFileTooLargeError,
    GitHubNotFoundError,
    GitHubRateLimitError,
    GitHubTimeoutError,
)

router = APIRouter(prefix="/api/github")


@lru_cache
def get_github_client() -> GitHubClient:
    return GitHubClient()


def _to_http(exc: GitHubError) -> HTTPException:
    if isinstance(exc, GitHubNotFoundError):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, GitHubRateLimitError):
        return HTTPException(
            status_code=429,
            detail="GitHub request limit reached. Please try again later.",
        )
    if isinstance(exc, GitHubTimeoutError):
        return HTTPException(
            status_code=504, detail="GitHub took too long to respond. Please try again."
        )
    if isinstance(exc, GitHubFileTooLargeError):
        return HTTPException(status_code=413, detail=str(exc))
    return HTTPException(status_code=502, detail=f"GitHub import failed: {exc}")


@router.post("/files", response_model=RepoListing)
def list_files(request: RepoRequest):
    owner, repo = parse_repo_url(request.url)
    try:
        return get_github_client().list_python_files(owner, repo)
    except GitHubError as exc:
        raise _to_http(exc)


@router.post("/file", response_model=RepoFileContent)
def get_file(request: FileRequest):
    owner, repo = parse_repo_url(request.url)
    try:
        return get_github_client().get_file(owner, repo, request.branch, request.path)
    except GitHubError as exc:
        raise _to_http(exc)
