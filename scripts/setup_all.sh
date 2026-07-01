#!/usr/bin/env bash
# setup_all.sh — First-time setup: backend venv, frontend deps, DB migration
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo ""
echo "================================================"
echo "  AI Tutor — First Time Setup"
echo "================================================"
echo ""

# ── Backend ──────────────────────────────────────────
echo "▶ Setting up Python backend..."
bash "$SCRIPT_DIR/setup_backend.sh"

# ── Frontend ─────────────────────────────────────────
echo ""
echo "▶ Setting up React frontend..."
bash "$SCRIPT_DIR/setup_frontend.sh"

# ── Database ─────────────────────────────────────────
echo ""
echo "▶ Running database migrations..."
bash "$SCRIPT_DIR/db_migrate.sh"

echo ""
echo "================================================"
echo "  Setup complete!"
echo ""
echo "  Next steps:"
echo "  1. Edit backend/.env (set AI_PROVIDER)"
echo "  2. If using Ollama: run ./scripts/setup_ollama.sh"
echo "  3. Start the app:   ./scripts/start.sh"
echo "================================================"
echo ""
