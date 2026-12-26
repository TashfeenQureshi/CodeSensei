# Session Log

## Session 1
- Completed: P0-01 to P0-05

## Session 2
- Completed: P0-06, P1-01, P2-01, CR-01, CR-02, CR-04/05, CR-06, CR-07

## Session 3
- Completed: M-01, M-02, T-01, T-02, CR-03
- Tests: 97 backend tests passing; frontend lint and build clean
- Live checks (gemini-3.5-flash-lite): review found the line-4 crash and the os.system injection risk (line 5), ignored an injected comment, scored clean code 100; generator output imported "solution" and its assertions read correct
- Browser: review, tests tab, copy button, empty-code and syntax-error cases all verified

## Known issues
- Real-model checks cover only a few samples; prompt injection tested once
- Gemini free-tier request limits unknown; no 429 seen yet
- gemini-2.5-flash is not available to new accounts; default is gemini-3.5-flash-lite, set via GEMINI_MODEL
- Generated tests are suggestions and may contain wrong assertions; never executed by the app
- npm audit: 2 vulnerabilities (1 high) via monaco-editor -> dompurify; accepted, mention in report
- Monaco loads from a CDN, so the editor needs internet on first load
- Windows line endings leave a stray \r in the AI prompt
- A trailing newline counts as an extra line for finding validation
- requirements.txt mixes runtime and test packages
- /api/review and /api/tests/generate duplicate their error mapping
- Original 25 Dec 2026 deadline has passed; project continues regardless

## Next task
- G-01 GitHub import
