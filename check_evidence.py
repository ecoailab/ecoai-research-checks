"""Numerical evidence for each check, independent of the output format."""

import math
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from typing import assert_never

from check_inputs import (
    Budget,
    Case,
    Classification,
    Energy,
    Groups,
    Incomplete,
    Relevance,
    Selection,
    Survivors,
    Timing,
    Zero,
)


@dataclass(frozen=True, slots=True)
class Report:
    """Display-ready values, including exact ratios where rounding changes a decision."""

    number: str
    status: str
    metrics: Mapping[str, str]
    caution: str

    def text(self) -> str:
        """Keep the original first-line case and decision convention."""
        fields = " | ".join(f"{key}={value}" for key, value in self.metrics.items())
        return f"{self.number} | {self.status} | {fields}\n  {self.caution}"


def energy(data: Energy) -> Report:
    """Compare signs before rounding."""
    total = Fraction(data.after_kwh, data.before_kwh) - 1
    before = Fraction(data.before_kwh, data.before_good_units)
    after = Fraction(data.after_kwh, data.after_good_units)
    intensity = after / before - 1
    direction = "OPPOSITE" if total * intensity < 0 else "ALIGNED"
    if total == 0 or intensity == 0:
        direction = "TIE_ON_AT_LEAST_ONE"
    return Report(
        "001",
        direction,
        {
            "total": f"{total:+.6%}",
            "per_good_unit": f"{intensity:+.6%}",
            "kWh/good unit": f"{before:.6g} -> {after:.6g}",
            "exact_changes": f"[{total}, {intensity}]",
        },
        "HOLD causal attribution. Match product mix, uptime and metering boundaries.",
    )


def _strict_win(low: Fraction, high: Fraction, reference: Fraction) -> str:
    if low > reference:
        return "ALWAYS_ABOVE"
    if high <= reference:
        return "NEVER_ABOVE"
    return "STRICT_WIN_UNRESOLVED"


def incomplete(data: Incomplete) -> Report:
    """Bound the equally weighted all-run mean."""
    count = len(data.completed)
    score_sum = sum(map(Fraction, data.completed), Fraction(0))
    total = count + data.missing
    low, high = score_sum / total, (score_sum + data.missing) / total
    return Report(
        "002",
        _strict_win(low, high, Fraction(data.reference)),
        {
            "completed": f"{count}/{total}",
            "reference": data.reference,
            "complete_only": f"{score_sum / count:.12g}",
            "failure_as_zero": f"{low:.12g}",
            "possible_mean": f"[{low:.12g}, {high:.12g}]",
            "exact": f"[{low}, {high}]",
        },
        "HOLD population superiority. Check stopping rules; these are not confidence limits.",
    )


def zero(data: Zero) -> Report:
    """Invert the probability of zero events only under the declared model."""
    metrics = {"observed": f"0/{data.trials}"}
    if not data.fixed_n_independent_common_rate:
        return Report("003", "WITHHELD", metrics, "Check fixed n, independence and common rate.")
    upper = -math.expm1(math.log(0.05) / data.trials)
    metrics["upper_95_one_sided"] = f"{upper:.12g}"
    return Report(
        "003",
        "CONDITIONAL",
        metrics,
        f"Upper limit: {100 * upper:.8g}%. Fixed n and i.i.d. assumed, not tested. Not zero risk.",
    )


def timing(data: Timing) -> Report:
    """Check availability, not overlap of historical timestamps."""
    latest = 0 if data.available_at_cutoff_allowed else -1
    late = [
        label
        for label, offset in (
            ("feature", data.feature_minutes),
            ("training_label", data.training_label_minutes - data.fit_cutoff_minutes),
        )
        if offset > latest
    ]
    return Report(
        "004",
        "LATE_INPUT" if late else "WITHIN_DECLARED_CUTOFFS",
        {
            "feature_min": str(data.feature_minutes),
            "training_label_min": str(data.training_label_minutes),
            "fit_cutoff_min": str(data.fit_cutoff_minutes),
            "ties_allowed": str(data.available_at_cutoff_allowed),
            "late": ",".join(late) or "none",
        },
        "Check as-of joins, fit completion and revisions. Shared past alone is not leakage.",
    )


def survivors(data: Survivors) -> Report:
    """Bound the success rate across all eligible units, including exclusions."""
    retained = data.successes + data.failures
    total = retained + data.excluded
    low = Fraction(data.successes, total)
    high = Fraction(data.successes + data.excluded, total)
    return Report(
        "005",
        _strict_win(low, high, Fraction(data.reference)),
        {
            "retained": f"{retained}/{total}",
            "retained_rate": f"{Fraction(data.successes, retained):.6%}",
            "eligible_rate": f"[{low}, {high}]",
            "reference": data.reference,
        },
        "This cohort only, not confidence limits. Exclusion alone does not prove bias.",
    )


def selection(data: Selection) -> Report:
    """Use Bonferroni for the smallest raw p-value in a fixed, valid family."""
    metrics = {"min_p": data.min_p, "comparisons": str(data.comparisons)}
    if not data.valid_fixed_family:
        return Report("006", "WITHHELD", metrics, "Verify the full family and raw p-values.")
    adjusted = min(Fraction(1), Fraction(data.min_p) * data.comparisons)
    metrics["bonferroni_p"] = str(adjusted)
    return Report(
        "006",
        "REJECT_AT_5_PERCENT" if adjusted <= Fraction(1, 20) else "NOT_REJECTED",
        metrics,
        "Only the selected test. No correction for inflated effect size or data reuse.",
    )


def classification(data: Classification) -> Report:
    """Show class-specific recall alongside the unbalanced aggregate."""
    positive, negative = data.tp + data.fn, data.tn + data.fp
    recall, specificity = Fraction(data.tp, positive), Fraction(data.tn, negative)
    accuracy = Fraction(data.tp + data.tn, positive + negative)
    balanced = (recall + specificity) / 2
    return Report(
        "007",
        "ACCURACY_ABOVE_BALANCED" if accuracy > balanced else "ACCURACY_NOT_ABOVE",
        {
            "accuracy": str(accuracy),
            "balanced_accuracy": str(balanced),
            "positive_recall": str(recall),
            "negative_recall": str(specificity),
            "positives": f"{positive}/{positive + negative}",
        },
        "Check class costs and prevalence. Neither average certifies deployment utility.",
    )


def groups(data: Groups) -> Report:
    """Compare changes using fixed group weights."""
    if not data.fixed_composition:
        return Report("008", "WITHHELD", {}, "Establish comparable groups and weights first.")
    a = Fraction(data.after_a) - Fraction(data.before_a)
    b = Fraction(data.after_b) - Fraction(data.before_b)
    gain = (data.size_a * a + data.size_b * b) / (data.size_a + data.size_b)
    status = "NO_GROUP_DECLINE"
    if min(a, b) < 0:
        status = "GAIN_MASKS_LOSS" if gain > 0 else "GROUP_LOSS_WITHOUT_NET_GAIN"
    return Report(
        "008",
        status,
        {"weighted_gain": str(gain), "gain_a": str(a), "gain_b": str(b)},
        "Require fixed composition. Group means do not identify individual effects.",
    )


def budget(data: Budget) -> Report:
    """Compare total steps, including tuning, without normalizing scores by cost."""
    a, b = data.train_a + data.tune_a, data.train_b + data.tune_b
    return Report(
        "009",
        "MATCHED_STEPS" if a == b else "UNEQUAL_STEPS",
        {
            "steps_a": str(a),
            "steps_b": str(b),
            "ratio_a_to_b": str(Fraction(a, b)),
            "score_gap_a_minus_b": str(Fraction(data.score_a) - Fraction(data.score_b)),
        },
        "Step parity is not time or hardware parity. Do not infer equal-cost performance.",
    )


def relevance(data: Relevance) -> Report:
    """Distinguish evidence of a positive effect from a prespecified meaningful gain."""
    metrics = {
        "interval_bp": f"[{data.lower_bp}, {data.upper_bp}]",
        "minimum_bp": str(data.minimum_bp),
    }
    if not data.valid_95_interval:
        return Report("010", "WITHHELD", metrics, "Check the interval and selection procedure.")
    metrics["strictly_positive_interval"] = "yes" if data.lower_bp > 0 else "no"
    metrics["strictly_negative_interval"] = "yes" if data.upper_bp < 0 else "no"
    status = "MINIMUM_UNRESOLVED"
    if data.lower_bp >= data.minimum_bp:
        status = "MEETS_MINIMUM"
    elif data.upper_bp < data.minimum_bp:
        status = "BELOW_MINIMUM"
    return Report(
        "010",
        status,
        metrics,
        "Conditional on a valid two-sided 95% interval and a prespecified benefit threshold.",
    )


def _comparison(data: Energy | Incomplete | Survivors | Groups | Budget) -> Report:
    """Compare operational quantities, cohorts or scores."""
    match data:
        case Energy():
            return energy(data)
        case Incomplete():
            return incomplete(data)
        case Survivors():
            return survivors(data)
        case Groups():
            return groups(data)
        case Budget():
            return budget(data)
        case _:
            assert_never(data)


def assess(data: Case) -> Report:
    """Route by validated input model."""
    match data:
        case Energy() | Incomplete() | Survivors() | Groups() | Budget():
            return _comparison(data)
        case Zero():
            return zero(data)
        case Timing():
            return timing(data)
        case Selection():
            return selection(data)
        case Classification():
            return classification(data)
        case Relevance():
            return relevance(data)
        case _:
            assert_never(data)
