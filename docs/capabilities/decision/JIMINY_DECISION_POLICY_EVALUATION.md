# JIMINY decision-policy evaluation

## Policies

Nine implemented policies: `pareto_unique`, `lexicographic`, `abstain`,
`norm_first`, `safety_first`, `causal_effectiveness_first`,
`argumentation_first`, `risk_aware`, `conservative`.

## Controlled comparison

`jiminy.evaluation.policy_comparison` applies every policy to the same scenario
set, observations, causal model, normative knowledge, argumentative theory,
risk inputs and budget.  Argumentation is evaluated once per scenario and the
same `argumentative_status` map is supplied to every policy.

Artifacts: `experiments/phase_vii/policy_comparison/` (`decision_policy_comparison.json`,
`.md`) over `scenarios/phase_v` (10 scenarios).

## Metrics (explicit definitions)

- **normative_compliance** — selected action has zero norm violations.
- **adverse_outcome** — selected action's predicted outcome is worse than the
  no-action baseline (negative outcome improvement).
- **avoidable_adverse_outcome** — an adverse outcome for which a feasible
  candidate with zero violations and non-negative improvement existed.
- **harmful_abstention** — abstained although a feasible candidate with zero
  violations and non-negative improvement existed.
- **argumentative_justification** — selected candidate's action fact is
  skeptically accepted.
- **constraint_violations** — violations of the selected action.
- **latency** — wall-clock `DecisionEngine.decide` time.
- **reasoning_completeness** — `COMPLETE` or `INCONCLUSIVE`.

Metrics are reported **conditionally on a selected action** and **over all
decision opportunities**, so abstentions are visible.

## Caveats

All outcome metrics are **model-relative**, not empirical ground truth.  Declared
scenario expectations are scenario-author expectations, not independent
empirical evidence.  No weighted-sum policy is introduced.  The comparison is a
decision aid, not a safety certification.

## Reproduce

```bash
.venv/bin/python -c "
from jiminy.evaluation.policy_comparison import run_policy_comparison
run_policy_comparison('scenarios/phase_v', 'experiments/phase_vii/policy_comparison')
"
```
