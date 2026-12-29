# Release notes

## 0.2.0rc1 · Unreleased / 배포 후보

- Add seven synthetic cases (004–010): availability, survivor selection, multiple testing, imbalance, subgroup loss, tuning costs and practical importance.
- Run ten examples by default. Single-file invocation and 001–003 inputs remain supported. Text layout has changed; use `--format json` for integration or `--format markdown` for reading. Keep both Python modules next to `check.py`.
- Open `demo.html` locally for the interactive energy example. Expanded bilingual contribution guides, tests and optional AI routing.

기존 001~003 입력은 유지합니다. 전체 실행은 10개로 늘고 텍스트 배치가 바뀌었습니다. 기존 정식판 ZIP은 변경하지 않습니다.

## 0.1.0 · 2026-12-29

First release of EcoAI Research Checks. Run `uv run check.py` in the extracted folder.

- Compare total electricity and energy per good unit, including a reversal example.
- Bound the mean when some trial results are missing.
- Compute a conditional one-sided 95% upper bound after zero failures, or withhold it when assumptions are not met.

Includes three editable TOML files, an optional agent skill, Korean and English guides, and 25 regression tests. The checks do not certify safety or attribute changes to AI.

첫 공개판입니다. ZIP을 풀고 `check.py`가 있는 폴더에서 실행하세요. 예제의 숫자를 바꿔 결론이 달라지는 조건을 확인할 수 있습니다.
