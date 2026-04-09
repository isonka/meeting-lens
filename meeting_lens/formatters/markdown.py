"""Markdown formatter for MeetingSummary."""

from __future__ import annotations

from meeting_lens.models import MeetingSummary, Sentiment

SENTIMENT_ICON = {
    Sentiment.positive: "🟢",
    Sentiment.neutral: "⚪",
    Sentiment.mixed: "🟡",
    Sentiment.negative: "🔴",
}


class MarkdownFormatter:
    """Render meeting summaries as human-readable markdown."""

    def __init__(self, color: bool = True) -> None:
        """Initialize formatter with optional ANSI coloring."""
        self.color = color

    def format(self, summary: MeetingSummary) -> str:
        """Return markdown output for a meeting summary."""
        participants = ", ".join(summary.participants) if summary.participants else "—"
        date_text = summary.date or "—"
        sentiment_label = summary.sentiment.value.capitalize()
        icon = SENTIMENT_ICON[summary.sentiment]
        sentiment_text = f"{icon} {sentiment_label} — _{summary.sentiment_notes}_"

        lines: list[str] = [
            "# Meeting Summary",
            "",
            f"**Date:** {date_text}  ",
            f"**Participants:** {participants}  ",
            f"**Sentiment:** {sentiment_text}",
            "",
            "## TL;DR",
            summary.tldr,
            "",
            "## ✅ Decisions",
        ]
        if summary.decisions:
            for decision in summary.decisions:
                made_by = decision.made_by or "Team"
                lines.append(f"- **{made_by}:** {decision.summary}")
        else:
            lines.append("- None")

        lines.extend(["", "## 📋 Action Items", "| Owner | Task | Due |", "|-------|------|-----|"])
        if summary.action_items:
            for item in summary.action_items:
                owner = item.owner or "—"
                due = item.due or "—"
                lines.append(f"| {owner} | {item.task} | {due} |")
        else:
            lines.append("| — | — | — |")

        lines.extend(["", "## ❓ Open Questions"])
        if summary.open_questions:
            for question in summary.open_questions:
                if question.raised_by:
                    lines.append(f"- {question.question} _(raised by {question.raised_by})_")
                else:
                    lines.append(f"- {question.question}")
        else:
            lines.append("- None")

        lines.extend(
            [
                "",
                "## 📊 Sentiment",
                f"**{sentiment_label}** — {summary.sentiment_notes}",
            ]
        )

        rendered = "\n".join(lines)
        if self.color:
            return rendered
        return _strip_ansi(rendered)


def _strip_ansi(text: str) -> str:
    """No-op for compatibility when no ANSI codes are emitted."""
    return text
