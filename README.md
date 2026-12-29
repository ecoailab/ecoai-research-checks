# EcoAI Research Checks

**Electricity fell 10%. Why did energy per good unit rise 5.88%?**

The line produced 850 good units instead of 1,000. Change that one input to 900 and the apparent efficiency loss disappears. None of these comparisons tells us what caused the change.

[Download v0.1.0](https://github.com/ecoailab/ecoai-research-checks/releases/download/v0.1.0/ecoai-research-checks-0.1.0.zip) · [한국어로 시작하기](README.ko.md) · [Methods & sources](METHODS.md) · [Agent skill](SKILL.md) · [Student guide](CONTRIBUTING.md)

Three small, editable checks from **EcoAI Lab, Hanbat National University**. Run locally without an AI account. No production records are included.

## Try it

Download and unzip the release. In the `ecoai-research-checks` folder, with Python 3.13+ and [uv](https://docs.astral.sh/uv/getting-started/installation/):

```console
uv run check.py
```

The first run may download dependencies. With the dependencies from [pyproject.toml](pyproject.toml) already installed, `python check.py` works offline. The checker does not upload files.

| Question | What the example shows | Edit the input |
|---|---|---|
| Did efficiency improve? | Total −10%; per good unit +5.88%. Check output and product mix. | [001 · Energy](examples/001-energy.toml) |
| Did the better-looking method win? | One completed score of 0.871; the possible three-run mean spans 0.2903–0.957, crossing 0.301. | [002 · Missing outcomes](examples/002-incomplete.toml) |
| Do 26 trials with no failure prove zero risk? | No. With fixed sample size and independent common-rate trials, the one-sided 95% upper limit is about 10.88%. | [003 · Zero events](examples/003-zero.toml) |

```console
uv run check.py examples/001-energy.toml
uv run check.py examples/002-incomplete.toml
uv run check.py examples/003-zero.toml
```

Exit 0 means the check ran, **not** that a claim passed. Invalid input returns 2. `WITHHELD` is an intentional refusal to compute a bound. Assumptions are supplied, not verified. For AI-assisted use, keep [SKILL.md](SKILL.md), the script and the examples together. The skill is optional.

## Work with us

**Students:** [change one input](CONTRIBUTING.md) or propose a counterexample using the [case template](CASE_TEMPLATE.md).

**Industry:** considering a rollout to a second production line? [Contact EcoAI Lab](mailto:sangkeum@hanbat.ac.kr?subject=EcoAI%20Research%20Checks%20%7C%20Pilot) with the equipment type, claim and decision date only. Do not attach operational data. This is a research prototype, not a certification or guarantee.

## Contribute

Found a counterexample? [Open an issue](https://github.com/ecoailab/ecoai-research-checks/issues/new) with synthetic inputs, expected result and the version you ran. No private logs or unpublished research, please. See the [release notes](CHANGELOG.md) and [MIT license](LICENSE).
