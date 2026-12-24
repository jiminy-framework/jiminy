# JIMINY Release Candidate Checklist — Phase VI / VI-B / VI-C

> **Current stable release:** `v0.4.0` (2026-12-24). The verified checklist for
> the stable release is in §11 at the end of this document.
>
> Historical release candidate: `v0.3.1-rc.1` (tagged and pushed).
> Package version: `0.3.1` (PEP 440). This checklist records what was verified
> and what remains open. It supersedes the withdrawn `v0.3.0-rc.1`; the
> remediation is recorded in §10.
> Phase VI results are preserved; Phase VI-B additions are listed separately.

## 1. Source and environment

- [x] Git revision recorded: `3f6a759ad59c85a7a76e25b08087ec1970bab09e`.
- [x] Working tree status recorded; pre-existing user files preserved locally
  and removed from version control (`Example.md`, `notebooks/Example.py`,
  `scenarios/jair_alt.yaml`).
- [x] Python, pytest, platform, CPU and memory recorded.
- [x] Optional backends recorded.
- [x] Executed-code SHA-256: `ddb3048db2e6202940ad6d3e5da4ddbcea4c61dc206969a671ef25fca9b4a7c8`.
- [x] Source-tree SHA-256: `c4fcf9d61fccab3caa6e20d9291c5edd1a129ae781a87c8ba04e7abcb0b1a9a5`.
- [x] Artifact-tree SHA-256: `e211f823e39faa7180fd11d52a9a9756993b6600f6774e681dd4c3676e69a43d`.

## 2. Tests and verification

- [x] Full suite: **508 passed, 0 skipped**.
- [x] Phase VI regression tests: 12 new tests in `tests/test_phase_vi.py`.
- [x] ASPIC+ semantic verification wired without an external callback.
- [x] Verification status propagation implemented and tested.
- [x] Completeness indicators implemented and tested.
- [x] Counterfactual semantic verification implemented and tested.
- [x] Scenario reports verify every explanation and export twelve views.
- [x] Independent reference validation: 3584/3584 semantics, 12/12 causation,
  10/10 manually justified expectations.
- [x] Certificate evaluation: 149 certificates, all verified, all tampering
  detected, zero false acceptance/rejection.

## 3. Packaging

- [x] Wheel built: `experiments/reproducibility/dist/jiminy_engine-0.1.0-py3-none-any.whl`.
- [x] Clean environment created with `PYTHONPATH`/`PYTHONHOME` unset.
- [x] Wheel installed with only `pyyaml` as a runtime dependency.
- [x] `import jiminy` works in the clean environment.
- [x] Installed CLI `jiminy --help` works.
- [x] `jiminy validate`, `jiminy run`, `jiminy explain` work.
- [x] Optional backend absence handled with explicit `BackendUnavailable`
  (exit code 3); JSON/DOT/Mermaid remain available.
- [x] Core-engine `matplotlib` import defect fixed and regression-tested.

## 4. Experiments and artifacts

- [x] Frozen protocol written.
- [x] Experimental task matrix written.
- [x] 150 parameterised scenarios generated with recorded seeds.
- [x] C0–C5 ablation executed (540 runs).
- [x] Timing subset executed (three repetitions).
- [x] Robustness experiments executed; failures retained.
- [x] Scalability experiments executed; two explicit failures retained.
- [x] Certificate experiments executed.
- [x] Explainability experiments executed.
- [x] Decision experiments executed.
- [x] Scenario reports for all ten persisted Phase V scenarios (12 views each).
- [x] Raw JSON/CSV, processed CSV, environment metadata, seeds and fingerprints.
- [x] Figures in SVG and PDF (13 figures).
- [x] LaTeX tables (7 tables).
- [x] Markdown reports.

## 5. Documentation

- [x] `JIMINY_PHASE_VI_REPORT.md`.
- [x] `JIMINY_EXPERIMENTAL_RESULTS.md`.
- [x] `JIMINY_REPRODUCIBILITY_REPORT.md`.
- [x] `JIMINY_RELEASE_CANDIDATE_CHECKLIST.md`.
- [x] `JIMINY_PROJECT_STATUS.md` and `JIMINY_MASTER_ROADMAP.md` updated.
- [x] `docs/JIMINY_EXPERIMENTAL_PROTOCOL.md` updated.
- [x] `docs/JIMINY_THREATS_TO_VALIDITY.md`.
- [x] `docs/JIMINY_MANUSCRIPT_OUTLINE.md`.
- [x] `docs/JIMINY_REQUIREMENTS_MATRIX.csv` updated with Phase VI rows.
- [x] `experiments/README.md`.

## 6. Open items (not release blockers for the candidate, but not verified)

- [ ] Remote CI workflow observed and recorded. **Not observed; not claimed.**
- [ ] Systematic literature review before any scientific-novelty claim.
- [ ] Human-subject HRI study (C33) with ethics approval.
- [ ] Packaged ROS 2 node (lifecycle, diagnostics, rosbag2/MCAP).
- [ ] Arbitrary-size proof/refutation of the authority-respecting restricted
  correspondence (A23/R′).
- [ ] Formal restricted counterfactual-composition soundness (C32).
- [ ] Proof-complexity certificates and cryptographic authentication.
- [ ] Clean install on additional Python versions.

## 7. Release actions for v0.3.0-rc.1 (historical)

- Commit, annotated tag and push were performed for `v0.3.0-rc.1` and later
  withdrawn because the commit did not satisfy the pre-release audit.
- No GitHub release was created.
- Remediation actions for `v0.3.1-rc.1` are recorded in §10.

## 8. Phase VI-B additions

### 8.1 Tests

- [x] Full suite: **551 passed, 0 skipped** (Phase VI 508 + 43 Phase VI-B).
- [x] Decision policies/evaluation/verification: `tests/test_phase_vib_decision.py`.
- [x] Observation quality: `tests/test_phase_vib_observation.py`.
- [x] Reasoning coordinator/budgets: `tests/test_phase_vib_reasoning.py`.
- [x] Certificate robustness: `tests/test_phase_vib_certificate_robustness.py` (12 tests).
- [x] Common decision adapter: `tests/test_phase_vib_adapter.py` (3 tests).
- [x] Version consistency: `tests/test_phase_vib_version.py`.

### 8.2 Decision architecture

- [x] Candidate evaluation separated from selection.
- [x] Versioned policy interface; historical policies preserved (version 1).
- [x] Additive policies documented: `norm_first`, `safety_first`,
  `causal_effectiveness_first`, `argumentation_first`, `risk_aware`,
  `conservative`.
- [x] Decisions record policy identifier/version, rationale, rejected
  alternatives and unavailable information.
- [x] Decision verification: criteria, frontier, admissibility, policy
  conformance, optimality (only with all alternatives).

### 8.3 Incomplete information and budgets

- [x] Seven observation qualities; unknown not false; invalid rejected.
- [x] Finite possible-world enumeration; explicit `INCONCLUSIVE`/`RESOURCE_LIMIT`.
- [x] Conservative decisions only under an explicit external policy.
- [x] Fast/deep coordinator; independent stages.
- [x] Explicit budgets and statuses; incomplete search never `COMPLETE`.

### 8.4 Verification and performance

- [x] Verification taxonomy in `verify_explanation_record`.
- [x] Decision explanations verified by policy re-application.
- [x] Expanded certificate tampering tests; semantic tamper with recomputed hash
  detected.
- [x] Causal caching with differential/regression tests.

### 8.5 Experiments and artifacts

- [x] Corrected decision metrics: `experiments/raw_results/phase_vib/decision_eval_vib.json`.
- [x] Controlled ablation: `experiments/raw_results/phase_vib/controlled_ablation.json`.
- [x] Runtime evaluation: `experiments/raw_results/phase_vib/runtime_eval.json`.
- [x] Visualization gallery: `experiments/figures/gallery/index.json`.
- [x] Phase VI-B fingerprint manifest:
  `experiments/reproducibility/phase_vib_manifest.json`.

### 8.6 Versioning and packaging

- [x] Package version `0.3.1` consistent in `pyproject.toml`,
  `jiminy.version.PACKAGE_VERSION` and `jiminy.__version__`.
- [x] Release label `v0.3.1-rc.1`; phase suffix only in the label.
- [x] Wheel `jiminy_engine-0.3.1-py3-none-any.whl` built.
- [x] Clean install in isolated venv with only `pyyaml`; CLI smoke passed.
- [x] No self-referential fingerprint problem.

### 8.7 Phase VI-B open items

- [ ] Expanded independent validation on larger/seeded instances (VIB-18).
- [ ] Process isolation for expensive operations (VIB-19).
- [ ] Additional Python versions (VIB-20; only 3.10.12 available).
- [ ] Remote CI observed and recorded.
- [ ] Proof-complexity certificates and cryptographic authentication.
- [ ] Systematic literature review before any novelty claim.
- [ ] Human-subject HRI study (C33) with ethics approval.
- [ ] Packaged ROS 2 node (out of scope for Phase VI-B).

### 8.8 Release actions for v0.3.0-rc.1 (Phase VI-B, historical)

- Commit, annotated tag and push were performed and later withdrawn.
- No GitHub release was created.
- Remediation actions for `v0.3.1-rc.1` are recorded in §10.

### 8.9 Phase VI-C additions

- [x] 24 executable notebooks in twelve capability directories, each with the
  20-heading template and executable assertions.
- [x] Fresh-kernel validation harness: `scripts/validate_notebooks.py`.
- [x] Notebook validation: **24/24 verified, 0 failed**, 724 cells
  (196 code + 528 markdown), 108.4 s total.
- [x] Full regression suite: **553 passed, 0 skipped** (Phase VI-B 551 + 2
  visualization regressions).
- [x] Flagship accountability notebook:
  `notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb`.
- [x] Scientific-evaluation notebooks preserving historical artifacts and adding
  bounded new runs.
- [x] Reusable simulated multirobot scenario:
  `notebooks/scenarios/multirobot_security.py`.
- [x] Legacy notebooks preserved under `notebooks/legacy/` with updated relative
  paths.
- [x] Visualization consolidation and `p=0` correction; regression coverage in
  `tests/test_visualization_graph.py`.
- [x] Contribution matrix: `docs/JIMINY_CONTRIBUTION_MATRIX.md`.
- [x] Notebook catalog, coverage matrix, validation report and demonstration
  guide.
- [x] Generated notebook assets ignored by Git; evaluation harness output moved
  to temporary directories.
- [x] Independent audit performed and blocking/major findings corrected.
- [x] No commit, tag, push or release performed in Phase VI-C.
- [x] No ROS 2 dependency added; no new reasoning paradigm; Phase VII not
  started.

Phase VI-C open items:

- [ ] Real-world robot or ROS 2 validation (explicitly out of scope).
- [ ] Population-level statistical evaluation on the larger scenario set.
- [ ] Hard real-time guarantees (not claimed; budgets are cooperative).
- [ ] Phase VII work (not started).

## 9. Release candidate preparation — v0.3.1-rc.1

### 9.1 Repository audit

- [x] Git status, branch, history, tags and remotes inspected.
- [x] Existing tag `v0.2.0-phase-v` recorded; `v0.3.0-rc.1` was created and
  withdrawn; `v0.3.1-rc.1` is the current annotated tag.
- [x] Tracked/untracked/ignored files classified.
- [x] Pre-existing user files preserved locally, removed from version control
  and ignored: `Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`.
- [x] Large files and generated artifacts identified.
- [x] `.gitignore` updated for caches, builds, agent data and credentials while
  preserving scientific figures.
- [x] OpenCode/Superpowers artifacts classified; external plugins not vendored.
- [x] Security/privacy scan performed; no credentials or internal addresses
  identified in candidate contents; no values reproduced.
- [x] Absolute machine paths identified for review; historical documents
  preserved.

### 9.2 Version consistency

- [x] `pyproject.toml`: `0.3.1`.
- [x] `jiminy.version.PACKAGE_VERSION`: `0.3.1`.
- [x] `jiminy.__version__`: `0.3.1`.
- [x] Release label: `v0.3.1-rc.1`.
- [x] `CHANGELOG.md`, `JIMINY_RELEASE_NOTES.md`, project status, roadmap and this
  checklist updated.
- [x] `README.md` has no conflicting version claim.
- [x] `CITATION.cff` has no version claim.

### 9.3 Validation evidence

- [x] Full suite: **551 passed, 0 skipped** (fresh run after the version bump).
- [x] Wheel built: `jiminy_engine-0.3.1-py3-none-any.whl`.
- [x] Clean install in isolated venv with only `pyyaml`.
- [x] CLI `--help`, `validate`, `run`, `explain` passed.
- [x] Package metadata and module version both `0.3.1`.
- [x] Release label `v0.3.1-rc.1`.
- [ ] sdist build: `build` module unavailable; not performed.
- [ ] Additional Python versions: only 3.10.12 available.
- [ ] Remote CI: not observed.

### 9.4 Release actions

- [x] Review `JIMINY_PRE_RELEASE_AUDIT.md` and approve commit strategy.
- [x] Large-artifact distribution decided: track the generated figures and
  reports as-is (no LFS or Release assets).
- [x] Absolute paths in historical documents/manifests preserved as historical
  records; current release documents do not add machine-specific paths.
- [x] `git commit` performed.
- [x] `git tag -a v0.3.1-rc.1` performed; withdrawn tag `v0.3.0-rc.1` deleted
  locally and remotely.
- [x] `git push` performed for the branch and the new tag.
- [ ] GitHub release creation (not requested; not created).

## 10. v0.3.1-rc.1 remediation (2026-12-14)

The `v0.3.0-rc.1` commit was checked against `JIMINY_PRE_RELEASE_AUDIT.md` and
found non-conforming. This section records the remediation.

- [x] Pre-existing user files removed from version control and added to
  `.gitignore`: `Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`.
  They remain on disk.
- [x] `docs/JIMINY_RELEASE_MANIFEST.json`/`.md` regenerated to record the release
  commit and the verified test result before tagging (audit §11).
- [x] `experiments/reproducibility/phase_vib_manifest.json` updated to the new
  package release label and recomputed source/executed hashes.
- [x] Release-state documents updated: `CHANGELOG.md`, `JIMINY_RELEASE_NOTES.md`,
  `JIMINY_PROJECT_STATUS.md`, `JIMINY_MASTER_ROADMAP.md`, this checklist, and a
  superseded note in `JIMINY_PRE_RELEASE_AUDIT.md`.
- [x] Version bumped to `0.3.1`; release label/tag `v0.3.1-rc.1`.
- [x] Withdrawn `v0.3.0-rc.1` tag deleted locally and remotely.
- [x] Full suite re-run at the Phase VI-B tag: **551 passed, 0 skipped**.
  Current Phase VI-C suite: **553 passed**; see §8.9.
- [x] Annotated tag `v0.3.1-rc.1` created and pushed; branch pushed.
- [ ] GitHub release creation (not requested; not created).

## Phase VII checklist

- [x] Baseline verified by execution (553 passed at start; 622 current).
- [x] Fast-path ASPIC+ omission audited and documented.
- [x] Explicit ASPIC+ integration modes implemented and tested.
- [x] All nine decision policies evaluated on common scenarios.
- [x] Normative violation taxonomy implemented as an opt-in extension.
- [x] Visualization themes, priority provenance and legacy mode implemented.
- [x] JAIR and stakeholder-priority examples regenerated and validated.
- [x] VIB-18 seeded independent validation implemented.
- [x] VIB-19 process isolation primitive implemented and tested.
- [ ] VIB-20 additional Python versions (only 3.10.12 available).
- [x] ROS 2 Python workspace built with colcon on Humble (5 packages).
- [x] ROS 2 interface/lifecycle/service tests pass (10 tests).
- [x] Demos A–E executed end-to-end.
- [x] ROS 2 Jazzy / Ubuntu 24.04 verified in a container (build, 10 tests, Demo A).
- [ ] rosbag2/MCAP recording and replay.
- [ ] Diagnostics / Prometheus metrics.
- [ ] Nav2, PlanSys2, BehaviorTree.CPP adapters.
- [ ] Gazebo Harmonic integration.
- [ ] Full QoS and latency (p95/p99) matrix.
- [x] Container build/execution verified (core image 18 passed; ROS 2 Jazzy image built and tested).
- [ ] Manual visual inspection of rendered acceptance images.
- [x] Documentation and persistent deliverables written.
- [x] No commit, push, tag or release performed in Phase VII (not authorized).

## 11. Stable release v0.4.0 checklist (2026-12-24)

### 11.1 Version and packaging

- [x] `pyproject.toml`: `0.4.0`.
- [x] `jiminy.version.PACKAGE_VERSION`: `0.4.0`.
- [x] `jiminy.__version__`: `0.4.0`.
- [x] Release label: `v0.4.0`; release stage `stable`.
- [x] Wheel built: `jiminy_engine-0.4.0-py3-none-any.whl`.
- [x] Clean install in isolated venv with only `pyyaml`; import and CLI
  `--help`/`validate` smoke passed.
- [x] `tests/test_phase_vib_version.py` asserts version consistency and the
  stable release label.

### 11.2 Test evidence

- [x] Full suite: **673 passed, 0 skipped** (`Python 3.10.12`).
- [x] Python matrix with `.[all]`: **673 passed** each on Python 3.9, 3.10 and
  3.11.
- [x] Minimal install (`pip install -e .`): **639 passed, 24 skipped** locally
  with Graphviz; **637 passed, 26 skipped** in CI without the optional Graphviz
  `dot` binary. Optional TUI tests skip via `pytest.importorskip("textual")`
  and the visualization acceptance test skips when `dot` is unavailable.

### 11.3 GitHub Actions repairs

- [x] Python 3.9 matrix jobs moved to `runs-on: ubuntu-24.04` in `tests.yml`
  and `aspic.yml` (setup-python has no Python 3.9 for `ubuntu-latest`/26.04).
- [x] Full-suite jobs install all extras (`.[all]`) in `tests.yml`, `aspic.yml`
  and `phase_v.yml`.
- [x] `JiminyTUI` exported lazily so optional TUI submodules import without
  `textual`.
- [x] Authority-exercise regression uses the tracked byte-identical
  `notebooks/13_authority_exercises/03_encoded_priorities/scenario.yaml` rather
  than the ignored user file `scenarios/jair_alt.yaml`.
- [x] Full-suite CI jobs install Graphviz; the visualization acceptance test
  skips explicitly when `dot` is unavailable so `minimal-install` stays clean.
- [x] Doxygen workflow uses `docs/development/Doxyfile` and
  `docs/development/mainpage.dox`; local generation succeeds and produces
  `doxygen/html/index.html`.
- [x] Pages artifact preserves `.nojekyll` (`include-hidden-files: true`).
- [x] Actions upgraded to `checkout@v7`, `setup-python@v7`,
  `upload-pages-artifact@v5` and `deploy-pages@v5`.
- [x] All workflow YAML files parse.
- [x] Remote CI green for `f20296b`: Jiminy Tests (3.9/3.10/3.11, **673 passed**
  each; run `51591381207`), ASPIC+ Formal Validation (3.9/3.10/3.11: 148 ASPIC
  + 136 causal + **673** full-suite tests each; run `51591381015`), JIMINY Phase
  V (7/7 jobs; full-install **673 passed**; minimal-install **637 passed, 26
  skipped**; run `51591381104`) and Doxygen Pages (build + deploy; run
  `51591381072`).

### 11.4 Release metadata

- [x] `scripts/release_code_hash.py` defaults to
  `docs/releases/JIMINY_RELEASE_MANIFEST.{json,md}`.
- [x] Manifest regenerated: executed-code
  `3876a5ec4e20704e6bb6f754f434b6a23094e57dd486bb73bd251761a13203b6` (216
  files), source-tree
  `b0e682a1feeea5f1e3808fedd29afe31b6df38a9a2f3ab624e0d42013cd90489` (224
  files), 673 passed.
- [x] `CHANGELOG.md`, `JIMINY_RELEASE_NOTES.md`, `JIMINY_PROJECT_STATUS.md`,
  `JIMINY_MASTER_ROADMAP.md`, `JIMINY_DEMONSTRATION_GUIDE.md`, `README.md`,
  `WIKI.md` and `JIMINY_REQUIREMENTS_MATRIX.csv` updated for `v0.4.0`.
- [x] Historical Phase VI/VI-B/VI-C/VI-C.1 and `v0.3.1-rc.1` records
  preserved as historical snapshots.
- [x] Annotated tag `v0.4.0`, branch push and GitHub release creation performed.
- [x] Superseded release candidate `v0.3.1-rc.1` remains available as a
  prerelease.
