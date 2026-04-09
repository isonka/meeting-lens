"""JSON formatter for MeetingSummary."""

from __future__ import annotations

import json

from meeting_lens.models import MeetingSummary


class JSONFormatter:
    """Render meeting summaries as canonical JSON."""

    def format(self, summary: MeetingSummary) -> str:
        """Return JSON text representation of a MeetingSummary."""
        return json.dumps(summary.model_dump(mode="json"), indent=2)
