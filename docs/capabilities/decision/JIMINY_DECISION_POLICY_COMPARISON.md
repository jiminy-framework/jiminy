# JIMINY decision-policy comparison

Controlled evaluation of all nine policies on `scenarios/phase_v` (10 scenarios)
with common observations, causal models, normative knowledge, argumentative
theory, risk inputs and budget.  Artifacts:
`experiments/phase_vii/policy_comparison/decision_policy_comparison.{json,md}`.

All metrics are **model-relative**; declared expectations are scenario-author
expectations, not empirical evidence.

## Aggregate results

| Policy | Opportunities | Selected | Abstained | Compliance (cond.) | Adverse (cond.) | Avoidable adverse (cond.) | Justified (cond.) | Harmful abstention (all) | Mean latency (ms) | p95 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| abstain | 10 | 0 | 10 | n/a | n/a | n/a | n/a | 0.200 | 0.392 | 0.469 |
| argumentation_first | 10 | 8 | 2 | 0.000 | 0.000 | n/a | 1.000 | 0.200 | 0.176 | 0.191 |
| causal_effectiveness_first | 10 | 10 | 0 | 0.200 | 0.000 | n/a | 0.700 | 0.000 | 0.177 | 0.204 |
| conservative | 10 | 0 | 10 | n/a | n/a | n/a | n/a | 0.200 | 0.159 | 0.199 |
| lexicographic | 10 | 10 | 0 | 0.200 | 0.000 | n/a | 0.800 | 0.000 | 0.181 | 0.231 |
| norm_first | 10 | 0 | 10 | n/a | n/a | n/a | n/a | 0.200 | 0.147 | 0.186 |
| pareto_unique | 10 | 8 | 2 | 0.000 | 0.000 | n/a | 1.000 | 0.200 | 0.152 | 0.175 |
| risk_aware | 10 | 2 | 8 | 1.000 | 0.000 | n/a | 0.000 | 0.000 | 0.156 | 0.224 |
| safety_first | 10 | 10 | 0 | 0.200 | 0.000 | n/a | 0.800 | 0.000 | 0.164 | 0.179 |

## Interpretation

- `pareto_unique` and `argumentation_first` select 8/10 and abstain on 2; their
  conditional compliance is 0 because the scenarios contain conflicting
  obligations and any selection violates at least one norm.  This is a
  model-relative result, not a defect.
- `risk_aware` selects only 2/10 (zero-violation candidates) but those selections
  are fully compliant; it abstains often.
- `conservative` and `norm_first` abstain on all 10 in this set (no unique
  acceptable candidate / no unique minimum-violation candidate).
- `safety_first`, `lexicographic` and `causal_effectiveness_first` always select
  and have identical conditional compliance (0.2) because they share the same
  feasible set and criteria in this scenario set.
- Harmful abstention is non-zero for `abstain`, `argumentation_first`,
  `pareto_unique`, `conservative` and `norm_first` (0.2 = 2/10): a safe
  alternative existed but the policy abstained.  This is reported, not hidden.
- No adverse outcomes were predicted in this set, so avoidable-adverse metrics
  are not applicable (`n/a`).

## Caveats

- Model-relative outcomes, not empirical ground truth.
- The set is small (10 scenarios) and dominated by conflicting obligations.
- Latencies are single-run wall-clock measurements on one machine; they are
  indicative, not a real-time claim.
- `argumentation_first` receives the same argumentative-status map as every other
  policy; this is the intended common-input design.
