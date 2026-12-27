# CodeSensei

AI code reviewer and unit test generator for beginner Python programmers.
Semester project A-11 (BS Software Engineering, 7th semester).

Paste Python code or import a file from a public GitHub repository. CodeSensei
reviews it, scores it, generates pytest tests, and keeps a history so you can
compare two versions of your code.

## Features

1. Monaco code editor and public GitHub repository import (GitHub REST API)
2. AI review report with line-by-line findings (bugs, bad practices, security)
3. Quality score (0-100) and simple metrics (lines, functions, complexity)
4. Pytest unit test generator
5. Review history (SQLite) and before/after comparison

## Tech stack

- Frontend: React 19, Vite, Tailwind CSS, Monaco editor
- Backend: Python, FastAPI, SQLite
- AI: Google Gemini API (free tier). A built-in mock provider works offline.
- Tests: pytest

## Free services used

- Google Gemini API through Google AI Studio (free key, no credit card)
- GitHub REST API (public data, no key, limited to 60 requests per hour per IP)
- The Monaco editor files load from a CDN, so the editor needs internet on first load

## Requirements

Git, Python 3.10 or newer, Node.js and npm. Tested on Ubuntu 22.04 with
Python 3.10, Node 22 and npm 10.

## Setup

Backend:

    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

Frontend (in a second terminal):

    cd frontend
    npm install

## Quick start (one command)

From the project root, run:

    ./start.sh

On the first run it creates the Python environment, installs the packages,
starts the backend and the frontend, and opens http://localhost:5173.
Press Ctrl+C to stop both. If the script is not executable, run
chmod +x start.sh first.

## Configure the AI provider

Open backend/.env. It has three settings:

- AI_PROVIDER: "mock" (offline, always returns the same sample review) or "gemini" (real AI)
- GEMINI_API_KEY: your free key from https://aistudio.google.com/apikey
- GEMINI_MODEL: the model name, default gemini-3.5-flash-lite

To use the real AI, set AI_PROVIDER=gemini and paste your key. The mock provider
needs no key, so the app runs out of the box. Never commit backend/.env, and
restart the backend after changing it.

## Run

Backend (from the backend folder, with the venv active):

    uvicorn app.main:app --reload

Frontend (from the frontend folder):

    npm run dev

Open http://localhost:5173. The frontend expects the backend on port 8000.

## Run the tests

    cd backend
    source venv/bin/activate
    python -m pytest

The tests never call Google or GitHub; both are replaced by fakes.

## Using CodeSensei

- Type or paste Python code, or use "Import from GitHub", enter a repository URL,
  and pick a .py file.
- "Review code" shows a score, metrics and findings with line numbers.
- "Generate tests" produces pytest code that expects your code in a file named
  solution.py. Review the tests before running them yourself.
- Every review is saved in the History list. Tick two reviews and press
  "Compare" to see the score change, fixed and new findings, and a code diff.
- A "mock" badge marks results from the offline mock provider, so they are
  never mistaken for real AI analysis.

## Safety notes

- Submitted code and generated tests are never executed by the application.
- Code sent to the AI is treated as untrusted text, and the AI response is
  validated before it is shown or saved.
- The API key stays in backend/.env on the server side and is never sent to the browser.
- GitHub import accepts only github.com repository URLs, only .py files, and
  files up to 20,000 bytes.

## Limitations

- Python only.
- The real AI was checked on a small number of samples. Findings and generated
  tests can be wrong, so review them before trusting them.
- The quality score is an educational estimate, not a certification.
- Comparison matches findings by category and title, which is approximate.
- Free-tier limits of Gemini and GitHub may interrupt use. Result caching and a
  demo mode are not implemented yet.

## Authors

Add group number, member names and roll numbers here.
