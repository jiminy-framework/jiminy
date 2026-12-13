# Causal Reasoning Independent Audit — JIMINY

> **Superseded for status (Phase IV-B):** the audit findings remain the formal
> record; current counts are 386 passed, 0 skipped (see
> `JIMINY_PROJECT_STATUS.md`). Phase IV-B added independent certificate checks
> (`jiminy/causal/certificates.py`) and the verification taxonomy in
> `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.
>
> Independent formal audit of the optional causal subsystem (`jiminy/causal/`).
> This report treats the previous implementation report and roadmap as a set of
> claims to be verified, not as ground truth.
> Repository: `/home/odiseo/Projects/jiminyFramework/src/jiminy`
> Date: 2026-12-13
> Primary references: Pearl (2009) *Causality*; Halpern & Pearl (2005) *Causes
> and Explanations, Part I*; Halpern (2015) *A Modification of the Halpern–Pearl
> Definition of Causality* (arXiv:1505.00162, IJCAI 2015); Halpern (2016) *Actual
> Causality* (MIT Press); Chockler & Halpern (2004) *Responsibility and Blame: A
> Structural-Model Approach*; Halpern & Hitchcock (2015) *Graded Causation and
> Defaults*.

## 1. Executive summary

The causal subsystem is a **real, working, finite deterministic implementation**
with independent differential tests and a recomputation-based verifier. The core
semantics (SCM, do-operator, abduction, counterfactuals, Halpern–Pearl original
and updated causation, responsibility and blame) match the published definitions
for the documented finite fragment.

The audit found **one formal defect** and several documented limitations:

1. **`temporal.py` `least_fixed_point` could return an out-of-domain fixed
   point.** The policy iterated structural equations and returned the stabilised
   world without checking that every value lies in its variable's domain. An
   equation such as `Y = 2` over domain `{0,1}` was returned as `Y = 2`.
   **Corrected**: `least_fixed_point` now validates domain membership and raises
   `CyclicModelError` instead of returning an invalid world. A regression test
   was added (`test_least_fixed_point_rejects_out_of_domain_value`).

Everything else below was verified against the primary definitions, including
the exact quantifier structure of the updated Halpern–Pearl condition
(AC2(bu): for all `W' ⊆ W` **and** all `Z' ⊆ Z`), which was confirmed directly
from Halpern (2015), §2, and is implemented correctly.

**Classification: Category 4/5 — a verified finite deterministic causal
subsystem with explicit limitations.** It is not a general causal inference
engine: it is finite, discrete, deterministic (except the probabilistic layer,
which is finite and exact), acyclic in the core, and does not model continuous
variables, general first-order inference, or statistical causal discovery from
observational data.

## 2. Snapshot and baseline

| Field | Value |
|---|---|
| Git revision | `c746c76a6d7e06850789e692f174588ee3dc2dc4` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Python | 3.10.12; pytest 9.0.2 |
| Causal tests before audit | 121 passed, 3 skipped |
| Causal tests after audit | 122 passed, 3 skipped |
| Full suite after audit | 301 passed, 4 skipped (see `JIMINY_PROJECT_STATUS.md`) |

The previous report/roadmap claim "62 causal tests" and "215 full"; at audit
start the causal subset already had 121 passing tests and the full suite had 300.
Those counts are stale; this report uses the measured numbers.

## 3. Methodology

For each formal notion the audit:

1. identified the formal source and the exact variant;
2. located the implementation;
3. checked the implementation against the definition, paying attention to
   quantifiers, contingencies, minimality and witness selection;
4. constructed independent tests where the existing tests were not sufficient
   (differential against a from-scratch reading, and hand-computed values);
5. corrected discrepancies;
6. recorded the result.

The existing `tests/reference_causation.py` was treated as one data point, not
as ground truth; the updated Halpern–Pearl variant was checked directly against
the published definition.

## 4. Formal audit

### 4.1 Structural causal model definition

**Source.** Pearl (2009): `M = (V, E, U, f)`, finite variables with finite
domains, one deterministic structural equation per endogenous variable, acyclic
parent relation, unique topological evaluation.

**Implementation.** `jiminy/causal/model.py:262-611`. `Variable` requires a
non-empty finite domain; `StructuralEquation` requires exactly one of
`expression`/`function`; `CausalModel` rejects duplicate variables/equations,
validates parent existence, declared-parent/expression agreement, endogenous
variables having equations, and acyclicity via DFS topological sort.

**Findings.** Correct for the finite deterministic acyclic fragment. The
expression evaluator (`evaluate_expression`, `model.py:123-193`) is a restricted
AST interpreter: constants, names, unary/binary arithmetic, boolean operators,
comparisons and conditionals; no calls, attributes or subscripts. This is a
genuine safety restriction, not an attempt at sandboxing.

**Independent test.** `test_causal_model.py` plus the audit's hand checks. No
defect.

### 4.2 Endogenous and exogenous variables

**Source.** Exogenous variables are roots whose values are given by the
world/unit `u`; endogenous variables are determined by equations.

**Implementation.** `Variable.exogenous`; `CausalModel.exogenous` is the set of
flagged roots; `evaluate` requires exactly one value per exogenous variable and
recomputes every endogenous variable (`model.py:393-434`).

**Findings.** Correct. The model does not allow an exogenous variable to have an
equation and requires every non-exogenous variable to have one (`validate`).
`evaluate` accepts a legacy `context` argument but recomputes endogenous
variables, so `context` cannot override structural equations; this is documented
(`model.py:399-410`).

### 4.3 Structural equations

**Source.** Each endogenous variable has a deterministic function of its parents.

**Implementation.** `StructuralEquation` (`model.py:219-259`). Expression
equations are checked so that the set of names in the expression equals a subset
of the declared parents (`validate`, `model.py:309-328`): an expression may not
reference an undeclared parent. Function equations are not dependency-checked
(documented limitation; roadmap C02 next action).

**Findings.** Correct for expression equations. Function-equation dependency
checking is an explicit gap, not a silent error.

### 4.4 Intervention semantics (do-operator)

**Source.** Pearl (2009): `do(X=x)` replaces the equations of `X` by constants
and recomputes downstream variables; other mechanisms are undisturbed.

**Implementation.** `CausalModel.evaluate(..., interventions=...)`
(`model.py:393-434`): interventions are written into the environment and skipped
in the topological evaluation loop; domain membership is checked afterwards.

**Findings.** Correct. Upstream variables are unchanged; downstream variables are
recomputed. `do` is a thin wrapper over `evaluate`.

**Independent test.** Hand-computed forest fire: `do(L=0)` with `M=1` leaves
`F=1`; `do(L=0)` with `M=0` gives `F=0`. Passes.

### 4.5 Abduction

**Source.** Pearl's abduction–action–prediction recipe: enumerate exogenous
assignments consistent with the observations.

**Implementation.** `CausalModel.abduct` (`model.py:464-483`) enumerates the
finite exogenous product and keeps assignments whose evaluation matches every
observation; guarded by `limit` (`CausalLimit`).

**Findings.** Correct and exact for finite models. Two limitations:
(a) observation variable names are not validated — an unknown name silently
never matches (`world.get(name)`), producing a "no consistent assignment" error
rather than a clear one; (b) duplicate exogenous assignments in a prior are
allowed in `causes.blame` and their probabilities are summed (documented below).
These are ergonomics, not semantic defects.

### 4.6 Counterfactual evaluation

**Source.** Abduction over exogenous assignments, action (`do`), prediction;
multiple consistent worlds are reported without inventing probability.

**Implementation.** `CausalModel.counterfactual` (`model.py:485-522`). Returns
the abducted assignments, resulting worlds, queried values and a `unique` flag.

**Findings.** Correct. The `unique` flag compares `repr` of the values, which is
robust to unhashable values. No probability is invented in the deterministic
layer; the probabilistic layer supplies probabilities explicitly.

**Independent test.** Hand-computed forest fire counterfactual: with observation
`F=1`, `do(L=0)` gives `F=1`; unique. Passes.

### 4.7 Original Halpern–Pearl causation

**Source.** Halpern & Pearl (2005): AC1 (actual truth), AC2(a) (necessity under a
contingency `(x', w')`), AC2(b) (sufficiency: for all `Z' ⊆ Z`,
`[X←x, W←w', Z'←z*] φ`), AC3 (minimality).

**Implementation.** `jiminy/causal/causes.py:119-318`, `variant="original"`.

**Findings.** The implementation enumerates candidate cause sets, alternative
values `x'`, witness sets `W` and witness values `w'`; checks AC2(a) (outcome
false), then AC2(b) for all `Z' ⊆ Z` with `X` restored to `x`; then keeps only
minimal cause sets (no proper subset is a cause). This matches the definition.
The witness with the fewest changes is retained for responsibility.

**Independent test.** `tests/reference_causation.py` is a from-scratch
implementation of the same definition; differential tests agree on random small
models and literature examples. The audit re-derived the prisoner example
(Halpern 2016 Example 2.8.1) and confirmed the original definition makes `A` a
cause via witness `W={B,C}, w'=(B=1,C=0)`.

**Modeling choice (documented, not a defect).** `exclude_outcome=True` (default)
removes the outcome variable from the candidate/witness universe. This prevents
trivial witnesses that set the outcome directly; the outcome variable is
determined and setting it in AC2(b) is redundant. `exclude_outcome=False`
re-enables self-causation, as the tests demonstrate.

### 4.8 Updated Halpern–Pearl causation

**Source (primary, verified during this audit).** Halpern (2015),
arXiv:1505.00162, §2, AC2(bu): *"If `z⃗` is such that `(M,u) ⊨ Z⃗=z⃗`, then, for
all subsets `W'` of `W` and `Z'` of `Z`, we have `(M,u) ⊨ [X←x, W←w', W'←w*,
Z'←z*] φ`."* That is, the updated condition requires sufficiency for **every
subset of `W`** in addition to **every subset of `Z`**.

**Implementation.** `causes.py:253-289`, `variant="updated"`: for every
`W' ⊆ W` and every `Z' ⊆ Z`, it restores `W'` and `Z'` to their actual values,
sets `X` back to `x`, and requires the outcome. This is exactly AC2(bu).

**Findings.** Correct. This was the item most at risk of a quantifier error: a
naive "`W'`-only" reading (restore subsets of `W`, ignore `Z'`) is strictly
weaker. The audit constructed a model where the two readings differ
(`A = ¬X`, `B = X ∧ Y`, `O = A ∨ B`, actual `X=0, Y=1`) and confirmed the
implementation follows the published `W' ∧ Z'` condition: `Y` is **not** a cause
under the updated definition, whereas a `W'`-only reading would admit it via
`W={X}`. The new test
`test_updated_quantifier_structure_matches_primary_definition` pins this.

**Literature reproduction.** Example 2.8.1 (`D=(A∧B)∨C`, `A=1,B=0,C=1`): the
original definition makes `A` a cause; the updated definition does not. The
implementation reproduces both (`test_updated_definition_removes_conjunctive_cause`).

### 4.9 Minimality (AC3)

**Source.** No proper subset of `X` satisfies AC1 and AC2.

**Implementation.** `causes.py:311-317`: candidates are keyed by cause set; a
candidate is kept only if no candidate is a proper subset of it.

**Findings.** Correct. The reference implementation performs the same reduction
and the differential tests agree.

### 4.10 Normality constraints

**Source.** Halpern & Hitchcock (2015); Halpern (2016, §3.2), AC2+(a): the
witness world must be at least as normal as the actual world.

**Implementation.** `causes.py:243-246`: an optional `at_least_as_normal(witness,
actual)` predicate is applied to the AC2(a) witness world; `None` leaves the
cause set unchanged.

**Findings.** Correct. The audit re-ran the bogus-prevention example (Halpern
2016 Example 3.4.1): with a normality predicate that admits only worlds equal to
the actual world, the witness is rejected and no cause is returned
(`test_normality_removes_bogus_prevention_cause`). The predicate is an arbitrary
partial preorder supplied by the caller; graded causality is not implemented
(documented).

### 4.11 Chockler–Halpern responsibility

**Source.** Chockler & Halpern (2004): for a cause set `X=x`, degree of
responsibility `1/(k+1)`, where `k` is the minimal number of changes to the
witness set needed to make `X=x` critical.

**Implementation.** `CauseSet.responsibility = 1/(witness_changes+1)`
(`causes.py:80-83`); `actual_causes` retains the witness with the fewest changes
(`causes.py:205-308`); `cause_responsibility` returns it; `causal_responsibility`
is a documented per-variable extension: the maximum over minimal cause sets
containing the variable (`causes.py:342-366`).

**Findings.** The set-level responsibility matches the definition. Hand checks:
forest fire (each cause `1/2`), conjunctive fire (joint cause `1`), preemption
(Suzy `1`, Billy `0`). The per-variable extension is an engineering choice, not
the published set-level notion, and is labelled as such.

### 4.12 Epistemic blame

**Source.** Chockler & Halpern (2004); Halpern (2016, §5): blame is the expected
responsibility over an explicit epistemic state.

**Implementation.** `blame` (`causes.py:469-533`): validates the prior
(non-negative, sums to 1), iterates exogenous assignments, computes
responsibility where the outcome holds and 0 otherwise, and returns the expected
value plus per-assignment contributions.

**Findings.** Correct. Firing-squad hand check: with a uniform prior over which
marksman has live bullets, each marksman's blame is `1/n`. Prior validation
rejects malformed distributions (`test_blame_rejects_invalid_prior`).
Limitation: the prior is a finite distribution over exogenous assignments; it
does not model richer epistemic states or non-exogenous uncertainty.

### 4.13 Probabilistic causal models

**Source.** Pearl (2009): structural causal models with an explicit distribution
over exogenous variables; marginal, interventional and counterfactual
probabilities by exact enumeration.

**Implementation.** `jiminy/causal/probabilistic.py`: `ProbabilisticModel`
validates that the prior assigns exactly the exogenous variables, is
non-negative and sums to 1; `probability_of_outcome`,
`interventional_probability`, `counterfactual_probability` (conditions on the
observations, then applies the intervention and normalises) and
`probability_distribution`.

**Findings.** Correct for finite discrete models. The audit hand-computed the
forest-fire distribution: `P(F=1)=0.75`, `P(F=1 | do(L=0))=0.5`, and
`P(F=1 | F=1, do(L=0))=2/3`; all match. Zero-probability observations are
rejected explicitly. Limitation: no sampling, no continuous variables, no
parameter learning.

### 4.14 Cyclic model semantics

**Source.** No single published fixed-point semantics is imposed; the module
documents its policies. Fixed-point enumeration is exact; bounded synchronous
iteration is used only for `least_fixed_point`, which is a true least fixed point
only for monotone equations over ordered domains.

**Implementation.** `jiminy/causal/temporal.py`: `CyclicModel` with `cycles()`
and policies `reject`, `fixed_point`, `unique`, `least_fixed_point`. Enumeration
is guarded by `max_assignments`; iteration by `max_iterations`; non-convergence
and ambiguity raise instead of truncating.

**Findings — DEFECT FOUND AND CORRECTED.** The `least_fixed_point` path computed
`new_world` and returned it when `new_world == current` **without validating
domain membership**. A model with `Y ∈ {0,1}` and equation `Y = 2` returned
`Y = 2`. Corrected by adding `_check_world_domains` and calling it after every
iteration (`temporal.py`); an out-of-domain value now raises `CyclicModelError`.
Regression test `test_least_fixed_point_rejects_out_of_domain_value` added.

Remaining limitations (documented, not defects): `least_fixed_point` assumes
comparable domain values and monotone equations for the least-fixed-point
reading; `cycles()` reports cycles found by DFS and is not a canonical simple-
cycle enumeration; time-indexed variables and delay equations are out of scope.

### 4.15 Relational grounding

**Source.** Finite relational/first-order causal schemas grounded to a
propositional SCM; typed finite object domains, quantifier-free templates.

**Implementation.** `jiminy/causal/relational.py`: `ObjectDomain`,
`RelationalVariable`, `RelationalTerm`, `RelationalEquation`,
`FirstOrderCausalModel.ground`. Grounding enumerates all object assignments,
renames fluent terms to stable identifiers, rejects overlapping equations,
grounds expressions via a restricted AST transform, validates the grounded model
with `CausalModel.validate`, and is guarded by `max_variables`/`max_equations`.

**Findings.** Correct for the documented fragment. The audit hand-built a
parameterised disjunctive fire over `{alice,bob}` and confirmed the grounded
graph (`Dropped_alice -> Fire_alice`, `Dropped_bob -> Fire_bob`) and evaluation.
Limitations (documented): no general first-order inference, unification,
recursion, quantifiers, function symbols, equality over objects, or open domains;
no relational structure learning.

### 4.16 Structure learning

**Source.** Not a causality-from-correlation method. The module learns *a*
minimal deterministic representation from complete observations given a
supplied topological order.

**Implementation.** `jiminy/causal/learning.py`: `learn_model` validates inputs
(permutation order, domains, completeness), searches parent sets in increasing
size, builds an exact lookup table, requires the table to cover every parent
combination (total function), and validates the resulting model.

**Findings.** Correct for its stated assumptions. The audit hand-checked a chain
`A -> B` learned as `B = A`. Limitations (documented and correct): the supplied
order must be justified by domain knowledge or interventions; the learner
returns *a* minimal representation, not necessarily the true causal graph; it
never infers edge orientation from observational data; non-deterministic or
incomplete data raises instead of imputing.

### 4.17 Causal explanation verification

**Source.** Explanation generation must be distinguishable from verification;
the verifier must not trust a claimed `verified` flag.

**Implementation.** `jiminy/causal/verification.py`: `verify_model`,
`verify_intervention`, `verify_counterfactual`, `verify_actual_causes`,
`verify_responsibility`, `verify_blame`, `verify_causal_explanation`. The
explanation verifier recomputes the model hash, graph, actual world, outcome,
intervention, counterfactual, causes, witness changes, cause responsibility,
per-variable responsibility and blame from the model.

**Findings.** Correct in behaviour: it recomputes from the model rather than
trusting claimed values, and negative tests detect manipulated hashes, graphs,
outcomes, interventions, counterfactuals, causes, witnesses, responsibility and
blame. **Independence caveat:** the verifier calls the same `actual_causes`
implementation it is checking, so it is *recomputation-based*, not
*independent-reference-based*, for causation. The genuine independence comes
from `tests/reference_causation.py` (differential testing) and from the audit's
from-scratch checks. This distinction is recorded as a limitation and should be
preserved: verification establishes internal consistency with the model, not
agreement with an external oracle.

## 5. Defects found and corrections

| # | Location | Defect | Correction | Test |
|---|---|---|---|---|
| 1 | `causal/temporal.py` `least_fixed_point` | Returned a stabilised world without domain validation (e.g. `Y=2` over `{0,1}`) | Added `_check_world_domains`; raise `CyclicModelError` on out-of-domain values | `test_least_fixed_point_rejects_out_of_domain_value` |

No other formal defect was found in the core semantics. The updated
Halpern–Pearl quantifier structure was confirmed correct against the primary
source.

## 6. Independent tests added / strengthened

- `test_least_fixed_point_rejects_out_of_domain_value` (new) — regression for
  the temporal defect.
- `test_updated_quantifier_structure_matches_primary_definition` (new) — pins
  the `W' ∧ Z'` reading of AC2(bu) from Halpern (2015).
- Audit hand-computed checks (not committed as tests, but recorded here):
  probabilistic forest fire (`0.75`, `0.5`, `2/3`), relational grounding,
  learning chain, responsibility/blame.

Existing differential and negative tests were reviewed and retained:
`tests/reference_causation.py`, `test_causal_reference.py`,
`test_causal_verification.py` (16 tests), `test_causal_external.py` (optional
external tool, 3 skipped without `causalgraphicalmodels`).

## 7. Documented limitations and open questions

- **Finite and discrete only.** No continuous variables, no sampling, no
  parameter learning.
- **Deterministic core.** Probabilities require an explicit prior.
- **Acyclic core.** Cyclic models use documented fixed-point policies; there is
  no published single semantics for cyclic SCMs adopted here.
- **Function equations** are not dependency-checked against declared parents.
- **`exclude_outcome=True`** is a modeling choice; self-causation requires
  `exclude_outcome=False`.
- **Per-variable responsibility** is an engineering extension (maximum over
  containing causes), not the published set-level definition.
- **Blame** is relative to a finite prior over exogenous assignments; not moral,
  legal or institutional blame.
- **Verification** is recomputation-based; differential testing against an
  independent reference is the source of external agreement.
- **Relational layer** is a finite grounding layer, not general first-order
  inference.
- **Learning** requires a supplied topological order; it does not discover
  causality from correlation.
- **Causal→ASPIC+ bridge** (`aspic_bridge.py`) is a pragmatic encoding; no
  formal correspondence is claimed (see `docs/ASPIC_CAUSAL_INTEGRATION.md`).
- **`merge_theories`** may raise if the two theories place the same literal in
  an axiom and an ordinary premise (documented merge limitation).
- **`causal_literal` sanitisation** can in principle collapse two distinct
  values to the same literal (e.g. spaces vs underscores); values are normally
  numeric/boolean. Flagged for future hardening.

## 8. Open research questions (not resolved here)

- A precise correspondence between structural mechanisms and ASPIC+ rules
  (related to A23 and C32).
- Soundness of composing argumentative and structural counterfactuals (C32).
- A semantics for intervention-context literals provably faithful to the
  do-operator.
- Graded causality beyond the optional normality predicate.
- Richer epistemic states for blame.
- Empirical validation of causal explanations (C33, blocked).

## 9. Status summary

| Item | Status |
|---|---|
| SCM definition | VERIFIED |
| Endogenous/exogenous | VERIFIED |
| Structural equations | VERIFIED (function-equation dependency check documented gap) |
| Intervention (do) | VERIFIED |
| Abduction | VERIFIED |
| Counterfactual evaluation | VERIFIED |
| Original HP causation | VERIFIED |
| Updated HP causation (AC2(bu)) | VERIFIED against primary source |
| Minimality (AC3) | VERIFIED |
| Normality constraints | VERIFIED (optional predicate) |
| Chockler–Halpern responsibility | VERIFIED (set-level); per-variable extension documented |
| Epistemic blame | VERIFIED (finite prior) |
| Probabilistic models | VERIFIED (finite, exact) |
| Cyclic models | VERIFIED after correction; documented policy limitations |
| Relational grounding | VERIFIED for documented fragment |
| Structure learning | VERIFIED for documented assumptions |
| Explanation verification | VERIFIED (recomputation-based; independence caveat) |

**Final classification: Category 4/5 — corrected and extended finite causal
subsystem with explicit limitations.** The core is formally verified for the
documented fragment; the remaining work is integration, composition, richer
semantics and empirical validation, not repair of the core.
