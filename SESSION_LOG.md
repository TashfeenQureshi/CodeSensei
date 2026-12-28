# Session Log

## Sessions 1-3
- P0-P2 foundation, review pipeline, metrics/score, test generator, Gemini provider (see git log)

## Session 4
- Completed: G-01/G-02 GitHub import, H-01..H-04 history and comparison
- Tests: 172 backend tests passing; frontend lint and build clean
- Live checks: GitHub list/file import against real repos, history persists across backend restarts, comparison returned 200, two real Gemini reviews saved and listed with provider badge
- Contract changes recorded in PROJECT_CONTEXT.md (review_id, source, history, compare, github)

## Known issues
- A browser extension on the dev laptop broke Enter in the editor (normal Chrome profile only); the app is fine in Incognito. Demo and screenshots use Incognito.
- Real-model checks cover only a few samples; prompt injection tested once
- Gemini free-tier request limits unknown; no 429 seen yet
- GitHub unauthenticated limit is 60 requests/hour per IP; import costs about 2 + 1 per file
- gemini-2.5-flash is not available to new accounts; default is gemini-3.5-flash-lite via GEMINI_MODEL
- Generated tests are suggestions and may contain wrong assertions; never executed by the app
- Comparison matches findings by category and title only (approximate)
- npm audit: 2 vulnerabilities (1 high) via monaco-editor -> dompurify; accepted, mention in report
- Monaco loads from a CDN, so the editor needs internet on first load
- Windows line endings leave a stray \r in the AI prompt
- A trailing newline counts as an extra line for finding validation
- requirements.txt mixes runtime and test packages
- Error mapping is duplicated across the review, test and GitHub endpoints
- Original 25 Dec 2026 deadline has passed; project continues regardless

## Next task
- C-01 caching + demo mode
