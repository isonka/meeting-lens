"""Tests for model validation and serialization."""

from meeting_lens.models import ActionItem, Decision, MeetingSummary, OpenQuestion, Sentiment


def test_meeting_summary_round_trip() -> None:
    summary = MeetingSummary(
        title="Weekly Sync",
        date="2024-03-15",
        participants=["Alice", "Bob", "Carol"],
        tldr="Team aligned on migration timeline and responsibilities.",
        decisions=[Decision(summary="Ship in Q2", made_by="Team")],
        action_items=[ActionItem(owner="Bob", task="Write runbook", due="Friday")],
        open_questions=[OpenQuestion(question="Who owns staging?", raised_by="Alice")],
        sentiment=Sentiment.mixed,
        sentiment_notes="Healthy debate on scope, positive alignment overall.",
    )

    payload = summary.model_dump(mode="json")
    restored = MeetingSummary.model_validate(payload)

    assert restored == summary
    assert restored.sentiment == Sentiment.mixed
