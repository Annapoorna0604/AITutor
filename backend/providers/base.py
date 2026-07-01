from abc import ABC, abstractmethod
from typing import AsyncIterator


class AIProvider(ABC):
    """
    Abstract base for AI providers.
    All agents call stream_chat() — never the provider directly.
    """

    @abstractmethod
    async def stream_chat(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
        image_mime: str = "image/jpeg",
    ) -> AsyncIterator[str]:
        """
        Yields text tokens one at a time.

        messages: list of {"role": "user"|"assistant", "content": "..."}
        system_prompt: injected as system role
        image_b64: base64-encoded image (optional, for multimodal)
        image_mime: mime type of image
        """
        ...

    @abstractmethod
    async def chat(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
    ) -> str:
        """Non-streaming version — returns complete response string."""
        ...
