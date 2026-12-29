# EcoAI Research Checks | 숫자가 맞아도 결론이 틀릴 수 있습니다

**전력량은 10% 줄었는데, 왜 제품 한 개를 만드는 데 쓴 전력량은 5.88% 늘었을까요?**

| 합성 예제 | 기존 운전 | 변경 후 |
|---|---:|---:|
| 총전력 사용량 | 10,000 kWh | 9,000 kWh |
| 양품 생산량 | 1,000개 | 850개 |
| 양품당 전력 사용량 | 10 kWh | 약 10.59 kWh |

양품이 900개라면 제품당 전력량은 그대로입니다. 1,000개라면 10% 줄어듭니다. **생산량 하나에 따라 결론이 바뀝니다.** 어느 경우에도 두 기간의 숫자만으로 AI의 효과를 확정할 수 없습니다.

## 직접 확인하기

**설치 없이 001 체험:** [main ZIP 다운로드](https://github.com/ecoailab/ecoai-research-checks/archive/refs/heads/main.zip) → 압축 해제 → [demo.html](demo.html)을 브라우저로 엽니다. 양품을 850개에서 900개, 1,000개로 바꿔 보세요.

**전체 10개 실행:** `main`은 0.2.0 배포 후보입니다. [기존 정식판 v0.1.0](https://github.com/ecoailab/ecoai-research-checks/releases/download/v0.1.0/ecoai-research-checks-0.1.0.zip)은 001~003만 제공하며 데모와 보고서 옵션이 없습니다.

압축 해제한 폴더에서 `check.py`, `check_inputs.py`, `check_evidence.py`와 예제를 함께 유지하세요. Python 3.13 이상과 [uv](https://docs.astral.sh/uv/getting-started/installation/)가 필요하며, 처음에는 의존성을 내려받을 수 있습니다. [실행 의존성](pyproject.toml)이 이미 설치돼 있으면 `python check.py`로 오프라인 실행도 가능합니다.

```console
uv run check.py
```

| 사례 | 확인할 값 | 보류할 주장 |
|---|---|---|
| [001 · 전력량과 생산량](examples/001-energy.toml) | 총전력량 −10%, 양품당 +5.88% | AI 때문에 절감됐다 |
| [002 · 미완료 실험](examples/002-incomplete.toml) | 3회 중 완료한 한 건은 0.871. 전체 평균은 약 0.2903~0.957로 기준 0.301을 걸침 | 전체 실험에서 후보가 기준보다 우월하다 |
| [003 · 실패 0건](examples/003-zero.toml) | 26회 중 실패 0건. 고정 표본·독립·동일 실패 확률 가정 시 단측 95% 상한 약 10.88% | 앞으로 실패할 확률은 0이다 |
| [004 · 미래 정보](examples/004-timing.toml) | 입력은 60분 전에 확보했지만 학습 정답은 예측 15분 뒤에 확보 | 예측 당시 재현할 수 있었다 |
| [005 · 생존자 편향](examples/005-survivors.toml) | 남은 10곳 중 9곳 성공. 전체 20곳은 45~95% 가능 | 처음 대상의 90%가 성공했다 |
| [006 · 다중 검정](examples/006-selection.toml) | 10개 중 가장 작은 p값 0.012 → 본페로니 보정 후 0.12 | 5% 기준으로 기각할 수 있다 |
| [007 · 클래스 불균형](examples/007-classification.toml) | 정확도 99%, 양성 재현율 0%, 균형 정확도 50% | 양성도 잘 찾는다 |
| [008 · 집단별 변화](examples/008-groups.toml) | 전체 +0.06, B집단 −0.30 | 두 집단 모두 개선됐다 |
| [009 · 계산 예산](examples/009-budget.toml) | 최종 학습량이 같아도 튜닝을 합치면 A가 4배 | 같은 총 스텝으로 비교했다 |
| [010 · 실질적 개선](examples/010-relevance.toml) | 95% 구간 2~8bp는 양수지만 최소 기준 20bp 미만 | 현장 최소 개선 폭을 충족했다 |

```console
uv run check.py examples/001-energy.toml
uv run check.py --format json examples/007-classification.toml
uv run check.py --format markdown
```

경로를 생략하면 동봉한 10개만 실행합니다. JSON은 단일 결과도 배열이며 `number`(번호), `status`(판정), `metrics`(분수 등을 포함한 표시 문자열), `caution`(한계)을 담습니다. 오류 입력은 종료 코드 2, 성공은 0이며 `WITHHELD`는 가정 미확인으로 추론을 보류했다는 뜻입니다. 입력과 보고서의 수치는 공개 전에 확인하세요.

**첫 실습:** [학생 안내](CONTRIBUTING.md)에 따라 001 사본의 양품 수를 바꿉니다. 003의 가정 필드를 `false`로 바꾸면 상한을 내지 않습니다. 실행 성공은 주장이 맞다는 뜻이 아닙니다.

## 활용

- [계산 근거와 원자료](METHODS.md) · [새 사례 양식](CASE_TEMPLATE.md) · [English](README.md)
- **연결 연구:** [RunSieve](https://github.com/ecoailab/runsieve) · [건물 IoT 연구 기록](https://github.com/ecoailab/gk2a-building-iot-ledger) · [양자배터리 제어](https://github.com/ecoailab/quantum-battery-risk-control). 각 연구의 실험을 여기서 재현하는 것은 아닙니다.
- **AI 검토:** [SKILL.md](SKILL.md)를 지원하는 환경에서 폴더를 통째로 사용하세요. 예시 요청: “003을 실행하고, 같은 장비에서 연속으로 측정했을 때 이 상한을 그대로 쓸 수 있는지 검토해 줘.” AI 서비스나 키 없이 계산만 실행할 수도 있습니다.
- **산학협력:** 다른 라인에 확대하기 전 검토가 필요하면 설비 종류, 검증할 주장, 결정 시점만 [연구책임자에게 문의](mailto:sangkeum@hanbat.ac.kr?subject=EcoAI%20Research%20Checks%20%7C%20Pilot)해 주세요. 원자료는 보내지 마세요. 이 도구는 인증 또는 절감 보증을 제공하지 않습니다.

**반례 제보:** [GitHub 이슈](https://github.com/ecoailab/ecoai-research-checks/issues/new)에 버전과 합성 입력, 예상값을 남겨 주세요. 기업 로그나 미공개 연구 자료는 포함하지 마세요.

한밭대학교 EcoAI Lab · [변경 기록](CHANGELOG.md) · [MIT 라이선스](LICENSE)
