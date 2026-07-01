#!/usr/bin/env bash
# start_backend.sh — Start FastAPI backend on port 8000
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(dirname "$SCRIPT_DIR")/backend"

cd "$BACKEND_DIR"

if [ ! -d ".venv" ]; then
  echo "✗ Backend not set up. Run ./scripts/setup_all.sh first."
  exit 1
fi

if [ ! -f ".env" ]; then
  echo "✗ backend/.env not found. Run ./scripts/setup_backend.sh first."
  exit 1
fi

source .venv/bin/activate

echo ""
echo "▶ Starting AI Tutor backend..."
echo "  API:  http://localhost:8000"
echo "  Docs: http://localhost:8000/docs"
echo "  Press Ctrl+C to stop"
echo ""

uvicorn main:app --host 0.0.0.0 --port 8000 --reload
