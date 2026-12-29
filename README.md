# EcoAI Research Checks

**Electricity fell 10%. Why did energy per good unit rise 5.88%?**

The line produced 850 good units instead of 1,000. Change that one input to 900 and the apparent efficiency loss disappears. None of these comparisons tells us what caused the change.

[한국어로 시작하기](README.ko.md) · [Download main (ZIP)](https://github.com/ecoailab/ecoai-research-checks/archive/refs/heads/main.zip) · [Methods & sources](METHODS.md) · [Agent skill](SKILL.md) · [First contribution](CONTRIBUTING.md)

**Ten editable checks** from EcoAI Lab, Hanbat National University. No AI account or production records needed. This is the **0.2.0 release candidate** on `main`. The [stable v0.1.0 ZIP](https://github.com/ecoailab/ecoai-research-checks/releases/download/v0.1.0/ecoai-research-checks-0.1.0.zip) contains only 001–003, without the demo or report options.

## Try it

**No installation:** unzip `main` and open [demo.html](demo.html) locally. Move production from 850 to 900 to 1,000. Electricity use stays fixed at 9,000 kWh; watch the sign of the per-unit change.

**All ten checks:** in the extracted folder containing `check.py`, with Python 3.13+ and [uv](https://docs.astral.sh/uv/getting-started/installation/):

```console
uv run check.py
```

The first run may download dependencies. With the dependencies from [pyproject.toml](pyproject.toml) already installed, `python check.py` works offline. The checker does not upload files.

| Question | What the example shows | Edit the input |
|---|---|---|
| Did efficiency improve? | Total −10%; per good unit +5.88%. Check output and product mix. | [001 · Energy](examples/001-energy.toml) |
| Did the better-looking method win? | One completed score of 0.871; the possible three-run mean spans 0.2903–0.957, crossing 0.301. | [002 · Missing outcomes](examples/002-incomplete.toml) |
| Do 26 trials with no failure prove zero risk? | No. With fixed sample size and independent common-rate trials, the one-sided 95% upper limit is about 10.88%. | [003 · Zero events](examples/003-zero.toml) |
| Was the label known at forecast time? | The feature was available 60 min before, the training label 15 min too late. | [004 · Timing](examples/004-timing.toml) |
| Did 90% of eligible sites succeed? | 9/10 retained; the full 20 could be anywhere from 45% to 95%. | [005 · Survivors](examples/005-survivors.toml) |
| Was the smallest p-value convincing? | 0.012 across ten tests becomes 0.12 with Bonferroni adjustment. | [006 · Selection](examples/006-selection.toml) |
| Is 99% accuracy useful? | Zero positive recall; balanced accuracy is 50%. | [007 · Classification](examples/007-classification.toml) |
| Did both groups gain? | Overall +0.06, group B −0.30. | [008 · Groups](examples/008-groups.toml) |
| Did training cost the same? | Equal final runs, four times as many steps for A after tuning. | [009 · Budget](examples/009-budget.toml) |
| Is the gain large enough? | A positive 95% interval of 2–8 basis points misses a minimum of 20. | [010 · Relevance](examples/010-relevance.toml) |

## Run one check or generate a report

```console
uv run check.py examples/001-energy.toml
uv run check.py --format json examples/007-classification.toml
uv run check.py --format markdown
```

Copy an input to `trial.toml` and run `uv run check.py trial.toml`. No path runs the ten bundled examples, not your own files. JSON is an array even for one case: `number`, `status`, `metrics` (display strings, including exact fractions), `caution`. Keep reports private if the numbers are sensitive.

Exit 0 means the check ran, **not** that a claim passed. Invalid input returns 2. `WITHHELD` means a required assumption was not supplied as true. Assumptions are not verified. Keep the whole folder together, including `check_inputs.py` and `check_evidence.py`. The AI skill is optional.

## Work with us

**Students:** [change one input](CONTRIBUTING.md) or propose a counterexample using the [case template](CASE_TEMPLATE.md).

**Related research:** [RunSieve](https://github.com/ecoailab/runsieve) for rounded and incomplete RL reports · [building IoT ledger](https://github.com/ecoailab/gk2a-building-iot-ledger) for a time-series research example · [quantum battery control](https://github.com/ecoailab/quantum-battery-risk-control) for a control benchmark. These are separate projects, not reproduced by running these checks.

**Industry:** considering a rollout to a second production line? [Contact EcoAI Lab](mailto:sangkeum@hanbat.ac.kr?subject=EcoAI%20Research%20Checks%20%7C%20Pilot) with the equipment type, claim and decision date only. Do not attach operational data. This is a research prototype, not a certification or guarantee.

## Contribute

Found a counterexample? [Open an issue](https://github.com/ecoailab/ecoai-research-checks/issues/new) with synthetic inputs, expected result and the version you ran. No private logs or unpublished research, please. See the [release notes](CHANGELOG.md) and [MIT license](LICENSE).
