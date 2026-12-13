# JIMINY Decision Model

> Phase IV §8. The decision engine (`jiminy/decision/`) coordinates the existing
> reasoning engines. It does not replace them, and it does not silently resolve
> incomparable actions.

## 1. Purpose

Given candidate actions, a causal model and a normative engine, produce an
explicit, inspectable decision: the selected action (or abstention), the policy
used, the criteria, the Pareto frontier, the unresolved set and a provenance
record.

## 2. Candidate action

`CandidateAction(action_id, interventions, description)` represents an action as
a set of causal interventions (`do`). It is the only action representation the
decision engine uses; a JIMINY scenario is not an action.

## 3. Evaluation pipeline

For each candidate:

1. `world = model.evaluate(exogenous, interventions)` (causal prediction);
2. `context = fact_mapper(variable, world[variable])` (predicted-world → JIMINY
   facts);
3. `(E, P, O) = jim.compute_jiminy(context)` (normative evaluation);
4. `NormStatus` per norm: applicable / activated / violated;
5. criteria: violations, activated, authority, risk.

The causal and normative steps are separate calls (see
`docs/ACCOUNTABILITY_MODEL.md`).

## 4. Criteria

| Criterion | Direction | Source |
|---|---|---|
| `violations` | minimize | count of applicable regulative norms not selected |
| `risk` | minimize | **supplied by the caller**; not inferred |
| `authority` | maximize | sum of stakeholder authority over activated norms |
| `activated` | maximize | count of activated norms |

Risk is not derived from the model. The caller supplies a mapping
`action_id -> risk` in `[0, 1]` (by convention). Uncertainty about the causal
model is not modelled here; the causal model is deterministic.

## 5. Hard constraints

An optional predicate `(candidate, result) -> bool` marks a candidate infeasible.
Infeasible candidates are excluded and recorded in the decision evidence. A hard
constraint is a *feasibility* filter, not a preference.

## 6. Partial order and policies

Pareto dominance: `a` dominates `b` when `a` is no worse on every criterion and
strictly better on at least one.

| Policy | Behaviour |
|---|---|
| `pareto_unique` (default) | select only if the Pareto frontier has exactly one action; otherwise **abstain** with the unresolved frontier |
| `lexicographic` | select by `(violations, risk, -authority, -activated, action_id)`; records that it resolved an incomparable set |
| `abstain` | always abstain (explicit abstention) |

The default policy is deliberately conservative: it does not silently resolve
incomparable actions. The `lexicographic` policy is an explicit, documented
resolution; it is not a normative theory.

## 7. Decision record

`Decision` contains: policy, selected action/result/criteria, ranked candidates,
Pareto frontier, unresolved set, abstention flag, reason, evidence and optional
provenance. Every selected action carries its policy and supporting evidence.

## 8. Baseline heuristic

The existing `rank_actions` (`jiminy/causal/normative.py`) is preserved as a
documented baseline: fewer violations, then more activated norms, then higher
authority, then lexicographic action. It is an engineering heuristic, not a
normative theory. It does **not** abstain on incomparables; the decision engine
adds that behaviour.

## 9. Limitations

- Deterministic causal models only; no distributional decision-making.
- Risk is caller-supplied, not inferred.
- Norm violation is the JIMINY notion ("applicable regulative norm not
  selected"), not a deontic logic.
- No utility aggregation across stakeholders beyond authority sums.
- No temporal planning; actions are single-step interventions.
- Causal responsibility is not moral, legal or institutional responsibility.

## 10. Verification

`tests/test_decision.py` checks: dominating action selected; incomparable actions
not silently resolved; lexicographic explicit resolution; hard-constraint
exclusion; explicit abstention; empty/duplicate inputs; unknown policy; and that
selected decisions include policy and evidence.
