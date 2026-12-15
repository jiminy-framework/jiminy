# JIMINY argumentative decision modes

## Historical behaviour (audit result)

`ReasoningCoordinator.fast_decide` historically performed:

1. context validation;
2. possible-world enumeration (for partial observations);
3. causal prediction / `DecisionEngine` evaluation;
4. policy selection and a decision explanation.

It **never** built an ASPIC+ theory or supplied an `argumentative_status` map to
`DecisionEngine`.  Consequently the `argumentation_first` policy always observed
`UNAVAILABLE` and abstained, and the C0/C3 and C4/C5 ablations produced identical
aggregate decision metrics.  This is the inconsistency that Phase VII resolves.

## Explicit integration modes

`jiminy.reasoning.argumentation.ArgumentationMode`:

| Mode | Behaviour |
|---|---|
| `off` | Historical behaviour. No ASPIC+ evaluation. Default. |
| `explanatory` | ASPIC+ is evaluated and attached to the explanation. The selected action is unchanged. |
| `deliberative` | Each candidate receives an `argumentative_status` that is supplied to the decision engine. Policies that ignore it are unchanged; `argumentation_first` uses it. |
| `restrictive` | Candidates whose action fact is argumentatively `REJECTED` are treated as infeasible (hard constraint). |

Configure with `ReasoningCoordinator(..., argumentation_mode=...)`,
`argumentation_semantics=...` (default `grounded`) and
`argumentation_preference_mode=...` (default `stakeholder`).

## Action-to-status mapping

The candidate's intervention facts are `variable=value` strings.  Given the
skeptically accepted conclusions of the ASPIC+ theory:

- a fact is **supported** when it is accepted;
- a fact is **opposed** when one of its contraries is accepted;
- a candidate is `ACCEPTED` when every intervention fact is supported;
  `REJECTED` when any fact is opposed; `UNCERTAIN` when support and opposition
  conflict or support is partial; `UNAVAILABLE` otherwise.

Variables intervened by a candidate are excluded from the normative context so
that the pre-action actuator value cannot defeat the obligation.

## Evidence

`tests/test_phase_vii_argumentation_modes.py` demonstrates:

- default `off` preserves the historical abstention of `argumentation_first`;
- `explanatory` keeps the causal decision and attaches a full ASPIC+ record;
- `deliberative` changes `argumentation_first`'s selection when argumentation
  rejects one candidate and accepts another;
- `deliberative` does **not** change policies that ignore argumentative status;
- `restrictive` excludes a rejected candidate;
- a preference change flips acceptance;
- an argumentation failure is explicit (`FAILED` stage, `PARTIAL` result) and
  never silently reported as complete;
- an invalid mode is rejected.

## Limitations

- The mapping is a policy, not an equivalence between JIMINY and ASPIC+.
- Argument acceptance is theory-relative; it is not causal or moral truth.
- `grounded` is the default for tractability; `preferred`/`stable` may be
  exponential and are bounded by the budget.
- The default remains `off` so historical results are preserved.
