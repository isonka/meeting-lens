"""Tests for output formatters."""

from meeting_lens.formatters.json_formatter import JSONFormatter
from meeting_lens.formatters.markdown import MarkdownFormatter
from meeting_lens.models import ActionItem, Decision, MeetingSummary, OpenQuestion, Sentiment


def _sample_summary() -> MeetingSummary:
    return MeetingSummary(
        title="Roadmap Review",
        date="2024-03-15",
        participants=["Alice", "Bob", "Carol"],
        tldr="The team agreed on launch timing and clarified immediate owners.",
        decisions=[Decision(summary="Launch moves to Friday", made_by="Alice")],
        action_items=[ActionItem(owner="Bob", task="Write migration runbook", due="Friday")],
        open_questions=[OpenQuestion(question="What is rollback plan?", raised_by="Bob")],
        sentiment=Sentiment.mixed,
        sentiment_notes="Some timeline tension, but constructive collaboration.",
    )


def test_markdown_formatter_output_contains_sections() -> None:
    output = MarkdownFormatter(color=False).format(_sample_summary())
    expected = (
        "# Meeting Summary\n\n"
        "**Date:** 2024-03-15  \n"
        "**Participants:** Alice, Bob, Carol  \n"
        "**Sentiment:** 🟡 Mixed — _Some timeline tension, but constructive collaboration._\n\n"
        "## TL;DR\n"
        "The team agreed on launch timing and clarified immediate owners.\n\n"
        "## ✅ Decisions\n"
        "- **Alice:** Launch moves to Friday\n\n"
        "## 📋 Action Items\n"
        "| Owner | Task | Due |\n"
        "|-------|------|-----|\n"
        "| Bob | Write migration runbook | Friday |\n\n"
        "## ❓ Open Questions\n"
        "- What is rollback plan? _(raised by Bob)_\n\n"
        "## 📊 Sentiment\n"
        "**Mixed** — Some timeline tension, but constructive collaboration."
    )
    assert output == expected


def test_json_formatter_output_is_valid_json() -> None:
    output = JSONFormatter().format(_sample_summary())
    assert '"sentiment": "mixed"' in output
    assert '"participants": [' in output
