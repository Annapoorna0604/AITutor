#!/usr/bin/env bash
# setup_ollama.sh — Install Ollama and pull the recommended model
set -e

echo ""
echo "================================================"
echo "  AI Tutor — Ollama Setup"
echo "================================================"
echo ""

# Check if already installed
if command -v ollama &>/dev/null; then
  echo "▶ Ollama already installed: $(ollama --version)"
else
  echo "▶ Installing Ollama..."
  curl -fsSL https://ollama.ai/install.sh | sh
  echo "✓ Ollama installed"
fi

echo ""
echo "▶ Available models (choose based on your RAM):"
echo "   llama3.2   — 2 GB RAM  — fast, good quality        (recommended)"
echo "   mistral    — 4 GB RAM  — better reasoning"
echo "   gemma2:2b  — 1.5 GB RAM — very lightweight"
echo "   llava      — 4 GB RAM  — multimodal (image support)"
echo ""

# Read model choice
read -rp "Which model to pull? [llama3.2]: " MODEL
MODEL="${MODEL:-llama3.2}"

echo ""
echo "▶ Pulling $MODEL (this may take a few minutes)..."
ollama pull "$MODEL"

# Also pull llava for image support if not already chosen
if [ "$MODEL" != "llava" ]; then
  echo ""
  read -rp "Also pull 'llava' for image/handwriting support? [y/N]: " PULL_LLAVA
  if [[ "$PULL_LLAVA" =~ ^[Yy]$ ]]; then
    echo "▶ Pulling llava..."
    ollama pull llava
    echo "✓ llava pulled — image uploads will work with Ollama"
  fi
fi

# Update .env
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$(dirname "$SCRIPT_DIR")/backend/.env"

if [ -f "$ENV_FILE" ]; then
  # Update AI_PROVIDER and OLLAMA_MODEL in .env
  if grep -q "^AI_PROVIDER=" "$ENV_FILE"; then
    sed -i "s/^AI_PROVIDER=.*/AI_PROVIDER=ollama/" "$ENV_FILE"
  fi
  if grep -q "^OLLAMA_MODEL=" "$ENV_FILE"; then
    sed -i "s/^OLLAMA_MODEL=.*/OLLAMA_MODEL=$MODEL/" "$ENV_FILE"
  fi
  echo "✓ Updated backend/.env: AI_PROVIDER=ollama, OLLAMA_MODEL=$MODEL"
fi

echo ""
echo "================================================"
echo "  Ollama setup complete!"
echo "  Model: $MODEL"
echo "  Ollama runs at: http://localhost:11434"
echo "  Start the app:  ./scripts/start.sh"
echo "================================================"
echo ""
