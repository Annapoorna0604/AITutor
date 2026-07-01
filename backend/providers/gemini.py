import base64
from typing import AsyncIterator
import asyncio

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from providers.base import AIProvider
from config import get_settings

settings = get_settings()


class GeminiProvider(AIProvider):
    """
    Google Gemini 1.5 Flash — free tier.
    15 RPM, 1M tokens/day. Natively multimodal.
    Requires GEMINI_API_KEY in .env (free at aistudio.google.com)
    """

    # Relax safety filters for educational content
    SAFETY_SETTINGS = {
        HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
        HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_ONLY_HIGH,
        HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
        HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
    }

    def __init__(self):
        if not settings.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not set in .env")
        genai.configure(api_key=settings.gemini_api_key)
        self.model_name = settings.gemini_model

    def _get_model(self, system_prompt: str):
        generation_config = {}
        if "json" in system_prompt.lower():
            generation_config["response_mime_type"] = "application/json"
        return genai.GenerativeModel(
            model_name=self.model_name,
            system_instruction=system_prompt,
            safety_settings=self.SAFETY_SETTINGS,
            generation_config=generation_config,
        )

    def _build_history(self, messages: list[dict], image_b64: str | None, image_mime: str) -> list[dict]:
        """Convert to Gemini content format."""
        history = []
        for i, msg in enumerate(messages):
            role = "user" if msg["role"] == "user" else "model"
            parts = [msg["content"]]

            # Attach image to last user message
            if image_b64 and msg["role"] == "user" and i == len(messages) - 1:
                parts = [
                    {"inline_data": {"mime_type": image_mime, "data": image_b64}},
                    msg["content"],
                ]
            history.append({"role": role, "parts": parts})
        return history

    async def stream_chat(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
        image_mime: str = "image/jpeg",
    ) -> AsyncIterator[str]:
        print(f"[AI INFO] Calling Gemini model: {self.model_name} (streaming)")
        try:
            model = self._get_model(system_prompt)
            history = self._build_history(messages[:-1], None, image_mime)  # all but last
            last = messages[-1]

            chat = model.start_chat(history=history)

            # Build last message parts
            last_parts = [last["content"]]
            if image_b64 and last["role"] == "user":
                last_parts = [
                    {"inline_data": {"mime_type": image_mime, "data": image_b64}},
                    last["content"],
                ]

            # Gemini streaming is sync — run in thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: chat.send_message(last_parts, stream=True),
            )

            for chunk in response:
                try:
                    t = chunk.text
                    if t:
                        yield t
                except ValueError:
                    yield "I'm sorry, I don't have access to real-time information or this topic is outside our educational scope. Let's focus on your study subjects like Math and Science!"
                    break
        except Exception as e:
            print(f"[AI ERROR] Gemini stream_chat failed: {e}")
            yield "I'm sorry, I don't have access to real-time information or this topic is outside our educational scope. Let's focus on your study subjects like Math and Science!"

    async def chat(
        self,
        messages: list[dict],
        system_prompt: str,
        image_b64: str | None = None,
    ) -> str:
        print(f"[AI INFO] Calling Gemini model: {self.model_name} (blocking)")
        try:
            model = self._get_model(system_prompt)
            history = self._build_history(messages[:-1], None, "image/jpeg")
            last = messages[-1]

            last_parts = [last["content"]]
            if image_b64 and last["role"] == "user":
                last_parts = [
                    {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}},
                    last["content"],
                ]

            loop = asyncio.get_event_loop()
            chat = model.start_chat(history=history)
            response = await loop.run_in_executor(
                None,
                lambda: chat.send_message(last_parts)
            )
            try:
                return response.text
            except ValueError:
                return "I'm sorry, I don't have access to real-time information or this topic is outside our educational scope. Let's focus on your study subjects like Math and Science!"
        except Exception as e:
            print(f"[AI ERROR] Gemini chat failed: {e}")
            return "I'm sorry, I don't have access to real-time information or this topic is outside our educational scope. Let's focus on your study subjects like Math and Science!"
