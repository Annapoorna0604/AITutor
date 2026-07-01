#!/usr/bin/env bash
# start.sh — Start both backend and frontend together
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

# Validate setup
if [ ! -d "$BACKEND_DIR/.venv" ]; then
  echo "✗ Not set up yet. Run ./scripts/setup_all.sh first."
  exit 1
fi

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
  echo "✗ Frontend not set up. Run ./scripts/setup_all.sh first."
  exit 1
fi

if [ ! -f "$BACKEND_DIR/.env" ]; then
  echo "✗ backend/.env missing. Copy from .env.example and configure it."
  exit 1
fi

# Stop any currently running services to ensure a clean restart
"$SCRIPT_DIR/stop.sh"


# Check if Ollama is needed and running
AI_PROVIDER=$(grep "^AI_PROVIDER=" "$BACKEND_DIR/.env" | cut -d= -f2 | tr -d ' ')
if [ "$AI_PROVIDER" = "ollama" ] || [ -z "$AI_PROVIDER" ]; then
  if ! curl -s http://localhost:11434 &>/dev/null; then
    echo ""
    echo "⚠  Ollama is not running. Starting Ollama..."
    ollama serve &>/dev/null &
    sleep 2
    echo "✓  Ollama started"
  else
    echo "✓  Ollama already running"
  fi
fi

echo ""
echo "================================================"
echo "  AI Tutor — Starting Services"
echo "================================================"

# Start backend in background
echo ""
echo "▶ Starting backend (port 8000)..."
cd "$BACKEND_DIR"
source .venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &>/tmp/aitutor_backend.log &
BACKEND_PID=$!
echo "  PID: $BACKEND_PID  |  Logs: /tmp/aitutor_backend.log"

# Wait for backend to be ready
echo "▶ Waiting for backend to be ready..."
for i in {1..20}; do
  if curl -s http://localhost:8000/health &>/dev/null; then
    echo "✓ Backend ready"
    break
  fi
  sleep 1
  if [ $i -eq 20 ]; then
    echo "✗ Backend did not start in time. Check /tmp/aitutor_backend.log"
    exit 1
  fi
done

# Start frontend in background
echo ""
echo "▶ Starting frontend (port 5173)..."
cd "$FRONTEND_DIR"
npm run dev &>/tmp/aitutor_frontend.log &
FRONTEND_PID=$!
echo "  PID: $FRONTEND_PID  |  Logs: /tmp/aitutor_frontend.log"

# Save PIDs for stop script
echo "$BACKEND_PID" > /tmp/aitutor_backend.pid
echo "$FRONTEND_PID" > /tmp/aitutor_frontend.pid

echo ""
echo "================================================"
echo "  AI Tutor is running!"
echo ""
echo "  App:      http://localhost:5173"
echo "  API docs: http://localhost:8000/docs"
echo ""
echo "  Logs:"
echo "    Backend:  tail -f /tmp/aitutor_backend.log"
echo "    Frontend: tail -f /tmp/aitutor_frontend.log"
echo ""
echo "  Stop: ./scripts/stop.sh"
echo "================================================"
echo ""

# Keep script alive and show backend logs
tail -f /tmp/aitutor_backend.log
