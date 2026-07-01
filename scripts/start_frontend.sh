#!/usr/bin/env bash
# start_frontend.sh — Start React frontend on port 5173
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$(dirname "$SCRIPT_DIR")/frontend"

cd "$FRONTEND_DIR"

if [ ! -d "node_modules" ]; then
  echo "✗ Frontend not set up. Run ./scripts/setup_all.sh first."
  exit 1
fi

echo ""
echo "▶ Starting AI Tutor frontend..."
echo "  App: http://localhost:5173"
echo "  Press Ctrl+C to stop"
echo ""

npm run dev
