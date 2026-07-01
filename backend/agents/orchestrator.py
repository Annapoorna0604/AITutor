import json
from typing import AsyncIterator

from providers.factory import get_provider
from utils.prompts import (
    build_orchestrator_prompt,
    build_concept_tutor_prompt,
    build_socratic_solver_prompt,
)
from utils.json_sanitize import sanitize_json_latex


class Orchestrator:
    """
    Routes student messages to the correct agent and streams the response.
    All agents share the same provider abstraction.
    """

    async def classify_intent(
        self,
        message: str,
        grade: str,
        board: str,
        subjects: list[str],
        history: list[dict],
    ) -> dict:
        """Ask the orchestrator agent to classify intent. Returns dict."""
        provider = get_provider()
        system = build_orchestrator_prompt(grade, board, subjects)
        messages = history[-4:] + [{"role": "user", "content": message}]  # last 4 + current

        try:
            raw = await provider.chat(messages, system)
            # Strip any accidental markdown fences
            raw = raw.strip().removeprefix("```json").removesuffix("```").strip()
            sanitized = sanitize_json_latex(raw)
            return json.loads(sanitized)
        except Exception:
            # Default fallback
            return {"intent": "chat", "subject": None, "topic": None, "difficulty": None}

    async def stream(
        self,
        message: str,
        history: list[dict],
        grade: str,
        board: str,
        subjects: list[str],
        subject_override: str | None = None,
        mode: str = "chat",
        image_b64: str | None = None,
        image_mime: str = "image/jpeg",
    ) -> AsyncIterator[str]:
        """
        Main entry point. Classifies intent, picks agent, streams response.
        Yields: text tokens, then a final JSON metadata line prefixed with __META__
        """
        provider = get_provider()

        # Classify intent (skip for explicit modes)
        if mode == "solve":
            intent_data = {"intent": "solve_problem", "subject": subject_override, "topic": None}
        elif mode == "practice":
            intent_data = {"intent": "practice", "subject": subject_override, "topic": None}
        else:
            intent_data = await self.classify_intent(message, grade, board, subjects, history)

        intent = intent_data.get("intent", "chat")
        subject = subject_override or intent_data.get("subject") or (subjects[0] if subjects else "General")

        # Pick system prompt based on intent
        if intent == "learn_concept":
            system = build_concept_tutor_prompt(grade, board, subject)
        elif intent == "solve_problem":
            system = build_socratic_solver_prompt(grade, board, subject)
        elif intent == "practice":
            system = f"""You are a warm, encouraging AI tutor helping a {grade} student practicing {subject} under the {board} curriculum.
The student wants to practice. Present exactly ONE grade-appropriate practice problem in plain text.
Ask them to try solving it and reply with their step-by-step working or answer.
Do NOT output JSON or any raw code structure. Do NOT show the correct answer or options unless they ask.
Keep your response concise, friendly, and visually clear (use bullet points or math formatting where needed)."""
        else:
            # General chat — friendly tutor persona
            system = f"""You are a friendly, encouraging AI tutor for a {grade} student studying {', '.join(subjects)} under {board} curriculum.
Answer questions helpfully. Use markdown and LaTeX math ($...$ inline, $$...$$ display) where appropriate.
When explaining concepts, processes, structures, cycles, or relationships, ALWAYS include a visual flowchart or diagram using Mermaid syntax (wrapped in ```mermaid ... ``` code blocks). Keep text explanations concise and highly visual; avoid walls of text.

Strict Mermaid Syntax Rules (CRITICAL for rendering):
- Keep diagrams simple. Use `graph TD` (top-down) or `graph LR` (left-to-right).
- Always quote node labels containing spaces, parentheses, or special characters. Example: A["Node Label (with info)"] or B["Label with spaces"].
- Node IDs must be plain alphanumeric (e.g., A, B, step1, step2).
- Use `%%` for comments. Never use `#` or `//` for comments in Mermaid.
- Do not write markdown fences or conversational text inside the ```mermaid block.

Off-Topic Filter: If the student asks about topics completely unrelated to school, academics, or their active subjects (e.g. sports scores, recipe cooking guides, celebrity gossip, gaming news), you MUST politely decline to answer, remind them that you are their AI Study Tutor, and guide them back to their educational subjects ({', '.join(subjects)}).

Keep responses concise and age-appropriate."""

        messages = history + [{"role": "user", "content": message}]

        # Stream tokens
        async for token in provider.stream_chat(messages, system, image_b64, image_mime):
            yield token

        # Send metadata at end (for frontend to store)
        meta = {
            "intent": intent,
            "agent": self._agent_name(intent),
            "subject": subject,
            "topic": intent_data.get("topic"),
        }
        yield f"\n__META__{json.dumps(meta)}"

    def _agent_name(self, intent: str) -> str:
        return {
            "learn_concept": "concept_tutor",
            "solve_problem": "socratic_solver",
            "practice": "practice_generator",
            "review": "concept_tutor",
        }.get(intent, "chat")


# Singleton
orchestrator = Orchestrator()
