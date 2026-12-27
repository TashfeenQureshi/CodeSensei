# CodeSensei: Software Requirements Specification

Project A-11, BS Software Engineering, 7th semester.
Group number, members and roll numbers: (add here)

## 1. Introduction

### 1.1 Problem statement
Beginner programmers rarely get their code reviewed. They miss bugs, bad
practices and security problems, and they do not know how to test their code.

### 1.2 Purpose
CodeSensei is a local web application where a beginner pastes Python code, or
imports a file from a public GitHub repository, and receives an AI code review
with line-by-line findings, a quality score with simple metrics, generated
pytest unit tests, and a saved history with before/after comparison.

### 1.3 Users
- Beginner programmer (primary user): submits code, reads findings, copies the
  generated tests and compares an improved version with the earlier one.
- Instructor or reviewer (secondary): opens the history to see how a student's
  code changed.

### 1.4 Scope
In scope: Python code, single-file analysis, public GitHub repositories,
AI review, metrics and score, pytest generation, history and comparison.
Out of scope: other languages, private repositories, user accounts, whole-repository
analysis, and running submitted code or generated tests.

### 1.5 Operating environment
A local laptop (tested on Ubuntu 22.04): React frontend on port 5173, FastAPI
backend on port 8000, SQLite database file, Google Gemini API (free tier) and
GitHub REST API reached over the internet.

## 2. Functional requirements

| ID | Requirement |
|----|-------------|
| FR-01 | The user can type, paste and edit Python code in a code editor. |
| FR-02 | The user can enter a public GitHub repository URL, see its Python files, and load one file (up to 20,000 bytes) into the editor. |
| FR-03 | The user can submit code for AI review and receive findings, each with a line number, severity (low, medium, high), category (bug, bad practice, security), explanation and suggested fix. |
| FR-04 | The system computes metrics without AI: total, blank, comment and code lines, function and class counts, longest function and approximate complexity, and reports syntax errors. |
| FR-05 | The system shows a quality score from 0 to 100, labelled as an educational estimate. |
| FR-06 | The user can generate pytest unit tests, shown as test cases (normal, edge, invalid) and copyable code. |
| FR-07 | The system saves every successful review automatically, with its code, results and the provider that produced it. |
| FR-08 | The user can list saved reviews and reopen one to restore its code and results. |
| FR-09 | The user can compare two saved reviews: score change, fixed, new and unchanged findings, and a code diff. |
| FR-10 | The system shows readable messages for empty input, invalid URLs, missing repositories, oversized files, rate limits, timeouts, invalid AI output and an unreachable backend. |
| FR-11 | Results from the offline mock provider carry a visible "mock" badge so they cannot be mistaken for real AI analysis. |

## 3. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-01 | The application runs locally on Ubuntu with simple commands, as in README.md. |
| NFR-02 | Only free services are used: no paid API and no credit card. |
| NFR-03 | API keys stay on the backend in a git-ignored .env file; only .env.example is committed. |
| NFR-04 | AI responses must follow a defined JSON structure and are validated before use; invalid responses are rejected. |
| NFR-05 | Submitted code and generated tests are never executed by the application. |
| NFR-06 | Input is validated: code up to 20,000 characters, GitHub URLs limited to github.com, file paths limited to safe .py paths. |
| NFR-07 | Failures of the AI service, GitHub or the database must not crash the application; a database failure must not lose a finished review. |
| NFR-08 | The interface is honest about uncertainty: the score is labelled an estimate and complexity is labelled approximate. |
| NFR-09 | The project installs and passes its tests from a clean clone using README.md. |

## 4. Constraints and assumptions
- Free-tier limits apply: Gemini daily limits (not measured) and 60 GitHub requests per hour without a key.
- The Monaco editor files load from a CDN, so the first load needs internet.
- AI findings and generated tests can be wrong and must be reviewed by the user.
