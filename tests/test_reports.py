from pathlib import Path

import pytest
import typer
from pydantic import TypeAdapter
from typer.testing import CliRunner

from check import EXAMPLES, Format, load, main, render
from check_evidence import Report, assess

app = typer.Typer()
_ = app.command()(main)


def test_default_json_runs_only_the_ten_published_examples() -> None:
    result = CliRunner().invoke(app, ["--format", "json"])
    assert result.exit_code == 0, result.exception
    rows = TypeAdapter(list[Report]).validate_json(result.stdout)
    assert [row.number for row in rows] == [f"{index:03}" for index in range(1, 11)]


def test_markdown_includes_only_requested_case_and_ratio() -> None:
    path = EXAMPLES / "009-budget.toml"
    result = CliRunner().invoke(app, [str(path), "--format", "markdown"])
    assert result.exit_code == 0, result.exception
    assert result.stdout.count("\n## ") == 1
    assert "## 009" in result.stdout
    assert "`UNEQUAL_STEPS`" in result.stdout
    assert "`ratio_a_to_b`: `4`" in result.stdout
    assert "> " in result.stdout


@pytest.mark.parametrize(
    ("example", "absent"),
    [
        ("003-zero", "upper_95_one_sided"),
        ("006-selection", "bonferroni_p"),
        ("008-groups", "weighted_gain"),
        ("010-relevance", "strictly_positive_interval"),
    ],
)
def test_reports_keep_withheld_distinct_from_zero(
    tmp_path: Path, example: str, absent: str
) -> None:
    path = tmp_path / "private-name.toml"
    original = (EXAMPLES / f"{example}.toml").read_text(encoding="utf-8")
    _ = path.write_text(original.replace("true", "false"), encoding="utf-8")
    result = CliRunner().invoke(app, ["--format", "json", str(path)])
    assert result.exit_code == 0, result.exception
    (row,) = TypeAdapter(list[Report]).validate_json(result.stdout)
    assert row.status == "WITHHELD"
    assert absent not in row.metrics
    assert path.name not in result.stdout
    for encoding in (Format.TEXT, Format.MARKDOWN):
        report = render([assess(load(path))], encoding)
        assert row.status in report
        assert row.caution in report
        assert absent not in report


def test_energy_exact_changes_are_total_then_intensity() -> None:
    row = assess(load(EXAMPLES / "001-energy.toml"))
    assert row.metrics["exact_changes"] == "[-1/10, 1/17]"


@pytest.mark.parametrize("encoding", ["text", "json", "markdown"])
def test_bad_input_has_no_partial_output_or_private_fields(tmp_path: Path, encoding: str) -> None:
    path = tmp_path / "private-name.toml"
    _ = path.write_text('case = "timing"\nprivate_field = "SECRET_MARKER"', encoding="utf-8")
    result = CliRunner().invoke(app, ["--format", encoding, str(path)])
    assert result.exit_code == 2
    assert result.stdout == ""
    assert "ValidationError" in result.stderr
    assert all(
        value not in result.stderr for value in (path.name, "private_field", "SECRET_MARKER")
    )
