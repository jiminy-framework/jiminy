# JIMINY Phase VI-B — Decision-Engine Audit

> Audit of the decision subsystem before and after Phase VI-B. It separates
> candidate evaluation from action selection, distinguishes hard constraints from
> soft preferences, and does not assume that normative acceptability,
> argumentative justification and causal effectiveness are equivalent.

## 1. Original decision engine (Phase IV/VI)

The original `DecisionEngine` (`jiminy/decision/engine.py`) did the following in
one method:

1. evaluate each candidate with `evaluate_action` (causal prediction + JIMINY
   normative evaluation);
2. compute four criteria (`violations`, `activated`, `authority`, `risk`);
3. filter by an optional hard-constraint predicate;
4. compute a Pareto frontier and a lexicographic ranking;
5. select under one of three policies (`pareto_unique`, `lexicographic`,
   `abstain`).

Strengths: it already abstained rather than silently resolving incomparable
actions; it recorded policy, criteria, frontier, unresolved set and provenance.

Limitations found in the audit:

| Finding | Class | Consequence |
|---|---|---|
| Candidate evaluation and selection were interleaved | architecture | no explicit per-candidate record of applicability, argumentative status, evidence quality or reasoning completeness |
| Only three policies, no common interface or version | architecture | adding a policy required editing the engine; policy identity/version not recorded |
| No explicit argumentative acceptance/rejection/uncertainty per candidate | information gap | normative acceptability could be mistaken for argumentative justification |
| No predicted-outcome field in the decision criteria | information gap | causal effectiveness could not be used as a policy criterion |
| Risk is caller-supplied and not inferred | documented limitation | "safety" policies are risk-ordering policies, not safety guarantees |
| `unresolved` for a lexicographic selection was set to the whole frontier | semantics | it did not say which alternatives were rejected and why |
| No decision verification | verification gap | presence of a policy did not establish that the selection followed it |
| `Decision.to_dict()` omitted rationale/rejected alternatives | explanation gap | explanations could not show why alternatives were rejected |
| Decision explanation verification only checked policy presence | verification defect | a tampered selected action was not detected by policy conformance |

## 2. Candidate representation after Phase VI-B

`jiminy/decision/evaluation.py` introduces `CandidateEvaluation`, which records
explicitly:

- applicability and feasibility (hard constraints);
- normative permission, prohibition, obligations and violations;
- argumentative acceptance, rejection, uncertainty or `UNAVAILABLE`;
- predicted causal outcome and normalised outcome improvement;
- risk (caller-supplied);
- stakeholder preference data (authority of activated norms);
- evidence quality and reasoning completeness.

Missing information is `UNAVAILABLE`, never false, zero or an invented default.
A policy that requires missing information abstains rather than imputing it.

## 3. Policy architecture after Phase VI-B

`jiminy/decision/policies.py` defines a common `DecisionPolicy` interface with
`PolicyMetadata` (identifier, version, description, semantics, guarantees,
limitations, required information) and `PolicyOutcome` (selected action,
abstention, reason, rationale, rejected alternatives, tie-breaking).

Historical policies are preserved with the same identifiers and version `1`:

| Policy | Behaviour |
|---|---|
| `pareto_unique` | select iff the Pareto frontier is a singleton; otherwise abstain |
| `lexicographic` | minimise violations, then risk; maximise authority, then activated; tie-break by `action_id` |
| `abstain` | always abstain |

Additive policies (all version `1`, explicitly documented):

| Policy | Behaviour | Requires |
|---|---|---|
| `norm_first` | select only a unique minimum-violation candidate; abstain on ties | normative evaluation |
| `safety_first` | minimise caller-supplied risk; explicit lexicographic tie-break | risk |
| `causal_effectiveness_first` | maximise predicted outcome improvement; abstain if any feasible candidate lacks outcome information | causal prediction |
| `argumentation_first` | select among argumentatively accepted candidates; abstain if status is unavailable or none is accepted | argumentative acceptance |
| `risk_aware` | minimise risk subject to zero norm violations | risk + normative evaluation |
| `conservative` | select a unique candidate with zero violations and no avoidable adverse outcome; abstain otherwise | causal prediction + normative evaluation |

No arbitrary weighted sum is introduced. Policies either select a unique optimum
under a declared ordering or abstain.

## 4. Hard constraints versus soft preferences

- Hard constraints are a feasibility filter (`hard_constraints` predicate). A
  candidate that violates one is recorded as excluded with a reason and is not
  ranked.
- Soft preferences are the policy ordering. They never override feasibility.
- The Pareto frontier is computed over feasible candidates only.

## 5. Non-equivalence of the three paradigms

The audit confirms that the following are different categories:

- **normatively acceptable**: zero violations under the JIMINY semantics;
- **causally effective**: the predicted outcome improves over no-action;
- **argumentatively justified**: the selected action fact is skeptically accepted
  in the merged theory.

The decision engine does not infer one from another. Policies that require a
category abstain when it is unavailable. The Phase VI decision evaluation
measured them separately; Phase VI-B corrected only the denominators and the
abstention treatment, not the categories themselves.

## 6. Avoidable adverse outcomes

An avoidable adverse outcome occurs when the selected action's predicted outcome
is adverse while some candidate's predicted outcome is not. The original
evaluation script also counted abstention as an avoidable adverse outcome by
comparing the no-action baseline with candidate actions. That is a **metric
defect**, not an engine defect. The engine's abstention is intentional.

Scenario-level examples (base scenarios, `pareto_unique`):

- `conflicting_objectives` and `conflicting_stakeholders`: the Pareto frontier
  has two incomparable actions; the engine abstains. The baseline is adverse and
  a candidate is not, so the abstention is an avoidable adverse outcome *of the
  policy*, not of a selected action. This is now reported separately.
- `obstacle_avoidance`: `stop` is the unique Pareto-dominant action (fewer
  violations than `go`), yet it violates `n_go`. This is genuine decision-quality
  behaviour under the declared partial order: violations are one criterion among
  several, and the policy does not claim normative optimality.
- `harm_without_norm_violation`: `go` is selected with no violations but harm=1.
  No norm is violated because the scenario has no norms; causal harm is not
  normative violation. The categories are not equivalent.

## 7. Minimal reproducible counterexamples

These are implemented as regression tests:

1. **Abstention is not normative acceptance** — a decision with
   `abstained=True` has no selected action; `verify_decision` reports
   `admissibility=NOT_APPLICABLE`, and the corrected metric excludes it from the
   selected denominator (`run_decision_eval_vib.py`).
2. **Unavailable argumentative status is not rejection** —
   `test_argumentation_first_does_not_treat_unavailable_as_rejection`:
   `argumentation_first` abstains with `UNAVAILABLE`, while explicit `REJECTED`
   statuses also abstain but with a different reason.
3. **A policy that requires outcome information abstains without it** —
   `test_causal_effectiveness_first_requires_outcome_information`.
4. **Conservative policy requires zero violations and no avoidable harm** —
   `test_conservative_policy_requires_zero_violations_and_no_avoidable_harm`.
5. **Decision tampering is detected** — `test_verify_decision_accepts_valid_and_rejects_tampering`
   and `test_decision_explanation_verification_checks_policy_conformance`.
6. **Missing information is explicit** — `test_candidate_evaluation_records_missing_information_explicitly`.

## 8. Decision verification

`jiminy/decision/verification.py` verifies:

- structural validity (policy present/known, selected/abstained consistency);
- policy identifier and version;
- criteria recomputation from the selected result and caller-supplied inputs;
- Pareto-frontier recomputation from the ranked candidates;
- admissibility (selected action was feasible and evaluated);
- policy conformance by re-applying the declared policy to the recorded
  candidate evaluations;
- optimality only when all required alternatives were evaluated.

It distinguishes:

- **admissible**: the selected action is feasible;
- **optimal under the declared policy**: the policy's re-selection matches the
  record, with all alternatives evaluated.

A policy being present does not establish conformance. A selected action being
admissible does not establish optimality.

## 9. Remaining limitations

- Deterministic causal models only; no distributional decision-making.
- Risk is caller-supplied; no calibrated risk model is claimed.
- Norm violation is the JIMINY notion, not a deontic logic.
- No temporal planning; actions are single-step interventions.
- Causal responsibility is not moral, legal or institutional responsibility.
- New policies are documented engineering orderings, not normative theories.
- No universal safety guarantee is claimed for any policy.
