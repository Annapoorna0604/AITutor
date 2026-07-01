#!/usr/bin/env bash
# stop.sh — Stop all AI Tutor services

echo "▶ Stopping AI Tutor services..."

# Kill by saved PIDs
for SVC in backend frontend; do
  PID_FILE="/tmp/aitutor_${SVC}.pid"
  if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
      kill "$PID"
      echo "✓ Stopped $SVC (PID $PID)"
    else
      echo "  $SVC was not running"
    fi
    rm -f "$PID_FILE"
  fi
done

# Also kill any orphaned uvicorn / vite processes
pkill -f "uvicorn main:app" 2>/dev/null && echo "✓ Killed uvicorn" || true
pkill -f "vite" 2>/dev/null && echo "✓ Killed vite" || true

echo "✓ All services stopped"
