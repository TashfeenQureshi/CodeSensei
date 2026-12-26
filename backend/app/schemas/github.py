import re

from pydantic import BaseModel, Field, field_validator

_URL_RE = re.compile(
    r"^https://(?:www\.)?github\.com/([A-Za-z0-9-]{1,39})/"
    r"([A-Za-z0-9._-]{1,100}?)(?:\.git)?(?:[/?#].*)?$"
)
_PATH_RE = re.compile(r"^[A-Za-z0-9_./ -]+$")
_BRANCH_RE = re.compile(r"^[A-Za-z0-9_./-]+$")


def parse_repo_url(url: str) -> tuple[str, str]:
    match = _URL_RE.match(url.strip())
    if not match:
        raise ValueError(
            "must be a public GitHub repository URL like https://github.com/owner/repo"
        )
    owner, repo = match.groups()
    if repo in {".", ".."}:
        raise ValueError("invalid repository name")
    return owner, repo


class RepoRequest(BaseModel):
    url: str = Field(max_length=300)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        parse_repo_url(v)
        return v.strip()


class FileRequest(RepoRequest):
    path: str = Field(max_length=300)
    branch: str = Field(max_length=100)

    @field_validator("path")
    @classmethod
    def validate_path(cls, v: str) -> str:
        if not _PATH_RE.match(v) or not v.endswith(".py"):
            raise ValueError("path must be a .py file path")
        if any(seg in ("", ".", "..") for seg in v.split("/")):
            raise ValueError("path contains an invalid segment")
        return v

    @field_validator("branch")
    @classmethod
    def validate_branch(cls, v: str) -> str:
        if not _BRANCH_RE.match(v) or ".." in v:
            raise ValueError("invalid branch name")
        return v


class RepoFile(BaseModel):
    path: str
    size: int
    too_large: bool


class RepoListing(BaseModel):
    owner: str
    repo: str
    branch: str
    truncated: bool
    files: list[RepoFile]


class RepoFileContent(BaseModel):
    owner: str
    repo: str
    branch: str
    path: str
    sha: str
    size: int
    content: str
