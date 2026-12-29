#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["pydantic==2.12.5", "typer==0.24.1"]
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

import math
import tomllib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, ClassVar, Final, Literal, assert_never

import typer
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError

type Count = Annotated[int, Field(ge=1, le=10**12)]
type Score = Annotated[str, Field(pattern=r"^(0(\.[0-9]{1,12})?|1(\.0{1,12})?)$")]


class Inputs(BaseModel):
    """Reject unknown fields and coercions such as true for a count."""

    model_config: ClassVar[ConfigDict] = ConfigDict(
        strict=True, extra="forbid", frozen=True, hide_input_in_errors=True
    )


class Energy(Inputs):
    """Integer kWh and good units at the same metering boundary."""

    case: Literal["energy"]
    before_kwh: Count
    after_kwh: Annotated[int, Field(ge=0, le=10**12)]
    before_good_units: Count
    after_good_units: Count


class Incomplete(Inputs):
    """One or more observed scores and the count of missing final scores."""

    case: Literal["incomplete"]
    completed: Annotated[tuple[Score, ...], Field(strict=False, min_length=1, max_length=10000)]
    missing: Annotated[int, Field(ge=0, le=10**12)]
    reference: Score


class Zero(Inputs):
    """Zero events in a fixed number of Bernoulli trials."""

    case: Literal["zero"]
    events: Annotated[int, Field(ge=0, le=0)]
    trials: Count
    fixed_n_independent_common_rate: bool


type Case = Annotated[Energy | Incomplete | Zero, Field(discriminator="case")]
PARSER: Final = TypeAdapter[Case](Case)
EXAMPLES: Final = Path(__file__).resolve().parent / "examples"


def load(path: Path) -> Case:
    """Read a single local UTF-8 case; TOML rejects duplicate keys."""
    return PARSER.validate_python(tomllib.loads(path.read_text(encoding="utf-8-sig")))


def energy(data: Energy) -> str:
    """Compare total and intensity changes before rounding, without inferring a cause."""
    total = Fraction(data.after_kwh, data.before_kwh) - 1
    before = Fraction(data.before_kwh, data.before_good_units)
    after = Fraction(data.after_kwh, data.after_good_units)
    intensity = after / before - 1
    direction = "OPPOSITE" if total * intensity < 0 else "ALIGNED"
    if total == 0 or intensity == 0:
        direction = "TIE_ON_AT_LEAST_ONE"
    return (
        f"001 | {direction} | total={total:+.6%} | per_good_unit={intensity:+.6%}\n"
        f"  kWh/good unit: {before:.6g} -> {after:.6g}\n"
        "  HOLD causal attribution. Match product mix, uptime and metering boundaries."
    )


def incomplete(data: Incomplete) -> str:
    """Bound the all-run mean with exact arithmetic on the supplied decimals."""
    count = len(data.completed)
    score_sum = sum(map(Fraction, data.completed), Fraction(0))
    total = count + data.missing
    low = score_sum / total
    high = (score_sum + data.missing) / total
    reference = Fraction(data.reference)
    relation = "STRICT_WIN_UNRESOLVED"
    if low > reference:
        relation = "ALWAYS_ABOVE"
    elif high <= reference:
        relation = "NEVER_ABOVE"
    return (
        f"002 | {relation} | completed={count}/{total} | reference={reference:.12g}\n"
        f"  complete_only={score_sum / count:.12g} | failure_as_zero={low:.12g}\n"
        f"  possible_mean=[{low:.12g}, {high:.12g}] | exact=[{low}, {high}]\n"
        "  HOLD superiority. Check stopping rules; these are bounds, not confidence limits."
    )


def zero(data: Zero) -> str:
    """Invert the probability of zero events for the one-sided 95% upper limit."""
    if not data.fixed_n_independent_common_rate:
        return (
            f"003 | WITHHELD | observed=0/{data.trials}\n"
            "  Check fixed sample size, independence and common event probability first."
        )
    upper = -math.expm1(math.log(0.05) / data.trials)
    return (
        f"003 | CONDITIONAL | observed=0/{data.trials} | upper_95_one_sided={upper:.12g}\n"
        f"  Upper limit: {100 * upper:.8g}% under fixed n and independent common-rate trials.\n"
        "  HOLD zero-risk claims. The assumptions are supplied, not tested."
    )


def evaluate(data: Case) -> str:
    """Return the selected check's evidence and interpretation limits."""
    match data:
        case Energy():
            return energy(data)
        case Incomplete():
            return incomplete(data)
        case Zero():
            return zero(data)
        case _:
            assert_never(data)


def main(path: Annotated[Path | None, typer.Argument()] = None) -> None:
    """Run all three examples, or supply one TOML input file."""
    files = (
        [EXAMPLES / name for name in ("001-energy.toml", "002-incomplete.toml", "003-zero.toml")]
        if path is None
        else [path]
    )
    try:
        reports = [evaluate(load(file)) for file in files]
    except (OSError, UnicodeError, tomllib.TOMLDecodeError, ValidationError) as error:
        typer.echo(
            f"Invalid input ({type(error).__name__}). Check file and fields against examples.",
            err=True,
        )
        raise typer.Exit(code=2) from error
    typer.echo("\n\n".join(reports))


if __name__ == "__main__":
    typer.run(main)
