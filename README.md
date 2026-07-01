# AI Tutor

An intelligent multi-agent tutoring app for students from KG to IIT-JEE level.
Covers Math, Physics, Chemistry, and Biology across CBSE / ICSE / JEE / CET boards.

## Quick Start

```bash
# 1. Clone and enter project
cd AITutor

# 2. Set up environment
cp backend/.env.example backend/.env
# Edit backend/.env — set AI_PROVIDER and optionally GEMINI_API_KEY

# 3. Start everything
./scripts/start.sh
```

That's it. The app opens at http://localhost:5173

---

## AI Provider Setup (choose one — both are free)

### Option A: Ollama — local, fully offline, no API key
```bash
./scripts/setup_ollama.sh
```
This installs Ollama and pulls the recommended model automatically.

### Option B: Gemini — Google's free cloud API
1. Go to https://aistudio.google.com/app/apikey
2. Create a free API key (no billing required)
3. Add to `backend/.env`:
   ```
   AI_PROVIDER=gemini
   GEMINI_API_KEY=your_key_here
   ```

---

## Scripts

| Script | What it does |
|---|---|
| `./scripts/start.sh` | Start backend + frontend together |
| `./scripts/start_backend.sh` | Start FastAPI backend only (port 8000) |
| `./scripts/start_frontend.sh` | Start React frontend only (port 5173) |
| `./scripts/setup_ollama.sh` | Install Ollama + pull model |
| `./scripts/setup_backend.sh` | Create Python venv + install dependencies |
| `./scripts/setup_frontend.sh` | Install Node dependencies |
| `./scripts/setup_all.sh` | Run all setup steps (first-time use) |
| `./scripts/db_migrate.sh` | Run Alembic database migrations |
| `./scripts/stop.sh` | Stop all running services |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite + Tailwind CSS + KaTeX |
| Backend | Python 3.11 + FastAPI + Uvicorn |
| Database | SQLite + SQLAlchemy async + Alembic |
| Auth | JWT (access + refresh tokens) |
| AI (local) | Ollama — llama3.2 / llava |
| AI (cloud) | Google Gemini 1.5 Flash (free tier) |

## Requirements

- Python 3.11+
- Node.js 18+
- (Optional) Ollama — installed by `setup_ollama.sh`

## Phase 2 Roadmap

See `docs/architecture.md` → Section 16 for the full Phase 2 backlog including
Google OAuth, PostgreSQL, multi-device sync, practice timer, and more.
