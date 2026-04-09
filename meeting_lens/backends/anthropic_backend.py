"""Anthropic backend implementation."""

from __future__ import annotations

import json
import os
from typing import Any

from meeting_lens.backends.base import LLMBackend
from meeting_lens.models import BackendError, MeetingSummary

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = (
    "You are a meeting analysis assistant. Return only valid JSON matching the "
    "MeetingSummary schema. Keep fields concise, factual, and grounded in transcript text."
)

USER_PROMPT_TEMPLATE = """Analyse this meeting transcript and produce JSON that matches exactly this schema:
{schema}

Transcript:
{transcript}
"""


class AnthropicBackend(LLMBackend):
    """Summarise transcripts via Anthropic messages API."""

    def __init__(self, model: str | None = None) -> None:
        """Create backend, validating API key and optional SDK availability."""
        self.model = model or DEFAULT_ANTHROPIC_MODEL
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise BackendError("Missing ANTHROPIC_API_KEY environment variable.")
        try:
            from anthropic import AsyncAnthropic
        except ImportError as exc:
            raise BackendError(
                "Anthropic backend dependencies are missing. Install with: pip install 'meeting-lens[anthropic]'"
            ) from exc
        self._client = AsyncAnthropic(api_key=self.api_key)

    async def summarise(self, transcript: str) -> MeetingSummary:
        """Request structured output from Anthropic and validate as MeetingSummary."""
        schema_text = json.dumps(MeetingSummary.model_json_schema(), indent=2)
        prompt = USER_PROMPT_TEMPLATE.format(schema=schema_text, transcript=transcript)
        try:
            response = await self._client.messages.create(
                model=self.model,
                system=SYSTEM_PROMPT,
                max_tokens=2500,
                messages=[{"role": "user", "content": prompt}],
            )
            content = _extract_anthropic_content(response)
            payload = json.loads(content)
            return MeetingSummary.model_validate(payload)
        except BackendError:
            raise
        except Exception as exc:
            raise BackendError(f"Anthropic summarisation failed: {exc}") from exc


def _extract_anthropic_content(response: Any) -> str:
    """Extract plain text content from an Anthropic message response."""
    blocks = getattr(response, "content", None)
    if not blocks:
        raise BackendError("Anthropic response did not include content blocks.")
    for block in blocks:
        text = getattr(block, "text", None)
        if text and isinstance(text, str):
            return text
    raise BackendError("Anthropic response did not include JSON text content.")
