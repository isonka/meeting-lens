"""OpenAI backend implementation."""

from __future__ import annotations

import json
import os
from typing import Any

from meeting_lens.backends.base import LLMBackend
from meeting_lens.models import BackendError, MeetingSummary

DEFAULT_OPENAI_MODEL = "gpt-4o"

SYSTEM_PROMPT = (
    "You are a meeting analysis assistant. Return only valid JSON matching the "
    "MeetingSummary schema. Keep fields concise, factual, and grounded in transcript text."
)

USER_PROMPT_TEMPLATE = """Analyse this meeting transcript and produce JSON that matches exactly this schema:
{schema}

Transcript:
{transcript}
"""


class OpenAIBackend(LLMBackend):
    """Summarise transcripts via OpenAI chat completions."""

    def __init__(self, model: str | None = None) -> None:
        """Create backend, validating API key and optional SDK availability."""
        self.model = model or DEFAULT_OPENAI_MODEL
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise BackendError("Missing OPENAI_API_KEY environment variable.")
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise BackendError(
                "OpenAI backend dependencies are missing. Install with: pip install 'meeting-lens[openai]'"
            ) from exc
        self._client = AsyncOpenAI(api_key=self.api_key)

    async def summarise(self, transcript: str) -> MeetingSummary:
        """Request structured output from OpenAI and validate as MeetingSummary."""
        schema_text = json.dumps(MeetingSummary.model_json_schema(), indent=2)
        prompt = USER_PROMPT_TEMPLATE.format(schema=schema_text, transcript=transcript)

        try:
            response = await self._client.chat.completions.create(
                model=self.model,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
            )
            content = _extract_openai_content(response)
            payload = json.loads(content)
            return MeetingSummary.model_validate(payload)
        except BackendError:
            raise
        except Exception as exc:
            raise BackendError(f"OpenAI summarisation failed: {exc}") from exc


def _extract_openai_content(response: Any) -> str:
    """Extract plain text content from a chat completion response."""
    if not getattr(response, "choices", None):
        raise BackendError("OpenAI response did not include choices.")
    message = response.choices[0].message
    content = message.content if message else None
    if not content or not isinstance(content, str):
        raise BackendError("OpenAI response did not include JSON content.")
    return content
