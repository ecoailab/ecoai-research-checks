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

## 004 · Information at prediction time

For one forecast set issue time to zero. On that clock enter the latest actual availability of forecast features and of training labels used, plus the training data freeze `fit_cutoff_minutes` (≤ 0). Include publication, revision and processing delays. Features must be available by zero and training labels by the freeze. The flag `available_at_cutoff_allowed` permits equality at **both** deadlines; otherwise both are strict. If tie conventions differ or times require rounding, withhold the check. This does not verify fit completion, preprocessing, splits or clock accuracy.

**시점:** 예측 60분 전의 입력은 쓸 수 있어도 학습 자료가 30분 전에 마감됐다면 예측 15분 뒤에 받은 정답은 마감보다 45분 늦습니다. 예측 10분 전에 받은 정답도 마감보다 20분 늦습니다.

## 005 · Outcomes among survivors

Count successes s, failures f and excluded units with unknown binary outcomes e once each. The eligible population must have size N = s+f+e, with s+f > 0. Compare s/(s+f) to the attainable full-cohort endpoints `[s/N, (s+e)/N]` using the same strict threshold rule as 002. The intermediate possibilities are discrete. This does not estimate the selection mechanism or prove bias. If exclusion itself defines failure, specify that outcome instead.

**분모:** 9/10은 남은 대상의 성공률입니다. 빠진 10곳을 모두 실패 또는 모두 성공으로 두면 전체는 9/20~19/20입니다.

## 006 · Selecting a result across tests

Supply the smallest **unadjusted** p-value p and total test count m in a prespecified family, not just the reported findings. For valid individual null p-values, the chance that any true null has p ≤ 0.05/m is at most m × 0.05/m by the union bound. No independence assumption is needed. Report `min(1, m × p)` for that test, rejecting at ≤ 0.05. If validity or the full fixed family is uncertain, set `valid_fixed_family = false` to withhold. Do not enter a best score, censored p-value, rounded zero or adaptively chosen subset. This does not debias the winning score.

**선택:** 10개 검정에서 최솟값 0.012는 보정하면 0.12입니다. 기각하지 못했다는 사실은 효과가 없다는 증거가 아닙니다. 반올림·언더플로로 인한 오판을 막기 위해 0은 거부합니다. Zero is rejected; use an unrounded positive p-value representable within 12 decimal places or withhold.

## 007 · Accuracy under class imbalance

Use integer counts of true positives, false negatives, true negatives and false positives in one binary evaluation with both true classes present. Accuracy is `(tp+tn)/N`; balanced accuracy is `(tp/(tp+fn) + tn/(tn+fp))/2`. The status compares the two exactly; equality does not establish useful performance. Class costs and prevalence at deployment are not inferred.

**반례:** 모두 음성으로 예측하면 990/1,000을 맞혀도 양성 재현율은 0이고 두 재현율의 평균은 1/2입니다.

## 008 · A gain that masks a group loss

For the same two nonempty, disjoint groups before and after, enter exact higher-is-better means on [0,1]. Let a and b be after minus before. `GAIN_MASKS_LOSS` requires `(size_a × a + size_b × b)/(size_a + size_b) > 0` and `min(a,b) < 0`. A tie on either boundary is not this pattern. A negative overall change can still be harmful. Do not apply to changing membership, shifting weights or individual causal effects.

Set `fixed_composition = false` if membership or weights are not confirmed; no gain is reported. A decline without net improvement is `GROUP_LOSS_WITHOUT_NET_GAIN`. `NO_GROUP_DECLINE` concerns the two means only.

**가중치:** 90명 × 0.1과 10명 × (−0.3)의 합을 100으로 나누면 +0.06입니다. B집단은 악화됐습니다. 집단 구성이 미확인이면 판정을 보류합니다.

## 009 · Training and tuning costs

Use a common environment-step unit and evaluation protocol. For each method count positive final training steps plus nonnegative disjoint tuning steps, including abandoned trials. Unknown is not zero. Compare totals and their A/B ratio, and report the separate A−B score gap (higher is better). Equal counts do not imply equal wall time, hardware, information or search opportunities.

**비용:** 최종 10만 스텝씩에 A만 튜닝 30만 스텝을 더하면 비용 비는 4:1입니다. 점수 차이 0.03을 같은 예산에서의 효과로 해석하지 않습니다.

## 010 · Statistical versus practical importance

Use a signed improvement on an additive scale in integer basis points (100 bp = one percentage point). Supply the endpoints L ≤ U of a valid two-sided 95% confidence interval for the target and a **prespecified** minimum gain M > 0. No rounding across thresholds. The interval is strictly positive iff L > 0; this concerns a corresponding zero-null test only under test–interval duality. `MEETS_MINIMUM` means L ≥ M, `BELOW_MINIMUM` means U < M and the rest are unresolved. This is an interval comparison, not a new test or proof of equivalence. If the interval or selection procedure is in doubt, set `valid_95_interval = false`; no decision is made.

**기준:** [2, 8]bp는 0보다 높아도 20bp에 못 미칩니다. [0, 20]bp는 양의 효과도, 최소 개선 충족도 확정할 수 없습니다.

## Evidence

001 and 004–010 are synthetic teaching examples created for this project. They contain no measurements from customers, students or unpublished work. For all new cases, integer inputs have absolute value at most 10¹². Scores, references and p-values follow the quoted decimal format in 002. Assumption flags are actual TOML booleans. Decisions use supplied values, not inferred precision or verified study designs.

002 and 003 use selected numerical inputs from EcoAI Lab's RunSieve 0.1.1 example: [original input](https://github.com/ecoailab/runsieve/blob/6d746808d5b7c4a9ff41d5c3df501b727f9448d9/examples/capstone15.json) and [reference output](https://github.com/ecoailab/runsieve/blob/6d746808d5b7c4a9ff41d5c3df501b727f9448d9/results/capstone15_audit.json). They illustrate contact-maintenance scores and JSON parsing failures, respectively. This is a new, narrow implementation; it does not rerun the underlying experiments or reproduce all RunSieve analyses.
