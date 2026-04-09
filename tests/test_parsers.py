"""Tests for transcript parsers."""

from pathlib import Path

from meeting_lens.parser.plain import PlainTextParser
from meeting_lens.parser.srt import SRTParser
from meeting_lens.parser.vtt import VTTParser


def _fixture_text(name: str) -> str:
    fixture = Path(__file__).parent / "fixtures" / name
    return fixture.read_text(encoding="utf-8")


def test_plain_parser_extracts_speakers_and_text() -> None:
    parser = PlainTextParser()
    utterances = parser.parse(_fixture_text("sample.txt"))

    assert len(utterances) == 4
    assert utterances[0].speaker == "Alice"
    assert utterances[0].text == "Thanks everyone for joining."
    assert utterances[3].speaker is None


def test_vtt_parser_extracts_timestamp_and_speaker() -> None:
    parser = VTTParser()
    utterances = parser.parse(_fixture_text("sample.vtt"))

    assert len(utterances) == 3
    assert utterances[0].start == "00:00:01.000"
    assert utterances[0].speaker == "Alice"
    assert utterances[2].speaker is None
    assert "risks" in utterances[2].text.lower()


def test_srt_parser_extracts_timestamp_and_speaker() -> None:
    parser = SRTParser()
    utterances = parser.parse(_fixture_text("sample.srt"))

    assert len(utterances) == 3
    assert utterances[0].start == "00:00:01,000"
    assert utterances[0].speaker == "Alice"
    assert utterances[1].speaker == "Bob"
    assert utterances[2].speaker is None
