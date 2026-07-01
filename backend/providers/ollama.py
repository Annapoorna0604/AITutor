import json
from typing import AsyncIterator
import httpx

from providers.base import AIProvider
from config import get_settings

settings = get_settings()


class OllamaProvider(AIProvider):
    """
    Calls Ollama running locally at localhost:11434.
    No API key required. Fully offline.

    For text: uses OLLAMA_MODEL (e.g. llama3.2)
    For images: uses OLLAMA_VISION_MODEL (e.g. llava)
    """

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.vision_model = settings.ollama_vision_model

    def _build_messages(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
    ) -> tuple[list[dict], str]:
        """Returns (ollama_messages, model_to_use)"""
        model = self.vision_model if image_b64 else self.model

        ollama_messages = [{"role": "system", "content": system_prompt}]

        for i, msg in enumerate(messages):
            m = {"role": msg["role"], "content": msg["content"]}
            # Attach image to the last user message only
            if image_b64 and msg["role"] == "user" and i == len(messages) - 1:
                m["images"] = [image_b64]
            ollama_messages.append(m)

        return ollama_messages, model

    async def stream_chat(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
        image_mime: str = "image/jpeg",
    ) -> AsyncIterator[str]:
        ollama_messages, model = self._build_messages(messages, system_prompt, image_b64)
        print(f"[AI INFO] Calling Ollama model: {model} (streaming)")

        async with httpx.AsyncClient(timeout=120) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json={"model": model, "messages": ollama_messages, "stream": True},
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        data = json.loads(line)
                        token = data.get("message", {}).get("content", "")
                        if token:
                            yield token
                        if data.get("done"):
                            break
                    except json.JSONDecodeError:
                        continue

    async def chat(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
    ) -> str:
        ollama_messages, model = self._build_messages(messages, system_prompt, image_b64)
        print(f"[AI INFO] Calling Ollama model: {model} (blocking)")

        payload = {"model": model, "messages": ollama_messages, "stream": False}
        if "json" in system_prompt.lower():
            payload["format"] = "json"

        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("message", {}).get("content", "")

    async def health_check(self) -> bool:
        """Check if Ollama is running."""
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                r = await client.get(f"{self.base_url}/api/tags")
                return r.status_code == 200
        except Exception:
            return False
