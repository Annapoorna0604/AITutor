#!/usr/bin/env bash
# db_migrate.sh — Run Alembic migrations to create/update DB schema
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(dirname "$SCRIPT_DIR")/backend"

cd "$BACKEND_DIR"

if [ ! -d ".venv" ]; then
  echo "✗ Backend not set up yet. Run ./scripts/setup_backend.sh first."
  exit 1
fi

source .venv/bin/activate

echo "▶ Running database migrations..."
alembic upgrade head
echo "✓ Database is up to date"
