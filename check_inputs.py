"""Validated inputs shared by the CLI and numerical checks."""

from typing import Annotated, ClassVar, Final, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

type Count = Annotated[int, Field(ge=1, le=10**12)]
type Nonnegative = Annotated[int, Field(ge=0, le=10**12)]
type Signed = Annotated[int, Field(ge=-(10**12), le=10**12)]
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
    after_kwh: Nonnegative
    before_good_units: Count
    after_good_units: Count


class Incomplete(Inputs):
    """One or more observed scores and the count of missing final scores."""

    case: Literal["incomplete"]
    completed: Annotated[tuple[Score, ...], Field(strict=False, min_length=1, max_length=10000)]
    missing: Nonnegative
    reference: Score


class Zero(Inputs):
    """Zero events in a fixed number of Bernoulli trials."""

    case: Literal["zero"]
    events: Annotated[int, Field(ge=0, le=0)]
    trials: Count
    fixed_n_independent_common_rate: bool


class Timing(Inputs):
    """Latest actual availability offsets relative to the prediction cutoff."""

    case: Literal["timing"]
    feature_minutes: Signed
    training_label_minutes: Signed
    fit_cutoff_minutes: Annotated[int, Field(ge=-(10**12), le=0)]
    available_at_cutoff_allowed: bool


class Survivors(Inputs):
    """Disjoint counts from a fixed eligible cohort with binary outcomes."""

    case: Literal["survivors"]
    successes: Nonnegative
    failures: Nonnegative
    excluded: Nonnegative
    reference: Score

    @model_validator(mode="after")
    def observed(self) -> Self:
        """Require at least one known outcome for the retained rate."""
        if self.successes + self.failures == 0:
            msg = "No observed outcomes"
            raise ValueError(msg)
        return self


class Selection(Inputs):
    """Smallest individual p-value among a family of comparisons."""

    case: Literal["selection"]
    min_p: Score
    comparisons: Count
    valid_fixed_family: bool

    @model_validator(mode="after")
    def positive_p(self) -> Self:
        """Do not treat a displayed or underflowed zero as an exact p-value."""
        if not self.min_p.strip("0."):
            msg = "A positive unrounded p-value is required"
            raise ValueError(msg)
        return self


class Classification(Inputs):
    """Binary confusion matrix with both true classes represented."""

    case: Literal["classification"]
    tp: Nonnegative
    fn: Nonnegative
    tn: Nonnegative
    fp: Nonnegative

    @model_validator(mode="after")
    def both_classes(self) -> Self:
        """Require both denominators to compute balanced accuracy."""
        if self.tp + self.fn == 0 or self.tn + self.fp == 0:
            msg = "Both true classes must occur"
            raise ValueError(msg)
        return self


class Groups(Inputs):
    """Two fixed groups with higher-is-better mean scores."""

    case: Literal["groups"]
    fixed_composition: bool
    size_a: Count
    size_b: Count
    before_a: Score
    after_a: Score
    before_b: Score
    after_b: Score


class Budget(Inputs):
    """Training and tuning steps on a common accounting basis."""

    case: Literal["budget"]
    train_a: Count
    tune_a: Nonnegative
    train_b: Count
    tune_b: Nonnegative
    score_a: Score
    score_b: Score


class Relevance(Inputs):
    """Supplied two-sided interval and minimum meaningful gain in basis points."""

    case: Literal["relevance"]
    lower_bp: Signed
    upper_bp: Signed
    minimum_bp: Count
    valid_95_interval: bool

    @model_validator(mode="after")
    def ordered(self) -> Self:
        """Reject reversed endpoints, never silently sort them."""
        if self.lower_bp > self.upper_bp:
            msg = "Reversed confidence interval"
            raise ValueError(msg)
        return self


type Case = Annotated[
    Energy
    | Incomplete
    | Zero
    | Timing
    | Survivors
    | Selection
    | Classification
    | Groups
    | Budget
    | Relevance,
    Field(discriminator="case"),
]
PARSER: Final = TypeAdapter[Case](Case)
