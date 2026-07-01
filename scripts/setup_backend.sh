#!/usr/bin/env bash
# setup_backend.sh — Create Python venv and install all dependencies
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(dirname "$SCRIPT_DIR")/backend"

echo "▶ Backend dir: $BACKEND_DIR"

# Check Python version
PYTHON=$(command -v python3.11 || command -v python3 || echo "")
if [ -z "$PYTHON" ]; then
  echo "✗ Python 3.11+ not found. Please install Python 3.11 first."
  exit 1
fi

PYVER=$($PYTHON --version 2>&1 | awk '{print $2}')
echo "▶ Using Python $PYVER at $PYTHON"

# Create venv
cd "$BACKEND_DIR"
if [ -d ".venv" ]; then
  CURRENT_VENV_PATH="$(pwd)/.venv"
  if ! .venv/bin/python --version &>/dev/null; then
    echo "▶ Virtual environment Python interpreter is broken. Recreating..."
    rm -rf .venv
  elif [ -f ".venv/bin/activate" ] && ! grep -q "VIRTUAL_ENV=['\"]${CURRENT_VENV_PATH}['\"]" ".venv/bin/activate"; then
    echo "▶ Virtual environment path has changed (moved from another directory). Recreating..."
    rm -rf .venv
  fi
fi

if [ ! -d ".venv" ]; then
  echo "▶ Creating virtual environment..."
  $PYTHON -m venv .venv
else
  echo "▶ Virtual environment already exists, skipping create"
fi

# Activate and install
echo "▶ Installing Python dependencies..."
source .venv/bin/activate
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet

# Copy .env if not present
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "▶ Created backend/.env from .env.example — please edit it before starting"
fi

# Create uploads dir placeholder
touch "$BACKEND_DIR/uploads/.gitkeep"

echo "✓ Backend setup complete"
