#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["pydantic==2.12.5", "typer==0.24.1", "click==8.3.2"]
# ///

# ─── How to run ───
# 1. Install uv (if not installed):
#      curl -LsSf https://astral.sh/uv/install.sh | sh
# 2. Run directly (no venv, no pip install needed):
#      uv run check.py [FILE.toml]
# 3. Or make executable and run:
#      chmod +x check.py && ./check.py
# ──────────────────

"""Local numerical claim checks. No data upload, model call or automatic approval."""

from __future__ import annotations

import json
import tomllib
from dataclasses import asdict
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Final, assert_never

import typer

from check_evidence import Report, assess
from check_inputs import PARSER, Case, Energy, Incomplete, Zero

__all__ = ["EXAMPLES", "Energy", "Incomplete", "Zero", "evaluate", "load", "main"]

EXAMPLES: Final = Path(__file__).resolve().parent / "examples"
SAMPLES: Final = (
    "001-energy.toml",
    "002-incomplete.toml",
    "003-zero.toml",
    "004-timing.toml",
    "005-survivors.toml",
    "006-selection.toml",
    "007-classification.toml",
    "008-groups.toml",
    "009-budget.toml",
    "010-relevance.toml",
)


class Format(StrEnum):
    """Supported output encodings."""

    TEXT = "text"
    JSON = "json"
    MARKDOWN = "markdown"


def load(path: Path) -> Case:
    """Read a single local UTF-8 case; TOML rejects duplicate keys."""
    return PARSER.validate_python(tomllib.loads(path.read_text(encoding="utf-8-sig")))


def evaluate(data: Case) -> str:
    """Return the selected check's evidence and interpretation limits."""
    return assess(data).text()


def render(reports: list[Report], output: Format) -> str:
    """Present the same evidence in all formats without exposing input paths."""
    match output:
        case Format.TEXT:
            return "\n\n".join(report.text() for report in reports)
        case Format.JSON:
            return json.dumps([asdict(report) for report in reports], indent=2)
        case Format.MARKDOWN:
            sections = ["# EcoAI Research Checks"]
            for report in reports:
                rows = [f"- `{key}`: `{val}`" for key, val in report.metrics.items()]
                sections.extend(
                    (
                        f"## {report.number} - `{report.status}`",
                        "\n".join(rows),
                        f"> {report.caution}",
                    )
                )
            return "\n\n".join(sections)
        case _:
            assert_never(output)


def main(
    path: Annotated[Path | None, typer.Argument()] = None,
    output: Annotated[Format, typer.Option("--format")] = Format.TEXT,
) -> None:
    """Run the ten examples, or supply one TOML input file."""
    files = [EXAMPLES / name for name in SAMPLES] if path is None else [path]
    try:
        inputs = [load(file) for file in files]
    except (OSError, ValueError, RecursionError) as error:
        typer.echo(
            f"Invalid input ({type(error).__name__}). Check file and fields against examples.",
            err=True,
        )
        raise typer.Exit(code=2) from error
    typer.echo(render([assess(data) for data in inputs], output))


if __name__ == "__main__":
    typer.run(main)
