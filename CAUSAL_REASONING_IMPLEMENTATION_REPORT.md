# Causal Reasoning Implementation Report

> **Superseded for status (Phase IV-B):** current status and verified test
> counts are in `JIMINY_PROJECT_STATUS.md` and `JIMINY_MASTER_ROADMAP.md`; the
> counts below are stale. See `CAUSAL_REASONING_INDEPENDENT_AUDIT.md` for the
> formal audit and `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` for verification.
>
> Status: implemented and tested. This report distinguishes formal definitions,
> engineering choices, empirical validation and open research questions. It does
> not claim scientific novelty: no systematic literature review was performed.
> Causal inference is kept separate from logical inference, normative rules,
> argumentative support, statistical association and moral/legal responsibility.

## 1. Scope and result

The optional package `jiminy/causal/` implements finite deterministic acyclic
structural causal models (SCMs), the do-operator, counterfactual queries,
Halpern–Pearl actual causation, Chockler–Halpern responsibility and blame,
independent verification, and bridges to ASPIC+ and the JIMINY normative engine.

- Causal tests: **62 passed** (`tests/test_causal_*.py`).
- Full suite: **215 passed** in ~32 s.
- No existing test was removed; existing behaviour is preserved.
- No commit or push was performed.

## 2. Initial audit: existing JIMINY functionality

Evidence was gathered from `jiminy/engine.py`, `jiminy/aspic/`, the TUI/CLI and
the pre-existing `jiminy/causal/` package.

| Feature | Where | What it actually is | Formal causal reasoning? |
|---|---|---|---|
| `Jiminy.explain` | `engine.py:1051` | Human-readable narrative of context, arguments, conflicts, priorities, accepted/rejected conclusions. Explicitly "not part of the formal semantics". | No |
| `Jiminy.explain_causal` | `engine.py:1350` | Derivation-chain narrative: traces brute facts, constitutive rules, obligations and stakeholders. | No — it is a proof/derivation trace, not a structural causal model |
| `Jiminy._causal_chain` | `engine.py:1327` | Recursive rule-derivation string. | No |
| ASPIC+ `sensitivity_analysis` | `aspic/explanations.py:786` | Argumentative sensitivity (e.g. premise removal), not causal sensitivity. | No |
| ASPIC+ `why_accepted` / `why_rejected` | `aspic/explanations.py:713/749` | Argumentation-theoretic justification. | No |
| Decision provenance | `causal/normative.py` | Action/world/norm record with hash-chained audit trail. | Engineering accountability, not causal inference by itself |
| `counterfactual` | `causal/model.py:434` | Structural counterfactual via abduction–action–prediction. | Yes (finite deterministic) |
| `actual_causes` | `causal/causes.py` | Halpern–Pearl actual causation. | Yes (original HP variant) |
| `responsibility_report` | `causal/causes.py` | Chockler–Halpern responsibility `1/(k+1)`. | Yes |
| `blame` | `causal/causes.py` | Expected responsibility under an explicit prior. | Yes (finite epistemic state) |
| `intervention_sensitivity` | `causal/causes.py` | Single-variable intervention sensitivity. | Yes, but not probabilistic |

Conclusion: the original JIMINY "causal explanation" is an explanatory
derivation trace, not formal causal reasoning. The ASPIC+ sensitivity analysis
is argumentative, not causal. The new `jiminy/causal/` package supplies the
formal causal layer and keeps it independent.

## 3. Formal foundations and exact variants

### 3.1 Structural causal model

`M = (V, E, U, f)`: finite variables with finite domains; `U ⊆ V` exogenous;
one deterministic structural equation per endogenous variable; acyclic parent
relation. Evaluation is topological and unique. Source: Pearl (2009).

### 3.2 Intervention

`do(X = x)` replaces the equations of `X` by constants and recomputes
downstream variables. Source: Pearl (2009), do-calculus.

### 3.3 Counterfactual

Abduction over finite exogenous assignments, action (intervention), prediction.
Exact for finite deterministic models. When multiple exogenous assignments are
consistent, all outcomes are reported and `unique` is reported; no probability
is invented. Source: Pearl (2009); Halpern (2016).

### 3.4 Actual causation

The **original Halpern–Pearl (2005)** definition (AC1–AC3, AC2(bo)) is the
default. The **updated** definition from Halpern (2016), *Actual Causality*,
is implemented behind `actual_causes(..., variant="updated")` (AC2(bu)): it
additionally requires sufficiency to hold when any subset `W'` of the witness
set `W` is restored to its actual value, on top of the original subsets `Z'` of
`Z`. The book's Example 2.8.1 (`D = (A ∧ B) ∨ C`, `A=1, B=0, C=1`) is
reproduced: the original definition makes `A` a cause, the updated definition
does not. An optional normality ordering (`at_least_as_normal`) implements
AC2+(a) of Halpern & Hitchcock (2015): the witness world must be at least as
normal as the actual world. It reproduces the "bogus prevention" result
(Halpern 2016, Example 3.4.1): without normality both `A` and `B` are causes,
with the incomparable normality ordering there is no cause. The modified HP
definition, graded causality, sufficient causation and causal strength are not
implemented.

### 3.5 Responsibility

The **Chockler–Halpern (2004)** degree of responsibility is implemented as
`1/(k+1)`, where `k` is the minimal number of witness variables whose value
differs from the actual context (the minimal number of changes needed to make
the cause critical). The implementation selects the minimal-`k` witness for each
cause set. This corrects an earlier `1/|X|` implementation.

- Forest fire (`F = L or M`, `L = M = 1`): responsibility `1/2` each.
- Conjunctive fire (`F = L and M`): responsibility `1` each.
- Suzy–Billy preemption: Suzy `1`, Billy `0`.

The per-variable report value is a documented **extension**: the maximum
responsibility over the minimal cause sets containing the variable.

### 3.6 Blame

Blame is the expected responsibility relative to an explicit epistemic state,
supplied as a finite probability distribution over exogenous assignments.
Probabilities are validated (non-negative, sum to 1). In worlds where the
outcome does not hold, responsibility is `0`. The firing-squad example is
reproduced (`1/n`). Source: Chockler & Halpern (2004); Halpern (2016), §5.

## 4. Implementation

| Module | Contents |
|---|---|
| `jiminy/causal/model.py` | `Variable`, `StructuralEquation`, `CausalModel`, restricted expression evaluator, `expression_names`, evaluation, `do`, abduction, `counterfactual`, JSON/DOT serialization, hashing, validation |
| `jiminy/causal/causes.py` | `CauseSet`, `actual_causes` (`variant="original"`/`"updated"`), `cause_responsibility`, `causal_responsibility`, `minimal_causal_explanations`, `causal_explanation`, `blame`, `intervention_sensitivity`, `responsibility_report` |
| `jiminy/causal/sensitivity.py` | `Perturbation`, `remove_edge`, `replace_equation`, `apply_perturbation`, `default_perturbations`, `sensitivity_analysis` (model/graph perturbation sensitivity) |
| `jiminy/causal/probabilistic.py` | `ProbabilisticModel` (validated finite prior; marginal, interventional and counterfactual probabilities by exact enumeration) |
| `jiminy/causal/temporal.py` | `CyclicModel` (cycle detection; reject/fixed-point/unique/least-fixed-point policies with explicit limits) |
| `jiminy/causal/aspic_bridge.py` | `CausalClaim`, `claims_from_model`, `claims_to_aspic_theory`, `merge_theories` |
| `jiminy/causal/normative.py` | `NormStatus`, `ActionResult`, `evaluate_action(s)`, `rank_actions`, `decision_provenance`, `AuditTrail` (hash chain), `reconstruct_events`, `accountability_report` |
| `jiminy/causal/verification.py` | `verify_model`, `verify_intervention`, `verify_counterfactual`, `verify_actual_causes`, `verify_responsibility`, `verify_blame`, `verify_causal_explanation` |
| `cli/causal_cli.py` | `validate`, `evaluate`, `do`, `counterfactual`, `causes`, `explain`, `sensitivity`, `verify`, `export-dot`, `export-json` |

### 4.1 Expression safety and graph consistency

Expressions are parsed with `ast` and restricted to constants, names,
arithmetic, comparisons, boolean operators and conditional expressions.
`validate_expression` statically rejects function calls, attribute access,
subscripts, comprehensions and other unsupported constructs. A structural
equation must reference only its declared parents; an undeclared or unknown
variable is a validation error. This keeps the causal graph and equations
consistent.
Python-function equations are accepted but cannot be checked statically.

### 4.2 Limits and completeness

Exhaustive enumeration raises `CausalLimit` when an explicit budget is exceeded.
No truncated result is presented as complete.

## 5. Integration with ASPIC+

`claims_from_model` turns observed, interventional, counterfactual and causal
claims into `CausalClaim` objects with evidence. `claims_to_aspic_theory`
encodes each claim as an evidence axiom plus a defeasible rule
`evidence_i => causal_claim_i`. Competing claims about the same variable with
different values **in the same hypothetical context** are made contrary
(symmetric); claims in different contexts (for example alternative
interventions) are distinct hypotheticals and may all hold. Cause claims are
complementary and are not made contrary.

Boundaries preserved:

- A causal claim is an **argumentative conclusion**, not a causal mechanism.
- Inference rules are not interpreted as causal mechanisms.
- Argument acceptance is not proof of causation.
- Merging two theories is an engineering merge; no equivalence is claimed.
- `merge_theories` remaps second-theory rule preferences when rule names collide.

## 6. Integration with normative reasoning

`evaluate_action` applies the causal model to an action (intervention), maps the
predicted world to JIMINY facts, and then evaluates the JIMINY normative engine.
Causal inference and normative evaluation are separate calls. `rank_actions` is
a deterministic engineering heuristic (fewer violations, more activated norms,
higher authority, lexicographic action); it is not a normative theory.
`accountability_report` combines causal responsibility, norm statuses,
stakeholder data and ranked actions while stating the assumptions.

## 7. Explainability

- `causal_explanation` builds a self-contained, verifiable explanation with
  model hash, graph, exogenous context, outcome, causes, witness-change counts,
  responsibility and assumptions.
- `minimal_causal_explanations` returns each minimal cause with its witness and
  counterfactual setting.
- `intervention_sensitivity` reports how the outcome changes under
  single-variable interventions.
- Argumentative counterfactuals (ASPIC+ premise removal) and structural causal
  counterfactuals (do-operator) are kept distinct and documented as distinct.

## 8. Accountability

- `decision_provenance` records timestamp, model hash, action, world, context,
  norms, violations, activated norms, causal outcomes, arguments and acceptance.
- `AuditTrail` is append-only and hash-chained (`previous_hash`, `record_hash`);
  `verify_chain` detects modification of recorded entries.
- `reconstruct_events` projects recorded fields into an event sequence.
- Causal responsibility and blame are explicitly distinguished from moral,
  legal and institutional responsibility; the assumptions are stated in the
  report and in `docs/ACCOUNTABILITY_MODEL.md`.

## 9. Verification

Independent verification recomputes results and never trusts a claimed
`verified` flag. Procedures exist for the model, interventions,
counterfactuals, actual causes, responsibility, blame and full explanations.
Negative tests mutate explanations (wrong model hash, graph, outcome,
intervention result, counterfactual, fabricated cause, wrong witness changes,
wrong responsibility, wrong blame) and assert detection.

An independent reference implementation (`tests/reference_causation.py`) of
Halpern–Pearl causation and Chockler–Halpern responsibility is compared with the
implementation on random small models and on the literature examples; the
differential tests pass.

## 10. Experimental validation

Reproducible scenarios live in `scenarios/causal/`:

| Scenario | Purpose | Verified result |
|---|---|---|
| `forest_fire.json` | overdetermination | both causes, responsibility `1/2` each |
| `preemption.json` | preemption | Suzy is a cause, Billy is not |
| `obstacle_avoidance.json` | mobile robot / collision avoidance | `do(brake=1)` prevents collision |
| `sensor_failure.json` | sensor failure / multiple causes | sensor failure, braking and obstacle are causes; braking or repairing the sensor prevents collision |
| `hri_handover.json` | human–robot interaction | fast motion near a person without consent causes harm; stopping or obtaining consent prevents it |
| `hri_handover_stop.json` | HRI handover with emergency stop | harm needs person, speed, no consent and no stop; stopping, consenting or slowing prevents it |
| `hri_shared_space.json` | shared workspace | harm needs person and speed without an active barrier; barrier or slowing prevents it |

Additional integration tests cover conflicting stakeholder norms (Safety vs
Navigation), action ranking and accountability reports. Published examples
(forest fire, Suzy–Billy, firing squad) are reproduced with their formal
expected results. The HRI scenarios are reproducible technical scenarios, not
an empirical user study. The study protocol is in `docs/HRI_EVALUATION.md`;
C33 is `BLOCKED` because no human-subject data was collected.

## 11. Actual results

- `pytest tests/test_causal_*.py`: 121 passed, 3 skipped.
- `pytest`: 300 passed, 4 skipped in ~33 s.
- Updated HP variant (C23): `variant="updated"` reproduces Halpern (2016) Example 2.8.1 (original makes `A` a cause, updated does not); differential agreement with an independent updated reference on random models and the literature example.
- Structural sensitivity (C31): `jiminy.causal.sensitivity` implements `remove_edge` (parent fixed at its actual value) and `replace_equation` (constant) perturbations; `sensitivity_analysis` reports outcome and cause changes, rebuilds perturbed models from scratch and raises `CausalLimit` instead of returning partial results.
- Probabilistic SCMs (C24): `jiminy.causal.probabilistic.ProbabilisticModel` pairs a finite SCM with a validated explicit prior and computes marginal, interventional and conditional counterfactual probabilities by exact enumeration; hand-computed forest-fire checks pass.
- Cyclic SCMs (C25): `jiminy.causal.temporal.CyclicModel` supports documented fixed-point semantics with `reject`/`fixed_point`/`unique`/`least_fixed_point` policies; exhaustive search and bounded iteration raise explicit limits instead of truncating; canonical 2-cycle and monotone-cycle examples tested.
- Normality (C26): `actual_causes(..., at_least_as_normal=...)` implements AC2+(a); the bogus-prevention example yields no cause under the incomparable ordering, while the default cause set is unchanged.
- Structure learning (C27): `jiminy.causal.learning.learn_model` learns a finite deterministic SCM from complete observations and a supplied topological order using exact minimal parent tables; the result is validated with `CausalModel.validate` and reproduces the data; non-deterministic/incomplete data and an insufficient `max_parents` raise `LearningError`; it makes no causality-from-correlation claim.
- First-order/relational (C29): `jiminy.causal.relational.FirstOrderCausalModel` grounds finite typed object domains and quantifier-free fluent templates into a validated propositional `CausalModel`; parameterised forest-fire and a two-parameter relation are tested, including actual causation on the grounded model; explicit `max_variables`/`max_equations` limits and overlapping-equation/schema errors are rejected.
- Packaging (A17): `.venv/bin/python -m pip install -e .` built the editable wheel and installed `jiminy-engine` 0.1.0; `import jiminy.causal, cli.causal_cli` succeeded; console scripts `jiminy-aspic` and `jiminy-causal` are declared.
- CI (A18): `.github/workflows/aspic.yml` now runs `pytest tests/test_aspic_*.py`, `pytest tests/test_causal_*.py`, the full suite and the benchmark; the local equivalents pass. A17/A18 are marked VERIFIED in `ASPIC_PLUS_ROADMAP.md`.
- CLI smoke: `.venv/bin/python -m cli.causal_cli --help` and `.venv/bin/python -m cli.aspic_cli --help` both print their subcommand sets.
- Differential reference agreement: random small models and literature examples.
- Negative verification tests: all detected.
- Audit-trail tamper detection: verified.

## 12. Assumptions and limitations

- Finite, deterministic, acyclic models only; discrete finite domains.
- Exhaustive search is exponential; limits raise errors, never partial results.
- Original (default) and updated Halpern–Pearl causation are implemented, plus
  an optional normality ordering (AC2+(a)); the modified HP definition, graded
  causality, sufficient causation and causal strength are not implemented.
- Responsibility is `1/(k+1)` for cause sets; the per-variable extension is a
  documented engineering choice.
- Blame requires an explicit epistemic state; no probability is invented.
- Structural sensitivity (`remove_edge`, `replace_equation`) is implemented in
  `jiminy.causal.sensitivity`; it is deterministic and not probabilistic.
- Probabilistic SCMs are a finite discrete extension with an explicit prior and
  exact enumeration; no continuous variables, sampling or parameter learning.
- Cyclic models are supported only through `jiminy.causal.temporal.CyclicModel`
  with fixed-point semantics; time-indexed/continuous temporal dynamics and delay
  equations are not implemented.
- Structure learning is limited to deterministic, complete data with a supplied
  topological order; it returns a minimal representation, not necessarily the
  true causal graph, and does not orient edges from observational data alone.
- First-order/relational models are an isolated layer with finite object domains
  and exhaustive grounding; no general first-order inference, unification,
  recursion, quantifiers, function symbols or open domains.
- Python-function equations cannot be statically checked for undeclared
  dependencies.
- Causal responsibility is not moral, legal or institutional responsibility.

## 13. Pending work


- Modified Halpern–Pearl definition, sufficient causation and causal strength.
- Richer epistemic states for blame.
- Empirical HRI study and comparison with external causal tools.

## 14. Research assessment

**Established results (used, not claimed as new):** SCMs, do-calculus,
counterfactuals, Halpern–Pearl causation, Chockler–Halpern responsibility/blame,
Dung/ASPIC+ semantics.

**Engineering contributions of this repository:** a finite deterministic causal
subsystem independent of the normative and ASPIC+ cores; minimal-`k` witness
selection; exact finite blame; independently verifiable causal explanations;
hash-chained audit trails; causal-to-ASPIC+ claim encoding that preserves the
distinction between causal mechanisms and argumentative conclusions; a
differential reference implementation.

**Hypotheses (not established):** that a formal account can relate structural
causal responsibility, norm compliance and argumentative justification for
autonomous decisions; that argumentative and structural counterfactuals can be
composed without collapsing the paradigms; that hash-chained provenance plus
independent verification provides meaningful accountability guarantees.

The counterfactual composition hypothesis is analysed in
`docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`. That note distinguishes
premise/rule-removal counterfactuals from `do`-counterfactuals, states restricted
composition conditions (H1–H4) as hypotheses, and explains why no composition
API is implemented: a naive API would conflate removing evidence with
intervening on a mechanism and would imply an unjustified equivalence.

**Open theoretical problems:** semantics and complexity of temporal/cyclic SCMs;
soundness/completeness of causal explanation verifiers; composition of
causal and argumentative counterfactuals; formal relationship between causal
responsibility and normative/legal responsibility; structure learning with
verification.

No scientific novelty is claimed without an appropriate literature review.
