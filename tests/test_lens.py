"""Tests for MeetingLens orchestration."""

from meeting_lens.backends.base import LLMBackend
from meeting_lens.formatters.markdown import MarkdownFormatter
from meeting_lens.lens import MeetingLens
from meeting_lens.models import ActionItem, Decision, MeetingSummary, OpenQuestion, Sentiment


class MockBackend(LLMBackend):
    """Backend test double returning a fixed summary."""

    async def summarise(self, transcript: str) -> MeetingSummary:
        assert "Alice" in transcript
        return MeetingSummary(
            title="Mock Meeting",
            date="2024-03-15",
            participants=["Alice", "Bob"],
            tldr="Mocked summary output.",
            decisions=[Decision(summary="Proceed with migration", made_by="Team")],
            action_items=[ActionItem(owner="Bob", task="Draft plan", due="Friday")],
            open_questions=[OpenQuestion(question="Who validates rollback?", raised_by="Alice")],
            sentiment=Sentiment.neutral,
            sentiment_notes="Discussion was direct and balanced.",
        )


async def test_lens_run_wires_parser_to_backend() -> None:
    transcript = "Alice: Let's proceed.\nBob: I can take the follow-up."
    lens = MeetingLens(backend=MockBackend())
    summary = await lens.run(transcript, "meeting.txt")

    assert summary.title == "Mock Meeting"
    rendered = MarkdownFormatter(color=False).format(summary)
    assert "## ✅ Decisions" in rendered
