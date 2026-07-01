from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from database import create_tables, engine
from routers import auth, session, chat, upload, practice, progress

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create DB tables if they don't exist
    await create_tables()
    # Enable WAL mode for SQLite
    from sqlalchemy import text
    async with engine.begin() as conn:
        await conn.execute(text("PRAGMA journal_mode=WAL;"))
    yield
    # Shutdown: nothing to clean up for SQLite


app = FastAPI(
    title=settings.app_name,
    description="Multi-agent AI tutor for KG–IIT level students",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────────────────────
# Must be explicit (not wildcard) when allow_credentials=True
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,          # needed for httpOnly refresh cookie
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(session.router)
app.include_router(chat.router)
app.include_router(upload.router)
app.include_router(practice.router)
app.include_router(progress.router)


# ── Exception Handling for Debugging ──────────────────────────────
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("uvicorn.error")

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    logger.error(f"Validation error details: {exc.errors()}")
    try:
        body = await request.body()
        logger.error(f"Validation error request body: {body.decode('utf-8')}")
    except Exception:
        pass
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )


# ── Health check ──────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health():
    from config import get_settings
    s = get_settings()
    provider_status = "unknown"
    try:
        if s.ai_provider == "ollama":
            from providers.ollama import OllamaProvider
            ok = await OllamaProvider().health_check()
            provider_status = "ok" if ok else "ollama_not_running"
        else:
            provider_status = "gemini_configured" if s.gemini_api_key else "gemini_key_missing"
    except Exception as e:
        provider_status = f"error: {e}"

    return {
        "status": "ok",
        "app": s.app_name,
        "ai_provider": s.ai_provider,
        "provider_status": provider_status,
    }
