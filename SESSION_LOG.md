# Session Log

## Session 1
- Completed: P0-01 to P0-05
- Tests: manual (browser, curl)

## Session 2
- Completed: P0-06, P1-01, P2-01, CR-01, CR-02, CR-04/05, CR-06, CR-07
- Tests: 44 backend tests passing (health, schemas, provider, review service, review API)
- Live checks: /api/review returns 200 with mock finding, 422 on empty code

## Known issues
- Only the mock provider exists; the real AI is untested (prompt, JSON format, line numbers, prompt injection)
- npm audit: 2 vulnerabilities (1 high) via monaco-editor -> dompurify; accepted for now, mention in report limitations
- Monaco loads from a CDN, so the editor needs internet on first load
- Windows line endings leave a stray \r in the AI prompt
- A trailing newline counts as an extra line for finding validation
- requirements.txt mixes runtime and test packages
- Original 25 Dec 2026 deadline has passed; project continues regardless

## Next task
- CR-03 real AI provider
