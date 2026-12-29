# 학생 첫 기여 안내 · Your first contribution

**Start with a prediction, not a patch.** Copy one example to `trial.toml` in the project root. Change just one field, write down what should change, then run `uv run check.py trial.toml`. Use your own account only if you choose to contribute publicly. Never share your practice file or private inputs.

| First task · 실습 | Edit only · 수정할 값 | Expected result · 예상 결과 |
|---|---|---|
| [001](examples/001-energy.toml) | `after_good_units = 900` | Same kWh per good unit · 양품당 동일 |
| [002](examples/002-incomplete.toml) | `missing = 0` | 0.871 > 0.301 on this hypothetical single run · 가상 단일 시행에서만 기준 초과 |
| [003](examples/003-zero.toml) | `fixed_n_independent_common_rate = false` | `WITHHELD`, no upper bound · 상한 보류 |

Explain why the first change does not identify the cause, the second does not recover missing results, or the third does not imply zero risk. These are counterfactuals, not new observations.

첫 과제는 새 코드를 쓰는 일이 아니라 **어떤 입력에서 기존 결론이 바뀌는지** 찾아 설명하는 일입니다. 개인 계정으로 참여하고 공개 기여 여부와 이름 표기는 본인이 선택합니다.

## 첫 5분: 결론 바꿔 보기

1. [001 예제](examples/001-energy.toml)를 `trial.toml`로 복사합니다. 원본은 수정하지 않습니다.
2. `after_good_units`만 850에서 1,000으로 바꾸고 실행 전에 예상 결과를 적습니다.
3. 프로젝트 최상위 폴더에서 `uv run check.py trial.toml`을 실행합니다. 전력 총량과 양품당 사용량이 모두 10% 줄어야 합니다. 왜 이것만으로 인과관계를 말할 수 없는지 설명해 보세요.
4. 다음 사람은 900으로 바꿔 양품당 사용량이 그대로인지 확인합니다. 개인 연습 파일은 공유하지 않습니다.

## 두 명이 한 사례를 완료하는 방식

| 역할 | 할 일 | 제출 근거 |
|---|---|---|
| 구현자 | [양식](CASE_TEMPLATE.md)에 조건과 출처를 적고 계산·예제·테스트 작성 | 손계산, 실행 명령, 예상값과 실제값 |
| 반론 검토자 | 구현을 보기 전에 독립적으로 경계값과 반례 설계 | 예상이 틀린 사례도 보존한 검토 기록 |
| 다음 담당자 | 설명 없이 새 사본에서 실행하고 한 값 변경 | 소요 시간, 결론이 바뀐 이유, 막힌 지점 |

다음 사례에서는 역할을 교대합니다. 후임자는 다른 조에서도 맡을 수 있습니다. 5분은 환경 준비 이후의 사용성 목표이지 학생 평가 기준이 아닙니다.

## 변경을 제안하기 전

- 먼저 기존 사례의 빈틈과 새로 잡아낼 오류를 설명합니다. 예: 004에서 학습 정답의 공개 시각이 예측 시각과 같다면 동시 사용을 허용해도 되는지 자료 생성 순서로 설명하세요.
- 정상·반례·경계·잘못된 입력 각각을 시험합니다. 계산식을 일부러 잘못 바꾼 사본에서 테스트가 실패하는지도 확인합니다.
- 고객 로그, 비공개 논문, 개인 정보, 권리가 확인되지 않은 자료는 제출하지 않습니다. 필요하면 새 합성 예제를 작성합니다.
- 셀프 승인 없이 다른 검토자가 결과와 한계를 확인합니다. 외부 공개는 별도 권한 확인 이후에만 합니다.
- 버전별로 동의한 이름 또는 계정과 실제 역할을 기록합니다. 커밋 수로 평가하지 않으며 논문 저자 자격, 보수, 기술 권리는 별도 협의합니다.

`uv sync --locked`로 검증된 개발 환경을 만들고 `.venv`를 활성화하거나 아래 명령마다 `uv run --locked`를 앞에 붙입니다. 개발 의존성은 [pyproject.toml](pyproject.toml)에 있습니다.

## Submit a counterexample

1. Use the [case template](CASE_TEMPLATE.md) and synthetic inputs only. A reviewer predicts the boundary and a counterexample before reading the implementation. Record disagreements, including wrong predictions.
2. The implementer supplies a runnable input, calculation, independent expected values and tests for normal, counterexample, boundary and invalid inputs. In a disposable copy, break the calculation and confirm a test fails for the right reason. Keep the original tests intact.
3. A new reader tries it unassisted and records the edit, result and friction. Rotate roles. Five minutes after setup is a usability target, not a grade. No self-approval; check redistribution rights separately. Record only consenting contributors and their roles, not commit counts. Authorship and payment are separate decisions.
4. From the project root, run `uv sync --locked` with Python 3.13+ and activate `.venv` or prefix each command with `uv run --locked`:

```console
ruff format --check .
ruff check .
basedpyright
python -m pytest -q
```

For new cases, also update the input models, assessment, explicit example list, both READMEs, methods and skill routing. Do not attach customer logs, personal data, unpublished studies or third-party materials you cannot redistribute.
