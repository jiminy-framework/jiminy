# JIMINY Project Status — Consolidated Source of Truth

> Phase V (unified architecture, explainability and visualization).
> This document is the **consolidated source of truth** for the current state of
> the repository. Previous reports are preserved as historical engineering
> records (see §7). They are *claims*, not ground truth, and several of their
> numbers are stale; this document supersedes them for status purposes.

## 1. Snapshot metadata

| Field | Value |
|---|---|
| Repository | `/home/odiseo/Projects/jiminyFramework/src/jiminy` |
| Git revision (base) | `c746c76a6d7e06850789e692f174588ee3dc2dc4` |
| Executed-code SHA-256 | `8f137a8dc1d8513f89d0e36612aa65e71ac5c2ba52155c547034077f9d058585` (169 files) |
| Source-tree SHA-256 | `35b19428fbcb68a1d56e595608605f618e363b784b52ac9e719291148ad5416d` (175 files) |
| Release | `v0.2.0-phase-v` (annotated tag); manifest `docs/JIMINY_RELEASE_MANIFEST.json` |
| Release commit | recorded in the annotated tag `v0.2.0-phase-v` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Working tree | Dirty: Phase IV/IV-B deliverables, Phase V deliverables, and pre-existing user files (`Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`). No commit or push was performed. |
| Python | 3.10.12 |
| pytest | 9.0.2 |
| Platform | Linux `odiseoBot` 6.8.0-149-generic, x86_64 (Ubuntu 22.04 base) |
| Package | `jiminy-engine` 0.1.0 (`pyproject.toml`, authoritative) |
| Install | editable (`jiminy_engine.egg-info/` present) |
| Optional deps installed for verification | `python-sat` 1.9.dev27, `causalgraphicalmodels` 0.0.4, `numpy` 2.2.6, `graphviz`, `matplotlib` |
| Assessment date | 2026-12-13 |

## 2. Exact test results

Command: `.venv/bin/python -m pytest -q`

```
496 passed in ~61 s
```

There are **no skipped tests** in the current environment because the optional
dependencies used by the previously skipped tests are installed. In an
environment without them, the optional tests skip explicitly (they do not fail
silently).

Phase V added 89 tests on top of the Phase IV-B 407:

| Area | Tests | Result |
|---|---|---|
| Phase IV-B baseline (engine, ASPIC+, causal, decision, end-to-end, ROS 2, TUI) | 407 | 407 passed |
| Unified explanation schema (`test_explanation_schema.py`) | 15 | 15 passed |
| Unified visualization (`test_visualization_graph.py`) | 17 | 17 passed |
| Scenario schema and runner (`test_scenario_schema.py`) | 27 | 27 passed |
| Scenario reports (`test_scenario_reports.py`) | 4 | 4 passed |
| Evaluation harness (`test_evaluation_harness.py`) | 8 | 8 passed |
| Consolidated CLI (`test_cli_main.py`) | 18 | 18 passed |
| **Total** | **496** | **496 passed, 0 skipped** |

Per-subsystem results for the inherited suite are unchanged: original JIMINY
engine 70, ASPIC+ 148, causal core 136, decision/replay 13, counterfactual
coordination/query 11, end-to-end scenarios 17, ROS 2 adapter 5, TUI 7.

Phase IV-B added 65 tests:

- 16 engineering-defect regression tests (`test_phase_ivb_regressions.py`);
- 21 review-pass regression tests (`test_phase_ivb_review_regressions.py`);
- 10 causal certificate tests (`test_causal_certificates.py`);
- 5 ASPIC+ certificate tests (`test_aspic_certificates.py`);
- 3 exhaustive correspondence tests (`test_aspic_correspondence_exhaustive.py`);
- 9 separated counterfactual query tests (`test_counterfactual_query_interface.py`);
- 1 end-to-end ASPIC+/explanation-verification test.

Installing the optional dependencies turned the 4 previously skipped tests into
passing tests (`test_causal_external.py` × 3, `test_aspic_backends.py` × 1).

### 2.2 Review-pass corrections

An independent review of the Phase IV-B changes found and corrected additional
defects, each with a regression test:

- `merge_theories` renamed every second-theory rule (losing undercut attacks),
  did not remap contrariness/preferences consistently, and discarded input
  metadata. It now renames only real collisions (including first-theory rules
  colliding with second-theory literals), remaps references, and preserves
  metadata.
- Literal/context canonicalisation distinguished lists from tuples, and claim
  IDs now use the injective encoding (distinct evidence axioms).
- Causal certificate verifiers now reject self-causes under
  `exclude_outcome=True`, cause certificates that do not contain the claimed
  responsibility variable, unknown intervention/counterfactual queries, and
  unknown blame variables; `verify_causes_complete` defaults a `None` outcome
  to the actual value; certificate builders align unsorted variables/values and
  support function-equation models via a structural fingerprint.
- ASPIC+ certificate verifiers now check the claimed `top_rule`, require the
  defeat's rebut mode to match the attack certificate, and require a credulous
  acceptance certificate to include an extension witness.
- `check_monotone` requires a total order on every endogenous domain and
  `require_monotone` checks the precondition before iteration.
- `abduct` propagates model errors instead of silently skipping invalid
  exogenous assignments.

### 2.1 Test-count inconsistencies (corrected here)

| Source | Claimed | Actual (this snapshot) |
|---|---|---|
| `ASPIC_PLUS_IMPLEMENTATION_REPORT.md` | 153 passing (89 original + 64) | ASPIC+ 148; original 49 |
| `ASPIC_PLUS_ROADMAP.md` A01/A18 | "153 tests pass"; "215 full" | 148 ASPIC+; 407 full |
| `CAUSAL_REASONING_IMPLEMENTATION_REPORT.md` | 62 causal; 215 full | 136 causal; 407 full |
| `CAUSAL_REASONING_ROADMAP.md` | "62 causal tests pass" | 136 causal |
| `CAUSAL_REASONING_INDEPENDENT_AUDIT.md` | 301 full at audit start | 407 full now |

The reports describe earlier phases (89 → 153 → 215 → 301 → 338 → 386 → 407). The
roadmap evidence columns are stale and must not be quoted as current counts.

## 3. Repository inventory

### 3.1 Reasoning core

| Path | Responsibility | Status |
|---|---|---|
| `jiminy/engine.py` | `Jiminy` engine: argument generation, attack, priority/Dung semantics, explanations | Stable |
| `jiminy/norms.py` | `Norm(body, head, tau, stakeholder, id)`, `tau ∈ {c,r,p}` | Stable |
| `jiminy/arguments.py` | `Argument(premises, conclusion, origin_norm)` | Stable |
| `jiminy/yaml_loader.py` | Scenario loading | Stable |
| `jiminy/__init__.py` | Public exports; `__version__ = "0.1.0"` | Stable |

### 3.2 ASPIC+ subsystem (`jiminy/aspic/`)

| Module | Responsibility |
|---|---|
| `language.py` | Literals, contrariness (classical negation built in) |
| `theory.py` | KB, rules, transposition closure, theory, postulates |
| `arguments.py` | Recursive argument construction, cycle diagnostics |
| `attacks.py` | Undermine/rebut/undercut, defeat via preferences |
| `preferences.py` | Elitist/democratic set comparison |
| `semantics.py` | Dung semantics |
| `explanations.py` | Explanations + independent verifier + sensitivity |
| `certificates.py` | **New (IV-B)**: independent argument/attack/defeat/extension/acceptance certificates |
| `backends.py` | Native backtracking, optional SAT |
| `first_order.py` | Optional ground first-order layer (isolated) |
| `integration.py` | JIMINY→ASPIC+ adapter with policies + diagnostics |
| `serialization.py` | JSON/DOT export |
| `__init__.py` | Public exports |

`A22` (quotient cycle) and `A23` (restricted correspondence) remain
EXPERIMENTAL; A23 now has exhaustive checks and a refuted general case (§5).

### 3.3 Causal subsystem (`jiminy/causal/`)

| Module | Responsibility |
|---|---|
| `model.py` | Finite deterministic acyclic SCM, do, abduction, counterfactuals, serialization |
| `causes.py` | Halpern–Pearl actual causation, normality, responsibility, blame, sensitivity |
| `certificates.py` | **New (IV-B)**: independent witness/completeness/responsibility/blame certificates |
| `verification.py` | Recomputation-based verification + independent witness checks |
| `probabilistic.py` | Finite probabilistic SCM, exact enumeration |
| `temporal.py` | Cyclic models, fixed-point policies; monotonicity precondition check |
| `relational.py` | Finite relational/first-order grounding layer |
| `learning.py` | Limited exact table learner |
| `sensitivity.py` | Structural perturbation sensitivity |
| `normative.py` | Causal→JIMINY action evaluation, provenance, `AuditTrail`, replay |
| `aspic_bridge.py` | Causal claims → ASPIC+ theory, injective literal encoding, theory merge |
| `coordination.py` | Two-step coordination + **separated counterfactual query interface (C32)** |
| `__init__.py` | Public exports |

`C32` now has a separated query interface; a *composed* semantics is still not
claimed. `C33` (HRI study) remains BLOCKED.

### 3.4 Interfaces and scripts

| Path | Purpose | Status |
|---|---|---|
| `cli/jiminy_cli.py` | Main scenario CLI | Present, **not** a `[project.scripts]` entry; executes at import (technical debt) |
| `cli/aspic_cli.py`, `cli/causal_cli.py` | ASPIC+/causal CLIs | Entry points declared |
| `jiminy/decision/` | Optional decision engine | Implemented, 13 tests |
| `jiminy/end_to_end.py` | End-to-end scenario harness (now includes ASPIC+ analysis and explanation verification) | Implemented, 17 tests |
| `jiminy/ros2_adapter.py` | Isolated ROS 2 translation layer | Implemented, 5 tests |
| `scripts/verify_aspic_correspondence.py` | **New (IV-B)**: reproducible exhaustive A23 check | Implemented |
| `scripts/benchmark_aspic.py` | Reproducible ASPIC+ benchmark | Implemented |
| `tui/` | Textual TUI | Implemented, 7 tests |

### 3.5 Documentation

Root reports (historical, see §7): `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`,
`ASPIC_PLUS_INDEPENDENT_AUDIT.md`, `ASPIC_PLUS_ROADMAP.md`,
`CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`,
`CAUSAL_REASONING_INDEPENDENT_AUDIT.md`, `CAUSAL_REASONING_ROADMAP.md`.

`docs/`: `ASPIC_PLUS.md`, `CAUSAL_REASONING.md`, `JAIR_SEMANTICS.md`,
`JIMINY_ASPIC_RELATIONSHIP.md`, `JIMINY_ASPIC_CORRESPONDENCE.md`,
`JIMINY_FORMAL_INTEGRATION.md`, `ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`,
`JIMINY_VERIFICATION_ARCHITECTURE.md` (**new**), `JIMINY_ARCHITECTURE.md`,
`JIMINY_DECISION_MODEL.md`, `JIMINY_EXPLANATION_MODEL.md`,
`JIMINY_ACCOUNTABILITY_MODEL.md`, `JIMINY_EXPERIMENTAL_PROTOCOL.md`,
`JIMINY_RESEARCH_POSITIONING.md`, `JIMINY_ROS2_INTEGRATION.md`,
`ACCOUNTABILITY_MODEL.md`, `HRI_EVALUATION.md`.

Persistent deliverables added in Phase IV-B: `JIMINY_PHASE_IVB_REPORT.md`,
`docs/JIMINY_VERIFICATION_ARCHITECTURE.md`,
`docs/JIMINY_REQUIREMENTS_MATRIX.csv`.

### 3.6 Phase V layers

| Path | Responsibility | Status |
|---|---|---|
| `jiminy/explanation/` | versioned explanation schema, builders, verification, rendering, migration | Implemented, 15 tests |
| `jiminy/visualization/graph.py` | unified `ReasoningGraph`, visual grammar, DOT/JSON/Mermaid/SVG/PNG backends | Implemented, 17 tests |
| `jiminy/visualization/views.py` | twelve visualization views | Implemented, 17 tests |
| `jiminy/scenario/` | versioned scenario schema, loader, runner, report generation | Implemented, 31 tests |
| `jiminy/evaluation/` | C0–C5 ablation harness, seeds, environment, timing/memory, JSON/CSV | Implemented, 8 tests |
| `cli/main.py` | consolidated CLI with `main()` and subcommands | Implemented, 17 tests |
| `scenarios/phase_v/` | ten persisted end-to-end scenario files | Implemented |
| `.github/workflows/phase_v.yml` | minimal/full/optional/visualization/scenario/package CI jobs | Defined; remote run not observed |

Phase V persistent deliverables: `JIMINY_PHASE_V_REPORT.md`,
`docs/JIMINY_EXPLANATION_SCHEMA.md`,
`docs/JIMINY_VISUALIZATION_ARCHITECTURE.md`,
`docs/JIMINY_VISUAL_GRAMMAR.md`,
`docs/JIMINY_SCENARIO_SCHEMA.md`, `docs/JIMINY_CLI.md`.

## 4. Functionality classification

### 4.1 Implemented and independently verified

- JIMINY engine semantics (loader, constitutive closure, conflicts, priority/
  grounded/preferred/stable/naive/jiminy, explanations).
- ASPIC+ formal core: contrariness direction, classical negation,
  preference-independent contrary attacks, elitist set comparison, independent
  Dung reference evaluator, transposition closure, explanation verifier,
  backends (native + optional SAT), CLI, packaging, CI, benchmark.
- Causal core: SCM validation, do-operator, exact abduction, counterfactual
  evaluation, HP original and updated causation, normality,
  Chockler–Halpern responsibility and blame, independent verification with
  negative tests.
- **Phase IV-B certificate layer**: independent positive-witness checks for
  argument derivations, attacks, defeats, extension membership, credulous
  acceptance, interventions, counterfactuals, AC1/AC2(a)/AC2(b), responsibility
  and blame; completeness/minimality by bounded exhaustive recomputation.

### 4.2 Implemented, tested, but not independently audited

- `causal/probabilistic.py`, `causal/temporal.py`, `causal/relational.py`,
  `causal/learning.py`, `causal/sensitivity.py`, `causal/normative.py`,
  `causal/aspic_bridge.py` (unit/differential tests; no independent formal
  audit beyond the Phase IV causal audit).

### 4.3 Experimental

- ASPIC+ `A22` quotient cycle approximation.
- ASPIC+ `A23` restricted correspondence: R and R′ are exhaustively checked for
  3 and 4 heads; the general correspondence is refuted by an explicit
  counterexample. The restricted proof is a sketch, not a full induction.
- `causal/temporal.py` `least_fixed_point`: `check_monotone` verifies the
  monotonicity precondition; without it, only "a fixed point reached by
  synchronous iteration" is guaranteed, not the least fixed point.
- `causal/relational.py` is an isolated finite grounding layer.

### 4.4 Incomplete / TODO / blocked

- `C32` composed semantics: **not implemented and not claimed**; separated
  coordinated queries are implemented (`coordination.py`).
- `C33` empirical HRI study: BLOCKED (no human-subject data).
- Unified explanation serializer across paradigms: **implemented** in
  `jiminy/explanation/` (Phase V).
- Automated evaluation harness (C0–C5 ablations): **implemented** in
  `jiminy/evaluation/`; no scientific results are reported or interpreted.
- Packaged ROS 2 `colcon`/`ament` node: adapter and simulated demo implemented;
  packaged node pending.
- Systematic literature review: positioning documented; review pending.
- Remote CI verification: workflow defined; no remote run observed.

### 4.5 Duplicated / overlapping functionality

- `jiminy/engine.py` and `jiminy/aspic/semantics.py` both implement Dung-style
  semantics for different object models (documented boundary; not merged).
- `causal/normative.py` `rank_actions` is a heuristic, not JIMINY's priority
  semantics.
- Explanations exist in three engines; Phase V adapts them into one versioned
  schema without changing the engines.
- Legacy visualizers remain for compatibility; new code uses the unified graph
  representation.

### 4.6 Obsolete / potentially stale documentation

- Test counts in the historical implementation reports and roadmaps (§2.1).
- Roadmap evidence columns reference earlier suites.
- Historical reports now carry a superseded note pointing here.

## 5. Unverified formal claims (flagged for audit)

- `A23`: general correspondence **refuted**; restricted R and R′ verified by
  bounded exhaustive testing for 3 and 4 heads; the restricted proof sketch is
  not a general theorem.
- Certificates: a positive witness never establishes AC3 minimality or
  completeness; those require exhaustive enumeration (exact for the finite
  model) or a proof. No proof-complexity certificate is claimed.
- `C23` updated Halpern–Pearl AC2(bu): verified against the primary definition
  (Halpern 2015, §2).
- Per-variable responsibility is an engineering extension (maximum over
  containing causes), not the published set-level definition.
- `causal/normative.py` separates causal responsibility from moral/legal/
  institutional responsibility; no formal model of the latter is provided.
- Probabilistic/temporal/relational/learning claims remain as documented in the
  causal audit.

## 6. Engineering defects (H01–H08) and technical debt

| ID | Defect | Status | Evidence |
|---|---|---|---|
| H01 | Unknown observation variables during abduction silently produced "no consistent assignment" | **Fixed**: unknown names and out-of-domain values raise `CausalModelError` | `test_abduction_rejects_unknown_observation_variable`, `test_abduction_rejects_out_of_domain_observation_value` |
| H02 | Value sanitisation could collapse distinct causal values/contexts to one literal | **Fixed**: type-tagged, percent-encoded injective encoding; bare integers preserved | `test_causal_literal_distinguishes_*`, `test_alternative_intervention_literals_are_distinct` |
| H03 | Merging theories with the same literal as axiom and premise raised | **Fixed**: axiom wins, conflict recorded in metadata; premise descriptions preserved | `test_merge_theories_resolves_axiom_premise_overlap`, `test_merge_theories_preserves_premise_descriptions` |
| H04 | Python-function equations could read undeclared variables | **Fixed**: function equations receive only declared parents; undeclared access raises | `test_function_equation_rejects_undeclared_dependency`, `test_function_equation_rejects_unknown_dependency` |
| H05 | Explanation verification was recomputation-based and reused the generator | **Improved**: independent positive-witness checks for causes; certificate layer; review-pass validation hardening; completeness still by bounded exhaustive recomputation | `test_causal_certificates.py`, `test_aspic_certificates.py`, `test_phase_ivb_review_regressions.py` |
| H06 | Reports/roadmaps stale or inconsistent | **Addressed**: status/roadmap updated, historical reports marked superseded | this document, §2.1, §7 |
| H07 | Optional-dependency tests skipped | **Resolved in this environment**: optional deps installed; CI updated; full suite 407 passed, 0 skipped | §2 |
| H08 | Least-fixed-point preconditions/guarantees undocumented and unchecked | **Fixed**: `check_monotone`, `require_monotone`, `guarantees` record | `test_least_fixed_point_reports_guarantees_on_monotone_model`, `test_require_monotone_rejects_non_monotone_but_convergent_model` |

Technical debt status:

1. **Main CLI packaging/import-time execution — RESOLVED (Phase V)**:
   `cli/main.py` exposes `main(argv=None)` and is registered as `jiminy`;
   `cli/jiminy_cli.py` was refactored to expose `main()` and is import-safe.
2. **`requirements.txt` vs `pyproject.toml`**: `pyproject.toml` is authoritative;
   `requirements.txt` mirrors it for CI/local setup.
3. **Documentation name drift**: `JIMINY_*` names coexist with older docs
   (documented, historical records preserved).
4. **Causal `blame` prior validation** accepts duplicate exogenous assignments
   (probabilities summed); documented, not a correctness bug.
5. **Untracked user files** (`Example.md`, `notebooks/Example.py`,
   `scenarios/jair_alt.yaml`) are not part of the package.
6. **CI optional-dependency jobs — ADDED (Phase V)**: `.github/workflows/phase_v.yml`
   installs `python-sat`, `causalgraphicalmodels`, visualization backends and
   runs the relevant suites. Remote success was not observed.

## 7. Historical phase records (preserved, not rewritten)

| Phase | Record | Scope |
|---|---|---|
| I | `ASPIC_PLUS_IMPLEMENTATION_REPORT.md` | Initial ASPIC+ intervention |
| II | `ASPIC_PLUS_INDEPENDENT_AUDIT.md` | Independent ASPIC+ audit + corrections |
| II | `ASPIC_PLUS_ROADMAP.md` | ASPIC+ task matrix A01–A25 |
| III | `CAUSAL_REASONING_IMPLEMENTATION_REPORT.md` | Causal subsystem |
| III | `CAUSAL_REASONING_ROADMAP.md` | Causal task matrix C01–C33 |
| III | `docs/superpowers/plans/2026-12-12-causal-reasoning-phase-iii.md` | Execution plan |
| IV | `JIMINY_MASTER_ROADMAP.md`, `CAUSAL_REASONING_INDEPENDENT_AUDIT.md`, `docs/JIMINY_FORMAL_INTEGRATION.md` | Consolidation and causal audit |
| IV-B | `JIMINY_PHASE_IVB_REPORT.md`, `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` | Hardening, certificates, A23, separated counterfactuals |
| V | `JIMINY_PHASE_V_REPORT.md`, `docs/JIMINY_EXPLANATION_SCHEMA.md`, `docs/JIMINY_VISUALIZATION_ARCHITECTURE.md`, `docs/JIMINY_VISUAL_GRAMMAR.md`, `docs/JIMINY_SCENARIO_SCHEMA.md`, `docs/JIMINY_CLI.md` | Unified explanation schema, visualization engine, scenario files/reports, CLI, evaluation harness |

These remain the historical record of *how* the code was built. For *current*
status, use this document and `JIMINY_MASTER_ROADMAP.md`.

## 8. Current assessment summary

- The three paradigms are **implemented, separated and tested**.
- ASPIC+ and causal cores are independently audited.
- Phase IV-B resolved H01–H04, H07 and H08; H05 is substantially improved; H06
  is addressed by updated persistent documents.
- The suite is **green** (496 passed, 0 skipped with optional deps).
- Phase IV-B added: certificate generation/verification for causal and ASPIC+
  results, independent witness checks in the causal explanation verifier,
  exhaustive A23 checks (R/R′ 3–4 heads; general case refuted), a separated
  counterfactual query interface (C32), an ASPIC+ extension of the end-to-end
  demonstrator, and the verification-architecture document.
- Phase V added: a versioned unified explanation schema with typed payloads,
  generation/verification/rendering separation and migration; a unified
  visualization engine with typed nodes/edges, visual grammar, compact legends
  and DOT/JSON/Mermaid/SVG/PNG backends plus twelve views; ten persisted
  versioned scenario files with loader/validator/runner; automated scenario
  reports; a consolidated import-safe CLI; a C0–C5 evaluation harness; and
  Phase V CI jobs.
- Remaining gaps are **design-only or blocked**: composed C32 semantics,
  packaged ROS 2 node, arbitrary-size A23 proof, systematic literature review,
  HRI study, and remote CI verification.

## 9. Next actions (P0/P1)

1. Keep this document, `JIMINY_MASTER_ROADMAP.md` and
   `docs/JIMINY_REQUIREMENTS_MATRIX.csv` updated after every work block.
2. Run the Phase V CI workflow remotely and record the observed result.
3. Run the C0–C5 ablation study and report raw results; do not interpret
   simulated results as empirical human-subject evidence.
4. Implement the packaged ROS 2 node (lifecycle, diagnostics, rosbag2/MCAP),
   keeping actuation advisory.
5. Prove or refute the authority-respecting restricted correspondence for
   arbitrary head counts (A23/R′); the general case is already refuted.
6. Formalise restricted counterfactual-composition soundness (C32); do not
   claim premise removal ≡ structural intervention.
7. Conduct a systematic literature review before any novelty claim.
8. Run the HRI study only with ethics approval (C33, blocked).
