# JIMINY Project Status — Consolidated Source of Truth

> **Current stable release:** `v0.4.0` (2026-12-24). This release consolidates
> the Phase VI-C/VI-C.1 notebooks, Phase VII work, repository consolidation,
> consolidated terminal interfaces and repaired GitHub Actions workflows on
> `main`.

> Phase VI-C (executable documentation, demonstration and validation) and
> Phase VI-C.1 (scenario-based executable demonstrations).
> Phase VI-B (scientific hardening, decision architecture and runtime readiness)
> is preserved as historical engineering evidence.
> This document is the **consolidated source of truth** for the current state of
> the repository. Previous reports are preserved as historical engineering
> records (see §7). They are *claims*, not ground truth, and several of their
> numbers are stale; this document supersedes them for status purposes.
>
> Phase VI-C adds a 24-notebook executable suite, a fresh-kernel validation
> harness, a reusable simulated multirobot scenario, a flagship accountability
> notebook, scientific-evaluation notebooks, a contribution matrix, a notebook
> catalog/coverage matrix and a demonstration guide.
> Phase VI-C.1 adds a 16-notebook scenario gallery built from the ten original
> YAML sources plus documented derived scenarios, a source audit, a scenario
> catalog/coverage/validation report and a cross-scenario comparison.
> Phase VI and Phase VI-B results are preserved unchanged.  The baseline was
> verified, not assumed.

## 1. Snapshot metadata

| Field | Value |
|---|---|
| Repository | `<repository root>` (local path intentionally not recorded) |
| Git revision (HEAD) | `see annotated tag v0.4.0` |
| Executed-code SHA-256 | `a88b5973d8fb86bf74cc7fe03b8d1eff9e10e41ab1ba1a4d8bac457fb866d11c` (216 files) |
| Source-tree SHA-256 | `acef34ae89843d1ca909d27deb1e9c7b092e88550d96bf83e06cc73c6d64139f` (224 files) |
| Artifact-tree SHA-256 (Phase VI-B) | `55583ec42e46e0322131cb144b32b370de32aee4c9a3b90c76523c213767ca16` (raw/processed); gallery `ba2a801b0f18ef699427f731a877d20426b916945d7694a7a76bd6051bc19b20` |
| Release | `v0.4.0` **stable released**; supersedes the `v0.3.1-rc.1` release candidate |
| Branch | `main` |
| Working tree | Clean on `main` at release `v0.4.0`. Pre-existing user files (`Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`) remain local, untracked and ignored. |
| Python | 3.10.12 (CI matrix also verified on 3.9 and 3.11) |
| pytest | 9.0.2 |
| Notebook stack | nbformat 5.10.4, nbclient 0.10.4, nbconvert 7.17.0 |
| Platform | Linux `odiseoBot` 6.8.0-149-generic, x86_64 (Ubuntu 22.04 base), 12 cores, 31 GiB RAM |
| Package | `jiminy-engine` **0.4.0** (`pyproject.toml` and `jiminy.version.PACKAGE_VERSION`, authoritative) |
| Install | editable for development; wheel built and clean-install verified |
| Optional deps installed for verification | `python-sat` 1.9.dev27, `causalgraphicalmodels` 0.0.4 (Python 3.10 shim), `numpy` 2.2.6, `graphviz` 0.21, `matplotlib` 3.10.8, Graphviz `dot` 2.43.0 |
| Assessment date | 2026-12-24 |

## 2. Exact test results

> Current release suite: **673 passed, 0 skipped** (2026-12-24). The
> Phase VI-C.1 snapshot below is preserved as historical evidence.

Command: `.venv/bin/python -m pytest -q`

```
553 passed in 47.34 s
```

Notebook validation (Phase VI-C.1 full suite): 40/40 verified, 0 failed, 1289
cells (409 code + 880 markdown), 136.91 s total wall-clock.  Scenario-gallery
subset: 16/16 verified, 0 failed, 565 cells (213 code), 29.65 s.  Evidence:
`experiments/reproducibility/notebook_validation.json` and
`experiments/reproducibility/scenario_validation.json`.

Phase VI-C adds 2 visualization regression tests on top of the Phase VI-B 551,
for a current total of 553.

Phase VI-B adds 43 regression tests on top of the Phase VI 508: 28 for decision
policies/evaluation/verification, observation quality, reasoning coordinator,
budgets and version consistency; 12 for certificate robustness; 3 for the common
decision adapter.

There are **no skipped tests** in the current environment because the optional
dependencies used by the previously skipped tests are installed. In an
environment without them, the optional tests skip explicitly (they do not fail
silently).

Phase VI added 12 regression tests (`tests/test_phase_vi.py`) on top of the
Phase V 496. The baseline of 496 passed, 0 skipped was confirmed by execution
before Phase VI changes.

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
| `jiminy/__init__.py` | Public exports; `__version__ = "0.4.0"` | Stable |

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
| `cli/jiminy_cli.py` | Legacy scenario CLI | Present, import-safe (`main(argv=None)`); not a `[project.scripts]` entry (legacy path) |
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

### 3.7 Phase VI-C notebooks and deliverables

| Path | Responsibility | Status |
|---|---|---|
| `notebooks/00_getting_started` … `notebooks/11_scientific_evaluation` | 24 executable notebooks in twelve capability directories | Implemented, 24/24 verified |
| `notebooks/common/jiminy_notebook.py` | presentation/reproducibility helpers; no reasoning logic | Implemented |
| `notebooks/common/build_notebooks.py` | notebook generator with 20-heading template and metadata | Implemented |
| `notebooks/scenarios/multirobot_security.py` | reusable deterministic simulated multirobot scenario | Implemented |
| `notebooks/legacy/` | nine preserved pre-Phase VI-C notebooks | Preserved, not in validation tiers |
| `scripts/validate_notebooks.py` | fresh-kernel notebook validation with assertion and asset checks | Implemented |
| `JIMINY_NOTEBOOK_CATALOG.md` | notebook index, learning paths and limitations | Implemented |
| `JIMINY_NOTEBOOK_COVERAGE_MATRIX.md` | capability-to-notebook evidence mapping | Implemented |
| `JIMINY_NOTEBOOK_VALIDATION_REPORT.md` | execution evidence and defect history | Implemented |
| `JIMINY_DEMONSTRATION_GUIDE.md` | setup, validation, demonstration and reproduction guide | Implemented |
| `docs/JIMINY_CONTRIBUTION_MATRIX.md` | contribution inventory and non-substitutability | Implemented |
| `JIMINY_PHASE_VIC_REPORT.md` | Phase VI-C report and persistent task matrix | Implemented |
| `notebooks/12_scenario_gallery/` | 16 Phase VI-C.1 scenario notebooks, helpers, builder and derived scenarios | Implemented, 16/16 verified |
| `docs/SCENARIO_SOURCE_AUDIT.md` | ten-source parser/semantic audit and adaptation mapping | Implemented |
| `JIMINY_SCENARIO_CATALOG.md` | primary, extension and comparison scenario catalog | Implemented |
| `JIMINY_SCENARIO_COVERAGE_MATRIX.md` | capability-to-scenario evidence mapping | Implemented |
| `JIMINY_SCENARIO_VALIDATION_REPORT.md` | Phase VI-C.1 execution evidence | Implemented |
| `JIMINY_SCENARIO_SOURCE_AUDIT.md` | top-level audit deliverable | Implemented |
| `JIMINY_PHASE_VIC1_REPORT.md` | Phase VI-C.1 report and task matrix | Implemented |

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
- Automated evaluation harness (C0–C5 ablations): **implemented and executed**
  in Phase VI (`jiminy/evaluation/`, `experiments/`); results are reported in
  `JIMINY_EXPERIMENTAL_RESULTS.md` and classified as simulated/exploratory.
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
- The suite is **green** (553 passed, 0 skipped with optional deps).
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
- Phase VI added: a Phase V consolidation audit with built-in ASPIC+ semantic
  verification, status propagation, completeness indicators and counterfactual
  verification; scenario reports that verify every explanation and emit all
  twelve views; a packaging defect fix; a frozen protocol; 150 parameterised
  scenarios; C0–C5 ablation (540 runs, 0 errors); independent reference
  validation (3584/3584 semantics, 12/12 causation, 10/10 expectations);
  robustness (110 records), scalability (34/36 ok, 2 explicit failures),
  certificate evaluation (149 certificates, all tampering detected),
  explainability and decision evaluations; figures/tables; and a clean-install
  reproducibility package.
- Phase VI-C added: a 24-notebook executable suite with fresh-kernel validation,
  a reusable simulated multirobot scenario, a flagship accountability notebook,
  scientific-evaluation notebooks, notebook catalog/coverage/validation reports,
  a demonstration guide, a contribution matrix and the `p=0` visualization
  correction.  Notebook validation: 24/24 verified.
- Phase VI-C.1 added: a 16-notebook scenario gallery over the ten original YAML
  sources, a source audit documenting semantic defects and adaptations, three
  documented derived schema-v1 scenarios, scenario catalog/coverage/validation
  reports and a cross-scenario comparison.  Scenario-gallery validation: 16/16
  verified; full notebook suite: 40/40 verified.
- Remaining gaps are **design-only or blocked**: composed C32 semantics,
  packaged ROS 2 node, arbitrary-size A23 proof, systematic literature review,
  HRI study, remote CI verification, proof-complexity certificates and
  cryptographic authentication.

## 9. Next actions (P0/P1)

1. Keep this document, `JIMINY_MASTER_ROADMAP.md` and
   `docs/JIMINY_REQUIREMENTS_MATRIX.csv` updated after every work block.
2. Run the CI workflow remotely and record the observed result.
3. Extend the benchmark with real-world or trace-derived scenarios; the Phase VI
   C0–C5 ablation is complete, but simulated results are not empirical
   human-subject evidence.
4. Implement the packaged ROS 2 node (lifecycle, diagnostics, rosbag2/MCAP),
   keeping actuation advisory.
5. Prove or refute the authority-respecting restricted correspondence for
   arbitrary head counts (A23/R′); the general case is already refuted.
6. Formalise restricted counterfactual-composition soundness (C32); do not
   claim premise removal ≡ structural intervention.
7. Conduct a systematic literature review before any novelty claim.
8. Run the HRI study only with ethics approval (C33, blocked).
9. Maintain the Phase VI-C and Phase VI-C.1 notebooks and rerun
   `scripts/validate_notebooks.py` when APIs change.
10. Do not start Phase VII or add ROS 2 dependencies without explicit approval.

## 10. Phase VI — scientific evaluation, reproducibility and validation

### 10.1 Baseline and audit corrections

- Baseline confirmed: 496 passed, 0 skipped; current suite: **508 passed, 0 skipped**.
- **ASPIC+ semantic verification wiring:** `verify_explanation_record` now has a
  built-in ASPIC+ verifier (theory hash, arguments, attacks, defeats, extensions,
  skeptical conclusions). No external callback is required.
- **Status propagation:** `apply_verification` copies verifier/completeness
  statuses onto records; scenario reports and the CLI use it.
- **Completeness indicators:** `assess_completeness` distinguishes
  `COMPLETE`/`PARTIAL`/`UNKNOWN` with explicit methods and bounded limits.
- **Counterfactual semantic verification:** recomputed against the model.
- **Scenario reports:** every explanation is verified; ASPIC+ certificates are
  generated and verified; all twelve views are emitted for every persisted
  scenario (including abstaining scenarios).
- **Visualization audit:** consolidated CLI and scenario reports use the unified
  engine; legacy CLI, TUI and notebooks retain the legacy renderers for
  backwards compatibility and publication reproduction. The unified engine is
  exposed through the public API.
- **Packaging defect fixed:** the core engine imported `matplotlib` although the
  wheel declares only `pyyaml`; the unused import was removed. Clean-install
  evidence is recorded.
- **Optional dependency behaviour verified:** minimal install works; SVG/PNG
  require Graphviz `dot` and fail with exit code 3 otherwise.

### 10.2 Experiments executed

- Reference validation: 3584/3584 Dung-semantics cases, 12/12 Halpern–Pearl
  cases, 10/10 manually justified base decisions.
- Ablation: C0–C5 over 90 scenarios each, 540 deterministic runs, 0 errors.
- Timing subset: C0/C2/C5 over ten base scenarios, three repetitions.
- Robustness: 110 records; missing observations fail explicitly; tampering
  detected.
- Scalability: 36 measurements, 34 ok, 2 explicit failures, 0 timeouts.
- Certificates: 149 certificates, all verified, all tampering detected, zero
  false acceptance/rejection.
- Explainability: mean availability 0.9, fidelity 1.0, verification 1.0; no
  human-subject claim.
- Decision evaluation: 80 runs; separate normative/causal/argumentative/selected
  categories.
- Scenario reports: ten persisted Phase V scenarios × twelve views.

### 10.3 Persistent deliverables

`JIMINY_PHASE_VI_REPORT.md`, `JIMINY_EXPERIMENTAL_RESULTS.md`,
`JIMINY_REPRODUCIBILITY_REPORT.md`, `JIMINY_RELEASE_CANDIDATE_CHECKLIST.md`,
`docs/JIMINY_THREATS_TO_VALIDITY.md`, `docs/JIMINY_MANUSCRIPT_OUTLINE.md`,
`docs/JIMINY_EXPERIMENTAL_PROTOCOL.md` (updated),
`docs/JIMINY_REQUIREMENTS_MATRIX.csv` (updated), `experiments/README.md`,
`experiments/protocols/phase_vi_protocol.md`,
`experiments/protocols/experimental_task_matrix.csv`, and the full
`experiments/` artifact tree.

### 10.4 Remaining gaps

Remote CI was not observed; the protocol was not externally pre-registered; no
human-subject or real-world robot evaluation was performed; no general
JIMINY–ASPIC+ equivalence is claimed (the general case is refuted); composed C32
semantics, proof-complexity certificates, cryptographic authentication and the
packaged ROS 2 node remain open.

## 11. Phase VI-B (completed)

### 11.1 Methodological audit

The Phase VI decision figures contained metric defects. Corrected from the same
preserved raw records (no rerun, no modification of Phase VI):

| Metric | Phase VI | Corrected | Denominator |
|---|---:|---:|---|
| Normatively acceptable | 0.3625 | 0.2154 | selected (65) |
| Causally effective | 0.4625 | 0.5692 | selected (65) |
| Argumentatively justified | 0.3385 | 0.3385 | selected (65) |
| Abstention | 0.1875 | 0.1875 | all (80) |
| Avoidable adverse outcome | 0.3375 | 0.2154 | selected (65) |

Abstentions were counted as normatively acceptable and as avoidable adverse
outcomes in Phase VI. The `abstain` policy variant forced 12.5% of abstentions;
excluding it, abstention is 7.1%. See `JIMINY_EXPERIMENTAL_METHOD_AUDIT.md`.

### 11.2 Decision architecture

- Explicit `CandidateEvaluation` separates evaluation from selection.
- Versioned common policy interface; historical `pareto_unique`,
  `lexicographic`, `abstain` preserved (version 1); additive `norm_first`,
  `safety_first`, `causal_effectiveness_first`, `argumentation_first`,
  `risk_aware`, `conservative`.
- Decisions record policy identifier/version, rationale, rejected alternatives
  and unavailable information.
- Decision verification checks criteria, frontier, admissibility, policy
  conformance and optimality separately.
- Common decision adapter for controlled ablation; C1/C2 `NOT_APPLICABLE`.

See `JIMINY_DECISION_AUDIT.md` and `docs/JIMINY_DECISION_MODEL.md`.

### 11.3 Incomplete information, coordination and budgets

- Observation qualities `KNOWN/UNKNOWN/UNCERTAIN/CONFLICTING/STALE/UNAVAILABLE/
  INVALID`; unknown is never false; invalid inputs are rejected.
- Finite possible-world enumeration; explicit `INCONCLUSIVE`/`RESOURCE_LIMIT`.
- Conservative decisions only under an explicit external policy.
- Fast prospective and deep retrospective reasoning paths; expensive stages
  independently requestable.
- Explicit wall-clock, argument, state, world, intervention, extension and memory
  budgets; statuses `COMPLETE/PARTIAL/TIMEOUT/RESOURCE_LIMIT/INCONCLUSIVE/FAILED`.
- Causal model caches topological order, hash and bounded evaluations.

See `docs/JIMINY_INCOMPLETE_INFORMATION.md`,
`docs/JIMINY_REASONING_COORDINATOR.md`, `docs/JIMINY_REASONING_BUDGETS.md`.

### 11.4 Verification and certificates

- Verification taxonomy: structural, content integrity, semantic, certificate,
  search completeness, empirical, policy conformance.
- Decision explanations verified by policy re-application, not presence.
- 12 new certificate-robustness regressions; semantic tampering with recomputed
  content hashes is detected.
- Content hashes are not authentication.

See `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.

### 11.5 Experiments and runtime

- Corrected decision metrics: `experiments/raw_results/phase_vib/decision_eval_vib.json`.
- Controlled ablation: `controlled_ablation.json` (C0/C3 observation regime;
  C4/C5 causal regime; C1/C2 not applicable).
- Runtime: `runtime_eval.json`; fast decision median ~1.4 ms, deep retrospective
  median ~32 ms on base scenarios; no hard real-time claim.
- Gallery: `experiments/figures/gallery/index.json` (12 views × 10 scenarios plus
  abstention/incomplete/failed/inconclusive examples).
- Clean install: wheel `jiminy_engine-0.3.1-py3-none-any.whl` in an isolated venv.

See `JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md` and
`JIMINY_RUNTIME_READINESS_REPORT.md`.

### 11.6 Versioning

Package version `0.4.0` (PEP 440) in `pyproject.toml` and
`jiminy.version.PACKAGE_VERSION`; release label `v0.4.0` (stable). Phase suffixes
belong to the release label only. No self-referential fingerprint problem.

### 11.7 Phase VI-B remaining gaps

- Only Python 3.10.12 was available; other versions untested.
- Remote CI not observed.
- Expanded independent validation on larger/seeded instances was deferred.
- Process isolation for expensive operations not implemented (cooperative
  cancellation only).
- No human-subject, real-world robot, novelty, proof-complexity or cryptographic
  authentication claim.
- No ROS 2 integration in this phase.

## 12. Phase VI-C and Phase VI-C.1 (current)

### 12.1 Mission and scope

Phase VI-C consolidated, demonstrated and validated the existing framework
through executable notebooks.  It did not add a new reasoning paradigm, did not
add a ROS 2 dependency, did not start Phase VII and did not commit, tag, push or
release.

### 12.2 Deliverables

- 24 notebooks in twelve capability directories, each with the 20-heading
  template and executable assertions.
- Shared notebook utilities and a deterministic multirobot scenario.
- A fresh-kernel validation harness with assertion-presence, asset-isolation and
  tier checks.
- The mandatory flagship accountability notebook.
- Scientific-evaluation notebooks preserving historical artifacts and adding
  bounded new runs.
- Notebook catalog, coverage matrix, validation report, demonstration guide,
  contribution matrix and this Phase VI-C section.

### 12.3 Validation

| Check | Result |
|---|---|
| Notebooks verified | 24/24 |
| Notebooks failed | 0 |
| Cells (code + markdown) | 724 (196 code + 528 markdown) |
| Wall-clock | 108.4 s |
| Regression suite | 553 passed in 47.52 s |
| Fresh kernel per notebook | Yes |
| Assertions present and executed | Yes |
| Generated assets isolated per notebook | Yes |
| Raw evidence | `experiments/reproducibility/notebook_validation.json` |

An independent audit found and corrected blocking and major issues: the section
template was completed, the flagship non-substitutability summary was added,
coverage matrices were corrected, the validation harness gained assertion and
asset-isolation checks, and generated evaluation artifacts were redirected to
temporary directories.  See `JIMINY_PHASE_VIC_REPORT.md`.

### 12.4 Visualization correction

The historical `stakeholder_preference_graph` fabricated `p=0` labels when the
head-priority map was empty.  The unified view now accepts explicit authority,
uses effective/base priorities when available, labels missing authority
`UNAVAILABLE`, and does not invent preference edges.  Regression coverage is in
`tests/test_visualization_graph.py`.

### 12.5 Legacy preservation

The nine pre-Phase VI-C notebooks were moved to `notebooks/legacy/`, their
relative paths were updated, and they are preserved for historical reproduction.
They are not the primary learning path and are not in the smoke/standard tiers.

### 12.6 Remaining gaps and next actions

- The notebooks use deterministic simulated scenarios; no real-world robot or
  ROS 2 validation is claimed.
- The new scientific runs use ten persisted scenarios, not the historical
  90-scenario generated set; no population-level significance is claimed.
- Runtime measurements are single-machine and descriptive; no hard real-time
  guarantee is claimed.
- The merged ASPIC+ theory uses grounded semantics because preferred enumeration
  is exponential.
- Maintain the notebooks and rerun `scripts/validate_notebooks.py` when APIs
  change.
- Do not start Phase VII or add ROS 2 dependencies without explicit approval.
- Do not commit, tag, push or release without explicit approval.

### 12.7 Phase VI-C.1 scenario gallery

#### Mission and scope

Phase VI-C.1 extended Phase VI-C with practical, scenario-driven demonstrations
built from the original JIMINY YAML sources. It did not start Phase VI-D or
Phase VII, did not add a ROS 2 dependency, did not redesign the reasoning
architecture and did not commit, tag, push or release.

#### Deliverables

- Eleven primary scenario notebooks (C01–C11).
- Four extension notebooks (E01–E04).
- One cross-scenario comparison notebook.
- A documented source audit (`docs/SCENARIO_SOURCE_AUDIT.md` and
  `JIMINY_SCENARIO_SOURCE_AUDIT.md`).
- Three derived schema-v1 scenarios for causal and decision demonstrations.
- Scenario catalog, coverage matrix, validation report and Phase VI-C.1 report.

#### Validation

| Check | Result |
|---|---|
| Scenario-gallery notebooks verified | 16/16 |
| Scenario-gallery notebooks failed | 0 |
| Scenario-gallery cells | 565 (213 code) |
| Scenario-gallery wall-clock | 29.65 s |
| Full notebook suite | 40/40 verified |
| Full notebook suite cells | 1289 (409 code) |
| Full notebook suite wall-clock | 136.91 s |
| Regression suite | 553 passed in 47.34 s |
| Fresh kernel per notebook | Yes |
| Assertions present and executed | Yes |
| Generated assets isolated during validation | Yes |
| Raw evidence | `experiments/reproducibility/scenario_validation.json`, `experiments/reproducibility/notebook_validation.json` |

#### Source preservation and adaptations

- All ten original YAML files are present and unchanged.
- All ten load through `jiminy.yaml_loader.load_scenario`.
- None validates against schema v1; they are normative-only sources.
- Causal and decision demonstrations use documented derived scenarios under
  `notebooks/12_scenario_gallery/scenarios/`.
- Known defects are documented, not silently repaired: undefined `i1`/`not-w3`
  in `jair_alt.yaml`, missing `ChildProtection`/`Ethics` authority in
  `jiminy_extended.yaml`, the vacuous `M2` empty body in `agrobot.yaml`, the
  inert alarm-availability fact in `smoke_alarm.yaml`, and asymmetric
  contrariety edges.
- Missing authority is displayed as `UNAVAILABLE`; the `p=0` defect is not
  reintroduced.

#### Remaining gaps

- The derived causal models are deterministic and illustrative; no
  probabilistic uncertainty or empirical causal effect is claimed.
- No legal GDPR determination, clinical assessment or real child-protection
  assessment is claimed.
- No ROS 2 dependency, real robot experiment or safety guarantee is claimed.
- The scenario gallery is uncommitted pending explicit authorization.

## 13. Release candidate (v0.3.1-rc.1)

> Historical record superseded by §14 (`v0.4.0`).

- Package version `0.3.1`; release candidate label/tag `v0.3.1-rc.1`.
- The withdrawn `v0.3.0-rc.1` commit was found non-conforming against
  `JIMINY_PRE_RELEASE_AUDIT.md`: it included the pre-existing user files and the
  release manifest was not regenerated before tagging. The tag was deleted
  locally and remotely and replaced by `v0.3.1-rc.1`.
- Full suite at the Phase VI-B release: **551 passed, 0 skipped** (fresh run after the version bump).
- Wheel `jiminy_engine-0.3.1-py3-none-any.whl` built; clean install verified in
  an isolated venv with only `pyyaml`; CLI smoke passed.
- Release manifest `docs/JIMINY_RELEASE_MANIFEST.*` regenerated to record the
  release commit and the verified test result before tagging.
- `.gitignore` tightened for local caches, builds, agent data and credentials;
  scientific figures under `experiments/` and `docs/` are preserved.
- Pre-existing user files kept locally but removed from version control and
  ignored: `Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`.
- Commit, annotated tag `v0.3.1-rc.1` and push performed. No GitHub release was
  created.
- Open release items: large generated artifact distribution decision (track/LFS/
  Release assets), absolute-path review in historical documents/manifests,
  remote CI observation, additional Python versions, sdist build (`build` module
  unavailable).

## Phase VII — ROS 2 integration, runtime accountability and visualization consolidation

Phase VII is **partially verified**.  Historical Phase VI-C/VI-B results are
preserved.  The Python core remains independent of ROS 2.

| Area | Status | Evidence |
|---|---|---|
| Baseline verification | VERIFIED | 553 passed at start (reported 551); current **622 passed, 0 skipped** |
| Fast-path audit | VERIFIED | ASPIC+ was omitted from `fast_decide`; documented in `JIMINY_ASPIC_CONTRIBUTION_REPORT.md` |
| ASPIC+ integration modes | VERIFIED | `off`/`explanatory`/`deliberative`/`restrictive`; 9 tests |
| Decision-policy evaluation | VERIFIED | 9 policies × 10 scenarios; `experiments/phase_vii/policy_comparison/` |
| Normative taxonomy | VERIFIED | nine opt-in categories; 10 tests; historical semantics unchanged |
| Visualization consolidation | VERIFIED | themes, priority provenance, legacy mode, JAIR/priority acceptance artifacts; 10 tests |
| Phase VI-B VIB-18 | VERIFIED (seeded small) | seeded argumentation + causal differential validation |
| Phase VI-B VIB-19 | VERIFIED (primitive) | worker-process isolation with timeout termination |
| Phase VI-B VIB-20 | NOT TESTED | only Python 3.10.12 available |
| ROS 2 workspace | VERIFIED (Humble + Jazzy container) | 5 packages built; 10 tests pass on both |
| ROS 2 demos | VERIFIED (A–E) | end-to-end against the reference node; Demo A also on Jazzy |
| ROS 2 Jazzy | VERIFIED (container) | `ros:jazzy-ros-base`, Python 3.12.3; build + 10 tests + Demo A |
| rosbag2 / diagnostics / Nav2 / PlanSys2 / BT / Gazebo | NOT IMPLEMENTED | documented explicitly |
| Containers | VERIFIED | core image (`python:3.11-slim`, 18 passed) and ROS 2 Jazzy image built and run |

Environment fingerprint: `experiments/phase_vii/environment_fingerprint.json`.
Persistent task matrix: `docs/JIMINY_PHASE_VII_TASK_MATRIX.csv`.
Full report: `JIMINY_PHASE_VII_REPORT.md`.

No safety certification, hard real-time guarantee or scientific-novelty claim is
made.

## 14. Release v0.4.0 (2026-12-24)

- Stable release `v0.4.0`, package version `0.4.0` (`pyproject.toml`,
  `jiminy/version.py`, `jiminy/__init__.py`), branch `main`.
- Full regression suite: **673 passed, 0 skipped** on a clean checkout (without
  the locally preserved user files); matrix `.[all]` runs: **673 passed** on
  Python 3.9, 3.10 and 3.11; minimal install: **639 passed, 24 skipped** locally
  with Graphviz present, **637 passed, 26 skipped** in CI without Graphviz `dot`.
- Wheel `jiminy_engine-0.4.0-py3-none-any.whl` built and clean-installed with
  `pyyaml`; CLI smoke tests passed.
- GitHub Actions workflows repaired: Ubuntu 24.04 for Python 3.9, `.[all]`
  extras and Graphviz for full-suite jobs, optional TUI/Graphviz test guards,
  tracked authority scenario for clean checkouts, Doxygen config paths, and
  upgraded action versions.
- Remote CI observed green for `f20296b`: Jiminy Tests (`51591381207`), ASPIC+
  Formal Validation (`51591381015`), JIMINY Phase V (`51591381104`, 7/7 jobs)
  and Doxygen Pages (`51591381072`, build + deploy).
- Release manifest regenerated at `docs/releases/JIMINY_RELEASE_MANIFEST.*`
  (`release_commit f20296b1b68968150d3ddd443ddc4a404aaa99ba`; executed-code
  `3876a5ec4e20704e6bb6f754f434b6a23094e57dd486bb73bd251761a13203b6`,
  source-tree `b0e682a1feeea5f1e3808fedd29afe31b6df38a9a2f3ab624e0d42013cd90489`).
- Phase VI-C/VI-C.1, Phase VII and structural-consolidation evidence preserved
  as historical records in the sections above.
