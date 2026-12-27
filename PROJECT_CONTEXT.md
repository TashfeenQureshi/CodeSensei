# CodeSensei: Project Context

Semester project A-11: AI Code Reviewer and Unit Test Generator (BS SE, 7th sem).
Final ZIP, report.pdf and presentation due 25 Dec 2026. Must run locally, zero cost.

## Five required modules
1. Monaco editor + public GitHub repo import
2. AI review report with line-by-line comments
3. Quality score + simple metrics
4. Unit test generator (Pytest)
5. Review history + before/after comparison

## Scope (v1)
Python code only. Single-file analysis. Never execute user code. No accounts.

## Stack (verified installed)
- OS: Ubuntu 22.04.5, Python 3.10.12, Node 22, npm 10.9.9, Git 2.34.1
- Frontend: React 19 + Vite 8 + Tailwind CSS v4 (via @tailwindcss/vite), ESLint
- Backend: FastAPI + uvicorn, pytest, httpx, python-dotenv (venv at backend/venv)
- In use: SQLite (built-in sqlite3), Monaco editor, Gemini free tier behind a provider adapter, GitHub REST API

## Rules
- One atomic task at a time; acceptance criteria before coding
- Read a file before editing it; do not invent files, functions or APIs
- API keys only in backend/.env (never committed); .env.example is committed
- Do not change an API contract silently; record it below
- Update TASK_BOARD.md and SESSION_LOG.md at the end of every session

## Decisions
- Modular monolith, no microservices
- Tailwind v4 uses the Vite plugin; no tailwind.config.js or postcss config
- Team size: not confirmed yet
- AI: Gemini via REST, model read from GEMINI_MODEL (default gemini-3.5-flash-lite); AI_PROVIDER=mock works offline
- Generated tests and user code are never executed by the backend

## API contract
Implemented: GET /api/health -> {"status": "ok"}
Implemented: POST /api/review {code, language="python", focus?} -> {summary, findings[{line, severity, category, title, explanation, suggestion}], metrics{total_lines, blank_lines, comment_lines, code_lines, function_count, class_count, max_function_length, complexity, syntax_error}, score(0-100)}
Score is an educational estimate: 100 minus penalties for findings (high 15, medium 8, low 3), complexity above 10 (max 15), longest function over 50 lines (5), syntax error (30).
Errors: 422 invalid input, 429 rate limit, 502 bad AI output or provider down, 504 timeout; body {"detail": "..."}
Implemented: POST /api/tests/generate {code, language="python", instructions?} -> {test_code, test_cases[{name, description, kind: normal|edge|invalid}]}
Generated tests assume the user code is saved as module "solution". test_code is syntax-checked with ast.parse and never executed. Same error codes as /api/review.
Changed: POST /api/review accepts optional source (label) and returns review_id (null if saving failed). Every successful review is saved in SQLite with its provider name (mock or gemini).
Implemented: GET /api/reviews?limit= -> [{id, created_at, source, provider, score, finding_count, summary}] newest first; GET /api/reviews/{id} -> stored review with code, findings, metrics (404 if missing)
Implemented: GET /api/reviews/compare?a=&b= (a = before, b = after) -> {before, after, score_change, metrics_before, metrics_after, code_diff[], diff_truncated, fixed[], new[], unchanged[]}; 404 if either is missing, 422 if a == b. Findings are matched by category and title (case and spacing ignored); diff capped at 400 lines.
Implemented: POST /api/github/files {url} -> {owner, repo, branch, truncated, files[{path, size, too_large}]} (default branch, .py files only, max 500 listed)
Implemented: POST /api/github/file {url, path, branch} -> {owner, repo, branch, path, sha, size, content} (.py only, max 20000 bytes, UTF-8)
GitHub errors: 404 not found or not public, 413 file too large, 429 GitHub rate limit (unauthenticated: 60 requests/hour), 504 timeout, 502 other; invalid URL, path or branch: 422. Only github.com repo URLs are accepted and API URLs are built server-side.
Planned endpoints: see TASK_BOARD.md (not final until implemented)
