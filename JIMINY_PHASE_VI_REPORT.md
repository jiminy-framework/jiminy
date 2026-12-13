# JIMINY Phase VI Report — Scientific Evaluation, Reproducibility and Validation

> Phase VI execution record. The protocol was
> AUDIT → FORMALIZE → IMPLEMENT → PILOT → FREEZE → EXECUTE → VALIDATE →
> ANALYZE → DOCUMENT.  Results are classified as verified by execution,
> independently verified, bounded exhaustive, simulated experimental,
> exploratory, or unsupported.  No commit, tag, release or push was performed.
> No additional reasoning paradigm was introduced.

## 1. Baseline verification

The baseline was run, not assumed.

| Field | Value |
|---|---|
| Repository | `/home/odiseo/Projects/jiminyFramework/src/jiminy` |
| Git revision | `3f6a759ad59c85a7a76e25b08087ec1970bab09e` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Working tree | Dirty: Phase VI deliverables plus pre-existing user files (`Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`), all preserved |
| Python / pytest | 3.10.12 / 9.0.2 |
| Platform | Linux `odiseoBot` 6.8.0-149-generic, x86_64, 12 cores, 31 GiB RAM |
| Optional backends | `python-sat`, `causalgraphicalmodels` (Python 3.10 shim), `numpy`, `graphviz`, `matplotlib`, Graphviz `dot` 2.43.0 |
| Baseline suite | **496 passed, 0 skipped** (confirmed) |
| Phase VI suite | **508 passed, 0 skipped** |
| Executed-code SHA-256 | `ddb3048db2e6202940ad6d3e5da4ddbcea4c61dc206969a671ef25fca9b4a7c8` (170 files) |
| Source-tree SHA-256 | `c4fcf9d61fccab3caa6e20d9291c5edd1a129ae781a87c8ba04e7abcb0b1a9a5` (176 files) |
| Artifact tree SHA-256 | `e211f823e39faa7180fd11d52a9a9756993b6600f6774e681dd4c3676e69a43d` (925 files) |

The previous reports' revision and counts were treated as claims.  The current
snapshot supersedes them for status.

## 2. Phase V consolidation audit and corrections

### 2.1 Missing ASPIC+ semantic-verification wiring — fixed

`verify_explanation_record` previously ran an argumentative semantic check only
when the caller supplied both a theory and a callback.  It now contains a
built-in ASPIC+ verifier (`jiminy/explanation/verification.py`):

- recomputes arguments, attacks, defeats and grounded acceptance from the
  theory;
- checks `theory_hash` when present;
- checks claimed argument ids, attacks, defeats, extensions and skeptical
  conclusions;
- reports `FAILED` on any mismatch.

Regression tests: `test_argumentative_record_verified_with_theory_without_callback`,
`test_argumentative_record_detects_tampered_attack`,
`test_argumentative_record_detects_wrong_theory_hash`.

### 2.2 Verification status propagation — fixed

`apply_verification(explanation, report)` now copies the verifier/completeness
status onto the record and records a short summary in provenance.  It never
invents a status.  Scenario reports and the consolidated CLI apply it.

Regression test: `test_verification_status_propagation`.

### 2.3 Structural versus semantic verification — separated

The verification report distinguishes:

- schema validity and identifier/answer-hash integrity (structural/integrity);
- causal semantic verification against the model;
- counterfactual semantic verification against the model;
- argumentative semantic verification against the theory;
- decision policy presence;
- accountability record presence.

The record's own `verification_status` is never trusted.  A content hash is
still only a content hash.

### 2.4 Completeness indicators — added

`assess_completeness` returns an explicit `completeness_status`, a method and
checks:

- causal: bounded exhaustive recomputation of the minimal cause set
  (`COMPLETE`/`PARTIAL`/`UNKNOWN`);
- counterfactual: `COMPLETE` only when unique, otherwise `PARTIAL`;
- argumentative: `COMPLETE` only when the claimed argument ids equal the full
  argument set, otherwise `PARTIAL`;
- decision/normative: `PARTIAL`; others `UNKNOWN`.

Regression test: `test_completeness_assessment_is_explicit`.

### 2.5 Counterfactual semantic verification — added

Counterfactual records are recomputed from the model and checked for values and
uniqueness.  Regression tests:
`test_counterfactual_record_verified_against_model`,
`test_counterfactual_record_detects_wrong_values`.

### 2.6 Scenario reports — corrected

`jiminy/scenario/reports.py` now:

- verifies every generated explanation (causal and counterfactual against the
  model, argumentative against the merged theory, decision/accountability
  structurally) and propagates statuses;
- builds and verifies ASPIC+ argument, attack, defeat, extension and acceptance
  certificates in addition to causal certificates;
- always emits all twelve visualization views for every persisted scenario,
  including abstaining scenarios (intervention, counterfactual comparison and
  accountability views are synthesized from the available decision context);
- writes explicit verification and completeness status tables into the report.

Regression tests: `test_scenario_report_verifies_all_explanations_and_exports_twelve_views`.

### 2.7 Visualization integration audit

| Interface | Visualization path | Status |
|---|---|---|
| Consolidated CLI (`cli/main.py`) | unified `jiminy.visualization` views | uses unified engine |
| Scenario reports (`jiminy/scenario/reports.py`) | unified views | uses unified engine; all 12 views |
| Public Python API (`jiminy.visualization`) | unified graph/views | exposes unified engine |
| Legacy CLI (`cli/jiminy_cli.py`) | `GraphVisualizer`, `ArgumentationVisualizer` | preserved for backwards compatibility |
| TUI (`tui/app/controller.py`) | `ArgumentationVisualizer`, ASCII renderers | preserved; separate presentation backend |
| Notebooks/examples | `ArgumentationVisualizer` and legacy renderers | preserved for publication reproduction |

The unified engine is available through the public interfaces.  Historical
visualizations were not removed.  The audit does **not** claim pixel-level or
semantic parity between the legacy and unified paths; the unified path is
verified by graph-data tests, not image snapshots.

### 2.8 CLI compatibility — improved

`jiminy explain` now includes an accountability explanation when an action is
selected, wires the ASPIC+ theory hash, verifies every explanation and
propagates statuses.  Regression test:
`test_cli_explain_includes_accountability_and_propagated_status`.

### 2.9 Package installation from a wheel — defect found and fixed

A clean-environment install of the built wheel failed at `import jiminy` because
`jiminy/engine.py` imported `matplotlib` although the package declares only
`pyyaml`.  The unused import was removed.  The wheel now imports and the CLI
runs with only `pyyaml`; optional backends remain optional.

Regression test: `test_core_engine_does_not_import_optional_matplotlib`.
Clean-install evidence: `experiments/reproducibility/README.md`,
`experiments/reproducibility/environment.json`.

### 2.10 Optional dependency behaviour

- Minimal install (only `pyyaml`): import, `jiminy --help`, `validate`, `run`,
  `explain`, `benchmark` work.
- `visualization` extras are not required for DOT/JSON/Mermaid; SVG/PNG require
  the Graphviz `dot` binary and raise `BackendUnavailable` otherwise.
- `python-sat` remains optional; the native/reference backends work without it.
- `causalgraphicalmodels` needs the documented Python 3.10 `collections` shim;
  the environment probe applies the same shim as the optional differential test.

### 2.11 Documentation and roadmap corrections

- `P5-03` next action "wire ASPIC+ callback" is now implemented (built-in
  verifier).
- `P5-14` packaging is now built and clean-install verified; remote CI success
  remains unobserved and is not claimed.
- `P4-10` / `P5-15` experiments were executed, not merely planned.
- Historical reports remain historical records; current status is in
  `JIMINY_PROJECT_STATUS.md` and `JIMINY_MASTER_ROADMAP.md`.
- `docs/JIMINY_REQUIREMENTS_MATRIX.csv` gained Phase VI rows.

## 3. Experiments executed

The frozen protocol is `experiments/protocols/phase_vi_protocol.md`; the task
matrix is `experiments/protocols/experimental_task_matrix.csv`.

- **Reference validation:** 3584/3584 Dung-semantics cases (all directed graphs
  on three nodes, seven semantics), 12/12 Halpern–Pearl cases (original and
  updated), 10/10 manually justified base-scenario decisions.
- **Ablation:** C0–C5 over 90 scenarios each; 540 deterministic runs; 0 errors.
  Capabilities absent from a configuration are `not_applicable`, not zero.
- **Timing subset:** C0/C2/C5 on ten base scenarios, three repetitions.
- **Robustness:** 110 records across nine controlled perturbations plus
  certificate and provenance tampering; failures retained.
- **Scalability:** 36 measurements with a 30 s limit; 34 succeeded, 2 explicit
  failures (preference cycle; causal search limit), 0 timeouts.
- **Certificates:** 149 certificates; all verified; all tampering detected;
  zero false acceptance/rejection.
- **Explainability:** 10 base scenarios; mean availability 0.9; fidelity 1.0;
  all generated explanations verified; no human-subject claim.
- **Decision evaluation:** 80 runs; categories measured separately.
- **Scenario reports:** all ten persisted Phase V scenarios generated with
  twelve views, certificates, verification and accountability artifacts.

Full numbers and classifications are in `JIMINY_EXPERIMENTAL_RESULTS.md`.

## 4. Deliverables

- `JIMINY_PHASE_VI_REPORT.md` (this document)
- `JIMINY_EXPERIMENTAL_RESULTS.md`
- `JIMINY_REPRODUCIBILITY_REPORT.md`
- `JIMINY_RELEASE_CANDIDATE_CHECKLIST.md`
- `JIMINY_PROJECT_STATUS.md`, `JIMINY_MASTER_ROADMAP.md` (updated)
- `docs/JIMINY_EXPERIMENTAL_PROTOCOL.md` (updated)
- `docs/JIMINY_THREATS_TO_VALIDITY.md`
- `docs/JIMINY_MANUSCRIPT_OUTLINE.md`
- `docs/JIMINY_REQUIREMENTS_MATRIX.csv` (updated)
- `experiments/README.md`
- `experiments/protocols/phase_vi_protocol.md`
- `experiments/protocols/experimental_task_matrix.csv`
- `experiments/configurations/experiment_config.json`
- `experiments/generators/scenario_families.py`
- `experiments/scripts/` (reference, ablation, robustness, scalability,
  certificates, explainability, decisions, aggregation, figures, tables,
  environment)
- `experiments/scenarios/` (150 scenarios plus base subset)
- `experiments/reference_results/reference_validation.json`
- `experiments/raw_results/`, `experiments/processed_results/`
- `experiments/figures/` (13 figures, SVG and PDF)
- `experiments/tables/` (7 LaTeX tables)
- `experiments/reports/phase_v/` (ten scenario report directories)
- `experiments/reproducibility/` (environment, manifests, wheel, instructions)
- `tests/test_phase_vi.py` (12 regression tests)

## 5. Classification of results

| Result | Classification |
|---|---|
| Baseline and Phase VI suite | verified by execution |
| Phase V audit corrections | implemented and regression-tested |
| Dung/Halpern–Pearl agreement | independently verified on finite instances |
| Certificate verification | independent positive-witness; bounded completeness |
| Ablation/decision/explainability/robustness | simulated experimental; exploratory |
| Scalability | empirical single-machine; failures retained |
| Wheel build and clean install | verified by execution |
| General paradigm equivalence | **not claimed**; general ASPIC+ correspondence remains refuted |
| Composed C32 semantics | **not implemented/claimed** |
| Human-subject effectiveness | **not tested** |
| Real-world robotic performance | **not tested** |
| Scientific novelty | **not claimed** without systematic review |
| Remote CI | **not observed** |

## 6. Remaining work

1. Observe the CI workflow remotely and record the result.
2. Extend the benchmark with real-world or trace-derived scenarios.
3. Conduct a systematic literature review before any novelty claim.
4. Prove or refute the authority-respecting restricted correspondence for
   arbitrary head counts (A23/R′).
5. Formalise restricted counterfactual-composition soundness (C32).
6. Implement the packaged ROS 2 node (actuation advisory).
7. Run the HRI study only with ethics approval (C33, blocked).
8. Add proof-complexity certificates and cryptographic authentication.
9. Repeat the clean install on additional Python versions.
