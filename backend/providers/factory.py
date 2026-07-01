from functools import lru_cache
from providers.base import AIProvider
from config import get_settings

settings = get_settings()


@lru_cache()
def get_provider() -> AIProvider:
    """
    Returns the configured AI provider singleton.
    Controlled by AI_PROVIDER env var: 'ollama' (default) or 'gemini'.
    """
    provider = settings.ai_provider.lower().strip()
    print(f"[AI INFO] Active AI Provider initialized: {provider.upper()}")

    if provider == "gemini":
        from providers.gemini import GeminiProvider
        return GeminiProvider()
    else:
        # Default: Ollama (local, free, no API key)
        from providers.ollama import OllamaProvider
        return OllamaProvider()
