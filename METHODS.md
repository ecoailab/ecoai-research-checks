# Methods & provenance · 판정 근거

The checker reads one UTF-8 TOML document. Use the supplied field names. Unknown keys and duplicate keys are rejected. Counts are integers no larger than 10¹². Displayed decimals are rounded; energy direction and score comparisons use exact fractions.

## 001 · Energy per good unit

Synthetic example, not a measured plant result. Use comparable windows, the same meter boundary, and like-for-like good units. Baseline kWh and both unit counts must be positive. Later kWh may be zero. This version accepts whole kWh only; do not silently round readings or change units.

For energy E and good output Q, compare `E1/E0 − 1` with `(E1/Q1)/(E0/Q0) − 1`. `OPPOSITE` means opposite signs, `ALIGNED` means the same nonzero sign (including two increases), and `TIE_ON_AT_LEAST_ONE` indicates equality on at least one metric. Neither direction identifies causation.

**반례:** 총량 감소와 원단위 증가가 동시에 가능하다. 9,000/850과 10,000/1,000을 비교한다. 제품 구성·가동시간·품질·계측 범위를 맞추지 않으면 실제 절감 효과는 미판정이다.

## 002 · Missing final scores

Use 1–10,000 completed scores and a nonnegative missing count. Scores and the fixed reference are quoted decimals in [0,1] with at most 12 fractional digits. Higher is better. No weights. For sum S of completed scores, m missing runs and n total runs, the possible mean is `[S/n, (S+m)/n]`. Both endpoints are attainable. Zero assignment is a policy, not an observation.

`ALWAYS_ABOVE` means the lower endpoint exceeds the reference. `NEVER_ABOVE` includes a tie at the upper endpoint. Otherwise `STRICT_WIN_UNRESOLVED` means a strict win and a non-win are both possible. These are arithmetic statements about the supplied fixed threshold, **not** inference on a population or the original unrounded comparator.

**검산:** 0.871/3 = 871/3000, (0.871+2)/3 = 0.957. 0.301은 표시값으로 고정했다. 실제 미완료 두 건의 결과를 복원하지 않는다.

## 003 · Zero events

Require `events = 0` and positive n. If the sample size was fixed and trials are independent Bernoulli draws with common event probability p, `P(0 failures) = (1−p)^n`. Setting it to 0.05 gives the exact one-sided 95% binomial upper limit `1−0.05^(1/n)`, evaluated numerically. Not a two-sided interval, posterior probability or guarantee for a changed deployment. For dependent trials, optional stopping or unknown assumptions use `false`; no bound is returned.

**검산:** 0/26의 단측 95% 상한은 약 0.108830355761이다. 독립성 등은 예시 가정이지 확인된 사실이 아니다. 실패가 1건이라도 있으면 이 계산을 적용하지 않는다.

## Evidence

002 and 003 use selected numerical inputs from EcoAI Lab's RunSieve 0.1.1 example: [original input](https://github.com/ecoailab/runsieve/blob/6d746808d5b7c4a9ff41d5c3df501b727f9448d9/examples/capstone15.json) and [reference output](https://github.com/ecoailab/runsieve/blob/6d746808d5b7c4a9ff41d5c3df501b727f9448d9/results/capstone15_audit.json). They illustrate contact-maintenance scores and JSON parsing failures, respectively. This is a new, narrow implementation; it does not rerun the underlying experiments or reproduce all RunSieve analyses.
