# EcoAI Research Checks | 숫자가 맞아도 결론이 틀릴 수 있습니다

**전력은 10% 줄었는데, 왜 제품 한 개를 만드는 데 쓴 전력은 5.88% 늘었을까요?**

| 합성 예제 | 기존 운전 | 변경 후 |
|---|---:|---:|
| 총전력 사용량 | 10,000 kWh | 9,000 kWh |
| 양품 생산량 | 1,000개 | 850개 |
| 양품당 전력 사용량 | 10 kWh | 약 10.59 kWh |

양품이 900개라면 제품당 전력은 그대로입니다. 1,000개라면 10% 줄어듭니다. **생산량 하나에 따라 결론이 바뀝니다.** 어느 경우에도 두 기간의 숫자만으로 AI의 효과를 확정할 수 없습니다.

## 직접 확인하기

[v0.1.0 ZIP 다운로드](https://github.com/ecoailab/ecoai-research-checks/releases/download/v0.1.0/ecoai-research-checks-0.1.0.zip) → 압축 해제 → `check.py`가 있는 폴더에서 실행합니다. Python 3.13 이상과 [uv](https://docs.astral.sh/uv/getting-started/installation/)가 필요하며, 처음에는 의존성을 내려받을 수 있습니다. [실행 의존성](pyproject.toml)이 이미 설치돼 있으면 `python check.py`로 오프라인 실행도 가능합니다.

```console
uv run check.py
```

| 사례 | 확인할 값 | 보류할 주장 |
|---|---|---|
| [001 · 전력과 생산량](examples/001-energy.toml) | 총전력 −10%, 양품당 +5.88% | AI 때문에 절감됐다 |
| [002 · 미완료 실험](examples/002-incomplete.toml) | 3회 중 완료한 한 건은 0.871. 전체 평균은 약 0.2903~0.957로 기준 0.301을 걸침 | 전체 실험에서 후보가 기준보다 우월하다 |
| [003 · 실패 0건](examples/003-zero.toml) | 26회 중 실패 0건. 고정 표본·독립·동일 실패 확률 가정 시 단측 95% 상한 약 10.88% | 앞으로 실패할 확률은 0이다 |

**첫 실습:** [학생 안내](CONTRIBUTING.md)에 따라 001 사본의 양품 수를 바꿉니다. 003의 가정 필드를 `false`로 바꾸면 상한을 내지 않습니다. 실행 성공은 주장이 맞다는 뜻이 아닙니다.

## 활용

- [계산 근거와 원자료](METHODS.md) · [새 사례 양식](CASE_TEMPLATE.md) · [English](README.md)
- **AI 검토:** [SKILL.md](SKILL.md)를 지원하는 환경에서 폴더를 통째로 사용하세요. 예시 요청: “003을 실행하고, 같은 장비에서 연속으로 측정했을 때 이 상한을 그대로 쓸 수 있는지 검토해 줘.” AI 서비스나 키 없이 계산만 실행할 수도 있습니다.
- **산학협력:** 다른 라인에 확대하기 전 검토가 필요하면 설비 종류, 검증할 주장, 결정 시점만 [연구책임자에게 문의](mailto:sangkeum@hanbat.ac.kr?subject=EcoAI%20Research%20Checks%20%7C%20Pilot)해 주세요. 원자료는 보내지 마세요. 이 도구는 인증 또는 절감 보증을 제공하지 않습니다.

**반례 제보:** [GitHub 이슈](https://github.com/ecoailab/ecoai-research-checks/issues/new)에 버전과 합성 입력, 예상값을 남겨 주세요. 기업 로그나 미공개 연구 자료는 포함하지 마세요.

한밭대학교 EcoAI Lab · [변경 기록](CHANGELOG.md) · [MIT 라이선스](LICENSE)
