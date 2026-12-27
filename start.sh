#!/bin/bash
# CodeSensei launcher: starts the backend (port 8000) and the frontend (port 5173).
# Press Ctrl+C to stop both.
set -e
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

for p in 8000 5173; do
  if (echo > /dev/tcp/127.0.0.1/$p) 2>/dev/null; then
    echo "Port $p is already in use. Stop the other CodeSensei run first."
    exit 1
  fi
done

if [ ! -d "$ROOT/backend/venv" ]; then
  echo "First run: creating the Python environment..."
  python3 -m venv "$ROOT/backend/venv"
  "$ROOT/backend/venv/bin/pip" install -q -r "$ROOT/backend/requirements.txt"
fi
if [ ! -f "$ROOT/backend/.env" ]; then
  cp "$ROOT/backend/.env.example" "$ROOT/backend/.env"
  echo "Created backend/.env with the offline mock AI provider."
fi
if [ ! -d "$ROOT/frontend/node_modules" ]; then
  echo "First run: installing frontend packages..."
  (cd "$ROOT/frontend" && npm install --silent)
fi

BACK_PID=""
FRONT_PID=""
cleanup() {
  trap - EXIT
  echo
  echo "Stopping CodeSensei..."
  kill ${BACK_PID:-} ${FRONT_PID:-} 2>/dev/null || true
  wait ${BACK_PID:-} ${FRONT_PID:-} 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 0' INT TERM

cd "$ROOT/backend"
./venv/bin/uvicorn app.main:app --port 8000 &
BACK_PID=$!
cd "$ROOT/frontend"
./node_modules/.bin/vite --strictPort &
FRONT_PID=$!

(sleep 5; xdg-open http://localhost:5173 >/dev/null 2>&1 || true) &

echo "CodeSensei is starting. Open http://localhost:5173 (Ctrl+C to stop)."
wait -n "$BACK_PID" "$FRONT_PID" || true
echo "A server stopped unexpectedly. Check the messages above."
