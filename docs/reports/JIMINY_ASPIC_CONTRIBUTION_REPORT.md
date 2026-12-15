# JIMINY ASPIC+ contribution report

## The audit question

The Phase VI-B ablation reported identical aggregate decision metrics for C0/C3
and C4/C5.  Why?

## Finding

`ReasoningCoordinator.fast_decide` never executed ASPIC+.  The fast path ran:

```
context validation -> possible-world enumeration -> causal prediction ->
DecisionEngine evaluation -> policy selection -> explanation
```

No ASPIC+ theory was constructed and no `argumentative_status` map was supplied
to `DecisionEngine`.  Therefore:

- `argumentation_first` saw `UNAVAILABLE` for every candidate and always
  abstained;
- policies that ignore argumentative status (`pareto_unique`, `lexicographic`,
  `safety_first`, ...) were unaffected;
- C0/C3 (with/without ASPIC+ under an ignoring policy) and C4/C5 (same
  conditions) were necessarily identical.

ASPIC+ was present in the codebase and in the `end_to_end` pipeline, but it did
not influence the prospective decision.

## Explicit integration modes (implemented)

`jiminy.reasoning.argumentation.ArgumentationMode`:

- `off` — historical behaviour, default.
- `explanatory` — evaluate ASPIC+ and attach it to the explanation; decision
  unchanged.
- `deliberative` — supply each candidate's argumentative status to the decision
  engine.
- `restrictive` — treat argumentatively rejected candidates as infeasible.

Action status mapping: intervention facts are supported if accepted, opposed if
a contrary is accepted.  A candidate is `ACCEPTED`/`REJECTED`/`UNCERTAIN`/
`UNAVAILABLE` accordingly.  Variables intervened by a candidate are excluded from
the normative context so the pre-action value cannot defeat the obligation.

## What changes and what does not

| Mode | Candidate evaluation | Feasibility | Selection | Ranking | Explanation |
|---|---|---|---|---|---|
| off | unchanged | unchanged | unchanged | unchanged | unchanged |
| explanatory | unchanged | unchanged | unchanged | unchanged | enriched |
| deliberative | status added | unchanged | changed only for policies that use status (`argumentation_first`) | policy-dependent | enriched |
| restrictive | status added | rejected candidates infeasible | changed | changed | enriched |

## Scenario-level evidence

`tests/test_phase_vii_argumentation_modes.py` constructs scenarios with two
contrary obligations owned by stakeholders with different authority.  The causal
criteria are symmetric, so the causal tie-break selects `A`; argumentation
accepts `B` and rejects `A`.

- `off` + `argumentation_first`: abstains (historical).
- `explanatory` + `lexicographic`: selects `A`, unchanged, with an argumentation
  record showing `A=REJECTED`, `B=ACCEPTED`.
- `deliberative` + `argumentation_first`: selects `B`.
- `deliberative` + `lexicographic`: still selects `A` (policy ignores status).
- `restrictive` + `lexicographic`: selects `B`; `A` is infeasible.
- Preference change (flipping base authority): acceptance flips.
- Argumentation failure: explicit `FAILED` stage, `PARTIAL` result.
- All candidates rejected: explicit abstention.

The scenarios are not manufactured solely to favour ASPIC+; the same tests
include the case where argumentation does **not** change the decision (policy
ignores it, or `off` mode).

## Limitations

- The mapping is a policy, not an equivalence between JIMINY and ASPIC+.
- Argument acceptance is theory-relative; it is not causal or moral truth.
- The default remains `off`; the historical behaviour is preserved.
- `grounded` semantics is the default for tractability; preferred/stable
  enumeration is exponential and bounded.
- No claim that ASPIC+ improves decision quality in general; the comparison is
  scenario-specific.
