# Causal Reasoning Development Roadmap

> **Superseded for status (Phase IV-B):** current status and verified counts are
> in `JIMINY_PROJECT_STATUS.md` and `JIMINY_MASTER_ROADMAP.md`. The test counts
> in this historical roadmap are stale. C32 now has a separated query interface
> (`jiminy/causal/coordination.py`); no composed semantics is claimed.
>
> Machine-readable task table. States: TODO, IN_PROGRESS, IMPLEMENTED, VERIFIED,
> FAILED, BLOCKED, EXPERIMENTAL, DEFERRED.
> Implementation and independent verification are distinguished.
>
> Ordered execution plan for the remaining tasks (for a new opencode session):
> `docs/superpowers/plans/2026-12-12-causal-reasoning-phase-iii.md`.

| ID | Task | Priority | Status | Dependencies | Files | Acceptance criteria | Tests | Evidence | Next action |
|---|---|---|---|---|---|---|---|---|---|
| C01 | Finite deterministic SCM core | P0 | VERIFIED | none | `jiminy/causal/model.py` | Variables, domains, equations, DAG validation, topological evaluation | `test_causal_model.py` | 62 causal tests pass | Maintain regression tests |
| C02 | Expression safety and parent consistency | P0 | VERIFIED | C01 | `jiminy/causal/model.py` | Restricted AST evaluator; equation references only declared parents; unknown/undeclared rejected | `test_causal_model.py::test_equation_must_only_reference_declared_parents` | Tests pass | Extend to function-equation dependency checks if feasible |
| C03 | Evaluation and do-operator | P0 | VERIFIED | C01 | `jiminy/causal/model.py` | Interventions override equations; upstream unchanged; domains checked | `test_causal_model.py::test_evaluate_and_interventions` | Tests pass | Add more intervention tests |
| C04 | Abduction and counterfactuals | P0 | VERIFIED | C01 | `jiminy/causal/model.py` | Exact finite abduction; multiple worlds reported; `unique` flag; explicit limit | `test_causal_model.py::test_counterfactual_with_abduction` | Tests pass | Add counterfactual probability (research) |
| C05 | Halpern–Pearl actual causation | P0 | VERIFIED | C04 | `jiminy/causal/causes.py` | AC1–AC3; minimal cause sets; exhaustive finite search; limits | `test_causal_causes.py`, `test_causal_reference.py` | Differential reference agreement | Add updated HP variant |
| C06 | Chockler–Halpern responsibility `1/(k+1)` | P0 | VERIFIED | C05 | `jiminy/causal/causes.py` | Minimal-`k` witness; forest fire `1/2`, conjunctive `1`, preemption `1/0` | `test_causal_causes.py` | Tests pass | Add voting examples |
| C07 | Per-variable responsibility extension | P1 | VERIFIED | C06 | `jiminy/causal/causes.py` | Maximum over containing minimal causes; documented extension | `test_causal_causes.py`, `test_causal_verification.py` | Tests pass | Document in API reference |
| C08 | Chockler–Halpern blame with explicit prior | P0 | VERIFIED | C06 | `jiminy/causal/causes.py` | Expected responsibility; prior validated; firing squad `1/n` | `test_causal_causes.py::test_blame_is_expected_responsibility_under_prior` | Tests pass | Support richer epistemic states |
| C09 | Minimal causal explanations | P1 | VERIFIED | C05 | `jiminy/causal/causes.py` | Each cause with witness, counterfactual setting, responsibility | `test_causal_causes.py` | Tests pass | Add narrative rendering |
| C10 | Intervention sensitivity | P1 | VERIFIED | C03 | `jiminy/causal/causes.py` | Single-variable intervention effects; explicit non-probabilistic note | `test_causal_cli.py` | Tests pass | Maintain regression tests |
| C11 | Serialization and visualization | P1 | VERIFIED | C01 | `jiminy/causal/model.py`, `cli/causal_cli.py` | JSON round-trip, hash, DOT export | `test_causal_model.py::test_serialization_roundtrip_and_dot` | Tests pass | Add richer DOT labels |
| C12 | Independent verification procedures | P0 | VERIFIED | C05–C08 | `jiminy/causal/verification.py` | Recompute model/intervention/counterfactual/causes/responsibility/blame/explanation | `test_causal_verification.py` | Tests pass | Extend to narrative consistency |
| C13 | Negative verification tests | P0 | VERIFIED | C12 | `tests/test_causal_verification.py` | Detect wrong hash, graph, outcome, intervention, counterfactual, cause, witness changes, responsibility, blame | 11+ verifier tests | Tests pass | Add adversarial cases |
| C14 | Differential reference implementation | P0 | VERIFIED | C05–C06 | `tests/reference_causation.py`, `tests/test_causal_reference.py` | Agreement on random small models and literature examples | Differential tests | Tests pass | Extend to larger random models |
| C15 | Causal→ASPIC+ claim bridge | P1 | VERIFIED | C05 | `jiminy/causal/aspic_bridge.py` | Observed/intervention/counterfactual/cause claims; competing claims contrary; cause claims complementary | `test_causal_integration.py` | Tests pass | Formal correspondence study |
| C16 | Theory merge with preference remapping | P1 | VERIFIED | C15 | `jiminy/causal/aspic_bridge.py` | Rename collisions; preferences remapped; contrariness unioned | `test_causal_integration.py::test_merge_theories_remaps_second_rule_preferences` | Tests pass | Validate on larger theories |
| C17 | Normative action evaluation and ranking | P1 | VERIFIED | C03 | `jiminy/causal/normative.py` | Causal prediction then JIMINY evaluation; deterministic heuristic ranking | `test_causal_integration.py::test_action_evaluation_and_ranking` | Tests pass | Compare with normative theory |
| C18 | Decision provenance and hash-chained audit trail | P0 | VERIFIED | C17 | `jiminy/causal/normative.py` | Append-only, previous/record hashes, chain verification, tamper detection | `test_causal_integration.py::test_audit_trail_serialization` | Tests pass | Consider external anchoring |
| C19 | Event reconstruction | P1 | VERIFIED | C18 | `jiminy/causal/normative.py` | Lossless projection of recorded fields | `test_causal_integration.py` | Tests pass | Add timeline rendering |
| C20 | Accountability report | P1 | VERIFIED | C06, C17 | `jiminy/causal/normative.py` | Combine responsibility, norms, stakeholders, ranked actions; explicit assumptions | `test_causal_integration.py::test_accountability_report_separates_causal_and_normative` | Tests pass | Add institutional-responsibility layer (research) |
| C21 | Reproducible scenarios | P1 | VERIFIED | C01–C08 | `scenarios/causal/`, `tests/test_causal_scenarios.py` | Forest fire, preemption, obstacle avoidance, sensor failure, HRI handover | 6 scenario tests | Tests pass | Add more HRI/overdetermination variants |
| C22 | CLI | P1 | VERIFIED | C01–C13 | `cli/causal_cli.py` | validate/evaluate/do/counterfactual/causes/explain/sensitivity/verify/export | `test_causal_cli.py` | Tests pass | Add blame command with prior file |
| C23 | Updated Halpern–Pearl definition | P2 | VERIFIED | C05 | `jiminy/causal/causes.py` | Implement updated HP contingency conditions | `test_causal_causes.py::test_updated_definition_removes_conjunctive_cause`, `test_causal_reference.py::test_updated_variant_agrees_with_reference` | `variant="updated"` (AC2(bu), Halpern 2016) reproduces Example 2.8.1 and agrees with an independent updated reference | Maintain differential tests |
| C24 | Probabilistic SCMs | P2 | VERIFIED | C04 | `jiminy/causal/probabilistic.py` | Counterfactual probabilities with explicit distributions | `tests/test_causal_probabilistic.py` | `ProbabilisticModel`: validated finite prior (exogenous coverage, non-negative, sums to 1), marginal/interventional/counterfactual probabilities by exact enumeration, zero-probability observations rejected, `max_worlds` → `CausalLimit`; hand-computed forest-fire checks pass | Extend to sampling/continuous models if needed |
| C25 | Temporal and cyclic SCMs | P2 | VERIFIED | C01 | `jiminy/causal/temporal.py` | Documented fixed-point semantics; cycle handling | `tests/test_causal_temporal.py` | `CyclicModel` with `cycles()`, policies `reject`/`fixed_point`/`unique`/`least_fixed_point`; exhaustive fixed-point search and bounded iteration raise `TemporalLimit`/`AmbiguousFixedPointError` instead of truncating; canonical 2-cycle (two fixed points) and monotone cycle (least fixed point) tested | Add time-indexed variables if needed |
| C26 | Extended causal models with normality | P2 | VERIFIED | C05 | `jiminy/causal/causes.py` | Normality orderings in AC2 | `test_causal_causes.py::test_normality_removes_bogus_prevention_cause`, `test_normality_keeps_causes_when_witness_is_normal` | Optional `at_least_as_normal(witness, actual)` implements AC2+(a) (Halpern & Hitchcock 2015); reproduces the bogus-prevention result (no cause) and leaves the default unchanged; hand-computed | Graded causality not implemented |
| C27 | Structure learning | P3 | VERIFIED | C01 | `jiminy/causal/learning.py` | Learn graph/equations from data with validation | `test_causal_learning.py` (10 tests) | Limited exact table learner: deterministic complete data + supplied topological order; minimal parent sets; validates with `CausalModel.validate`; non-deterministic/incomplete data and insufficient `max_parents` raise `LearningError`; synthetic disjunctive-fire/chain ground truth | No causality from correlation; no constraint-based/score-based learning; no edge orientation from observational data |
| C28 | External causal tool differential testing | P2 | VERIFIED | C14 | `tests/test_causal_external.py` | Agreement with an external SCM/causality tool | `tests/test_causal_external.py` | `causalgraphicalmodels` (isolated `/tmp/cgmenv`): evaluation and intervention agree on disjunctive/conjunctive fire and a chain; the tool has no counterfactual/actual-cause API, so those are not compared | Add a tool with actual-causation support for full coverage |
| C29 | First-order/relational causal models | P3 | VERIFIED | C01 | `jiminy/causal/relational.py` | Terms, grounding, limits | `test_causal_relational.py` (13 tests) | Isolated finite relational layer: typed object domains, fluent schemas, quantifier-free templates, exhaustive grounding to a validated `CausalModel`, explicit `max_variables`/`max_equations` limits; parameterised forest-fire and two-parameter relation; schema/grounding errors and overlapping-equation rejection | No general first-order inference, unification, recursion, quantifiers, function symbols or open domains; no relational structure learning |
| C30 | HRI reproducible scenario | P2 | VERIFIED | C21 | `scenarios/causal/hri_handover.json` | HRI handover with preventive interventions and responsibility | `test_causal_scenarios.py::test_hri_handover_preventive_interventions` | Test passes | Empirical user study is separate (C33) |
| C33 | Empirical HRI user study | P3 | BLOCKED | C30 | `docs/HRI_EVALUATION.md`, `scenarios/causal/hri_*` | Recorded human-subject results | `test_causal_scenarios.py::test_hri_handover_emergency_stop`, `test_hri_shared_space_barrier` | Protocol documented; two additional verified HRI scenarios added; **no human-subject data collected** (requires ethics approval/participants) | Run the study with IRB approval |
| C31 | Formal sensitivity analysis of the model | P2 | VERIFIED | C10 | `jiminy/causal/sensitivity.py` | Sensitivity to graph/equation changes with formal semantics | `tests/test_causal_sensitivity.py` | `remove_edge` (parent fixed at actual value) and `replace_equation` (constant) perturbations; `sensitivity_analysis` reports outcome/cause changes; explicit limits; input unchanged | Extend with multi-perturbation composition |
| C32 | Argumentative vs structural counterfactual composition | P3 | TODO | C15 | `docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md` | Formal account preserving both paradigms | none (no API added) | Design note distinguishes premise-removal vs do-counterfactuals; composition conditions H1–H4 are hypotheses; no API implemented (would imply unjustified equivalence) | Formalise a restricted correspondence or delimit impossibility (A23) |

## Status summary

- **VERIFIED:** C01–C29, C30, C31.
- **TODO:** C32.
- **BLOCKED:** C33 (no human-subject data; protocol documented).

## Next actions

Packaging/CI verified (A17/A18, tracked in `ASPIC_PLUS_ROADMAP.md`):
`pip install -e .` succeeds, `jiminy.causal`/`cli.causal_cli` import, the
workflow runs ASPIC+/causal tests and the full suite, local equivalents pass.

1. Add a `blame` CLI command reading a prior JSON file (C22 extension).
2. Investigate the composition of argumentative and structural counterfactuals
   (C32) after a literature review.
3. Run the HRI study with ethics approval and collect data (C33; protocol in
   `docs/HRI_EVALUATION.md`).
