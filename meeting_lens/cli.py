"""CLI entry point for meeting-lens."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import click

from meeting_lens.backends.anthropic_backend import AnthropicBackend
from meeting_lens.backends.openai_backend import OpenAIBackend
from meeting_lens.formatters.json_formatter import JSONFormatter
from meeting_lens.formatters.markdown import MarkdownFormatter
from meeting_lens.lens import MeetingLens
from meeting_lens.models import BackendError, FormatError, MeetingLensError, ParseError


def _build_backend(name: str, model: str | None):
    if name == "openai":
        return OpenAIBackend(model=model)
    if name == "anthropic":
        return AnthropicBackend(model=model)
    raise BackendError(f"Unsupported backend '{name}'. Use: openai or anthropic.")


def _build_formatter(name: str, no_color: bool):
    if name == "markdown":
        return MarkdownFormatter(color=not no_color)
    if name == "json":
        return JSONFormatter()
    raise FormatError(f"Unsupported output format '{name}'. Use: markdown or json.")


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("transcript_path", type=click.Path(path_type=Path), required=True)
@click.option("--backend", "backend_name", type=click.Choice(["openai", "anthropic"]), default="openai")
@click.option("--format", "output_format", type=click.Choice(["markdown", "json"]), default="markdown")
@click.option("--out", "output_path", type=click.Path(path_type=Path), default=None)
@click.option("--model", type=str, default=None, help="Override backend model name.")
@click.option("--no-color", is_flag=True, default=False, help="Disable ANSI color in markdown output.")
def main(
    transcript_path: Path,
    backend_name: str,
    output_format: str,
    output_path: Path | None,
    model: str | None,
    no_color: bool,
) -> None:
    """Generate a structured meeting summary from transcript text, VTT, or SRT input."""
    try:
        content = _read_input(transcript_path)
        backend = _build_backend(backend_name, model)
        lens = MeetingLens(backend=backend)
        summary = asyncio.run(lens.run(content, str(transcript_path)))
        formatter = _build_formatter(output_format, no_color)
        rendered = formatter.format(summary)
        if output_path:
            output_path.write_text(rendered, encoding="utf-8")
        else:
            click.echo(rendered)
    except MeetingLensError as exc:
        click.echo(f"Error: {exc}", err=True)
        raise SystemExit(1) from exc
    except FileNotFoundError as exc:
        click.echo(f"Error: File not found: {exc.filename}", err=True)
        raise SystemExit(1) from exc
    except IsADirectoryError as exc:
        click.echo(f"Error: Expected a file path, got directory: {exc.filename}", err=True)
        raise SystemExit(1) from exc
    except json.JSONDecodeError as exc:
        click.echo(f"Error: Backend returned invalid JSON: {exc}", err=True)
        raise SystemExit(1) from exc
    except Exception as exc:
        click.echo(f"Error: Unexpected failure: {exc}", err=True)
        raise SystemExit(1) from exc


def _read_input(path: Path) -> str:
    """Read transcript from a file path or stdin when '-' is provided."""
    if str(path) == "-":
        return click.get_text_stream("stdin").read()
    return path.read_text(encoding="utf-8")
