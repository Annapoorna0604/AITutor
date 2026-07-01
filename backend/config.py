from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    app_name: str = "AI Tutor"
    debug: bool = True

    # AI Provider
    ai_provider: str = "ollama"          # "ollama" or "gemini"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    ollama_vision_model: str = "llava"   # for image support

    # Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # Database
    database_url: str = "sqlite+aiosqlite:///./tutor.db"
    show_sql: bool = False

    # Auth
    secret_key: str = "change-this-to-a-random-secret-key-min-32-chars"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    # Uploads
    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 5

    # CORS
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
