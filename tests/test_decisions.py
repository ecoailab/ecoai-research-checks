from pathlib import Path

import pytest
from pydantic import ValidationError

from check import EXAMPLES, load
from check_evidence import assess
from check_inputs import Budget, Classification, Groups, Relevance, Selection, Survivors, Timing


@pytest.mark.parametrize(
    ("feature", "label", "inclusive", "late"),
    [
        (-60, -31, False, "none"),
        (0, -30, True, "none"),
        (0, -31, False, "feature"),
        (-60, -30, False, "training_label"),
        (-60, -10, True, "training_label"),
        (-60, 15, True, "training_label"),
        (5, 8, True, "feature,training_label"),
    ],
)
def test_decision_uses_availability(
    *, feature: int, label: int, inclusive: bool, late: str
) -> None:
    timing = Timing(
        case="timing",
        feature_minutes=feature,
        fit_cutoff_minutes=-30,
        training_label_minutes=label,
        available_at_cutoff_allowed=inclusive,
    )
    report = assess(timing)
    assert report.metrics["late"] == late
    assert report.status == ("WITHIN_DECLARED_CUTOFFS" if late == "none" else "LATE_INPUT")


@pytest.mark.parametrize(
    ("excluded", "reference", "status", "bounds"),
    [
        (0, "0.6", "ALWAYS_ABOVE", "[9/10, 9/10]"),
        (10, "0.45", "STRICT_WIN_UNRESOLVED", "[9/20, 19/20]"),
        (10, "0.95", "NEVER_ABOVE", "[9/20, 19/20]"),
    ],
)
def test_original_cohort_includes_missing_sites(
    excluded: int, reference: str, status: str, bounds: str
) -> None:
    data = Survivors(
        case="survivors", successes=9, failures=1, excluded=excluded, reference=reference
    )
    report = assess(data)
    assert report.status == status
    assert report.metrics["eligible_rate"] == bounds
    assert report.metrics["retained_rate"] == "90.000000%"


@pytest.mark.parametrize(
    ("count", "valid", "status", "adjusted"),
    [
        (1, True, "REJECT_AT_5_PERCENT", "1/100"),
        (5, True, "REJECT_AT_5_PERCENT", "1/20"),
        (6, True, "NOT_REJECTED", "3/50"),
        (101, True, "NOT_REJECTED", "1"),
        (1, False, "WITHHELD", None),
    ],
)
def test_family_size_controls_rejection(
    *, count: int, valid: bool, status: str, adjusted: str | None
) -> None:
    data = Selection(case="selection", min_p="0.01", comparisons=count, valid_fixed_family=valid)
    report = assess(data)
    assert report.status == status
    assert report.metrics.get("bonferroni_p") == adjusted


@pytest.mark.parametrize(
    ("matrix", "accuracy", "balanced", "recalls", "status"),
    [
        ((0, 10, 990, 0), "99/100", "1/2", ("0", "1"), "ACCURACY_ABOVE_BALANCED"),
        ((4, 0, 1, 3), "5/8", "5/8", ("1", "1/4"), "ACCURACY_NOT_ABOVE"),
        ((1, 1, 0, 8), "1/10", "1/4", ("1/2", "0"), "ACCURACY_NOT_ABOVE"),
    ],
)
def test_rare_class_can_be_missed_despite_high_accuracy(
    matrix: tuple[int, int, int, int],
    accuracy: str,
    balanced: str,
    recalls: tuple[str, str],
    status: str,
) -> None:
    tp, fn, tn, fp = matrix
    report = assess(Classification(case="classification", tp=tp, fn=fn, tn=tn, fp=fp))
    assert report.status == status
    assert report.metrics["accuracy"] == accuracy
    assert report.metrics["balanced_accuracy"] == balanced
    assert (report.metrics["positive_recall"], report.metrics["negative_recall"]) == recalls


@pytest.mark.parametrize(
    ("size", "after_b", "gain", "status"),
    [
        (90, "0.6", "3/50", "GAIN_MASKS_LOSS"),
        (30, "0.6", "0", "GROUP_LOSS_WITHOUT_NET_GAIN"),
        (10, "0.9", "1/20", "NO_GROUP_DECLINE"),
    ],
)
def test_fixed_group_weights_and_strict_loss(
    size: int, after_b: str, gain: str, status: str
) -> None:
    data = Groups(
        case="groups",
        fixed_composition=True,
        size_a=size,
        size_b=10,
        before_a="0.7",
        after_a="0.8",
        before_b="0.9",
        after_b=after_b,
    )
    report = assess(data)
    assert report.status == status
    assert report.metrics["weighted_gain"] == gain


def test_loss_in_first_group_also_counts() -> None:
    data = Groups(
        case="groups",
        fixed_composition=True,
        size_a=10,
        size_b=90,
        before_a="0.9",
        after_a="0.6",
        before_b="0.7",
        after_b="0.8",
    )
    assert assess(data).status == "GAIN_MASKS_LOSS"


@pytest.mark.parametrize(
    ("steps", "ratio", "status"),
    [(0, "4", "UNEQUAL_STEPS"), (300, "1", "MATCHED_STEPS"), (700, "1/2", "UNEQUAL_STEPS")],
)
def test_count_tuning_on_both_sides(steps: int, ratio: str, status: str) -> None:
    data = Budget(
        case="budget",
        train_a=100,
        tune_a=300,
        train_b=100,
        tune_b=steps,
        score_a="0.84",
        score_b="0.81",
    )
    report = assess(data)
    assert report.status == status
    assert report.metrics["ratio_a_to_b"] == ratio
    assert report.metrics["steps_b"] == str(100 + steps)
    assert report.metrics["score_gap_a_minus_b"] == "3/100"


@pytest.mark.parametrize(
    ("low", "high", "valid", "positive", "status"),
    [
        (2, 8, True, "yes", "BELOW_MINIMUM"),
        (0, 20, True, "no", "MINIMUM_UNRESOLVED"),
        (20, 21, True, "yes", "MEETS_MINIMUM"),
        (-5, -1, True, "no", "BELOW_MINIMUM"),
        (20, 21, False, None, "WITHHELD"),
    ],
)
def test_positive_interval_is_not_a_practical_threshold(
    *, low: int, high: int, valid: bool, positive: str | None, status: str
) -> None:
    data = Relevance(
        case="relevance", lower_bp=low, upper_bp=high, minimum_bp=20, valid_95_interval=valid
    )
    report = assess(data)
    assert report.status == status
    assert report.metrics.get("strictly_positive_interval") == positive
    if valid:
        assert report.metrics["strictly_negative_interval"] == ("yes" if high < 0 else "no")


@pytest.mark.parametrize(
    ("example", "old", "invalid"),
    [
        ("004-timing", "-60", "false"),
        ("004-timing", "-30", "1"),
        ("005-survivors", "successes = 9\nfailures = 1", "successes = 0\nfailures = 0"),
        ("006-selection", "comparisons = 10", "comparisons = 0"),
        ("006-selection", '"0.012"', '"1.1"'),
        ("006-selection", '"0.012"', '"0.000"'),
        ("006-selection", '"0.012"', '"0"'),
        ("007-classification", "fn = 10", "fn = 0"),
        ("007-classification", "tn = 990", "tn = 0"),
        ("008-groups", "size_b = 10", "size_b = 0"),
        ("009-budget", "tune_b = 0", "tune_b = -1"),
        ("010-relevance", "lower_bp = 2", "lower_bp = 9"),
    ],
)
def test_invalid_evidence_rejected(tmp_path: Path, example: str, old: str, invalid: str) -> None:
    original = (EXAMPLES / f"{example}.toml").read_text(encoding="utf-8")
    path = tmp_path / "bad.toml"
    _ = path.write_text(original.replace(old, invalid), encoding="utf-8")
    with pytest.raises(ValidationError):
        _ = load(path)
