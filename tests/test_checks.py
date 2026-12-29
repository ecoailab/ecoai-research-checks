from pathlib import Path

import pytest
import typer
from pydantic import ValidationError

from check import EXAMPLES, Energy, Incomplete, Zero, evaluate, load, main


@pytest.mark.parametrize(
    ("units", "expected"),
    [(850, "OPPOSITE"), (900, "TIE_ON_AT_LEAST_ONE"), (1000, "ALIGNED")],
)
def test_intensity_direction_depends_on_good_units(units: int, expected: str) -> None:
    data = Energy(
        case="energy",
        before_kwh=10000,
        after_kwh=9000,
        before_good_units=1000,
        after_good_units=units,
    )
    result = evaluate(data)
    assert result.split(" | ")[1] == expected


def test_energy_uses_relative_change_not_percentage_points() -> None:
    report = evaluate(load(EXAMPLES / "001-energy.toml"))
    assert "total=-10.000000% | per_good_unit=+5.882353%" in report


def test_incomplete_uses_all_planned_runs_in_both_bounds() -> None:
    report = evaluate(load(EXAMPLES / "002-incomplete.toml"))
    assert "exact=[871/3000, 957/1000]" in report
    assert "STRICT_WIN_UNRESOLVED" in report


@pytest.mark.parametrize(
    ("reference", "expected"),
    [
        ("0.249999999999", "ALWAYS_ABOVE"),
        ("0.25", "STRICT_WIN_UNRESOLVED"),
        ("0.75", "NEVER_ABOVE"),
    ],
)
def test_strict_win_at_each_endpoint(reference: str, expected: str) -> None:
    data = Incomplete(case="incomplete", completed=("0.5",), missing=1, reference=reference)
    assert evaluate(data).split(" | ")[1] == expected


def test_complete_tie_is_not_superiority() -> None:
    data = Incomplete(case="incomplete", completed=("0.1", "0.2"), missing=0, reference="0.15")
    assert "NEVER_ABOVE" in evaluate(data)


def test_run_sieve_zero_event_reference() -> None:
    report = evaluate(load(EXAMPLES / "003-zero.toml"))
    upper = float(report.split("upper_95_one_sided=")[1].splitlines()[0])
    assert abs(upper - 0.10883035576078483) < 1e-12


def test_large_trial_count_does_not_round_limit_to_zero() -> None:
    data = Zero(case="zero", events=0, trials=10**12, fixed_n_independent_common_rate=True)
    limit = float(evaluate(data).split("upper_95_one_sided=")[1].splitlines()[0])
    assert 2.99573e-12 < limit < 2.99574e-12


def test_unknown_independence_withholds_limit() -> None:
    data = Zero(case="zero", events=0, trials=26, fixed_n_independent_common_rate=False)
    report = evaluate(data)
    assert "WITHHELD" in report
    assert "upper_95" not in report


@pytest.mark.parametrize(
    ("example", "old", "invalid"),
    [
        ("001-energy", "10000", "0"),
        ("001-energy", "850", "0"),
        ("001-energy", "9000", "-1"),
        ("002-incomplete", '["0.871"]', "[]"),
        ("002-incomplete", '"0.871"', '"1.001"'),
        ("002-incomplete", '"0.301"', '"NaN"'),
        ("002-incomplete", "missing = 2", "missing = -1"),
        ("003-zero", "events = 0", "events = 1"),
        ("003-zero", "events = 0", "events = false"),
        ("003-zero", "trials = 26", "trials = 0"),
        ("003-zero", "trials = 26", "trials = 26\nextra = 1"),
    ],
)
def test_rejects_unusable_data(tmp_path: Path, example: str, old: str, invalid: str) -> None:
    original = (EXAMPLES / f"{example}.toml").read_text(encoding="utf-8")
    path = tmp_path / "case.toml"
    _ = path.write_text(original.replace(old, invalid), encoding="utf-8")
    with pytest.raises(ValidationError):
        _ = load(path)


def test_duplicate_keys_fail_without_a_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "duplicate.toml"
    _ = path.write_text('case = "zero"\ncase = "energy"', encoding="utf-8")
    with pytest.raises(typer.Exit) as failure:
        main(path)
    assert failure.value.exit_code == 2
    assert capsys.readouterr().out == ""


def test_missing_case_never_echoes_private_values(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "private.toml"
    _ = path.write_text('note = "PRIVATE_MARKER"', encoding="utf-8")
    with pytest.raises(typer.Exit) as failure:
        main(path)
    captured = capsys.readouterr()
    assert failure.value.exit_code == 2
    assert captured.err
    assert "PRIVATE_MARKER" not in captured.err
    assert captured.out == ""
