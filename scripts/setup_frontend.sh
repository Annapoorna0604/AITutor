#!/usr/bin/env bash
# setup_frontend.sh — Install Node dependencies for React frontend
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$(dirname "$SCRIPT_DIR")/frontend"

echo "▶ Frontend dir: $FRONTEND_DIR"

# Check Node
if ! command -v node &>/dev/null; then
  echo "✗ Node.js not found. Please install Node.js 18+ from https://nodejs.org"
  exit 1
fi

NODEVER=$(node --version)
echo "▶ Using Node $NODEVER"

cd "$FRONTEND_DIR"
echo "▶ Installing Node dependencies..."
npm install --silent

echo "✓ Frontend setup complete"
