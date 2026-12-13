# JIMINY Release Candidate Checklist — Phase VI / VI-B

> Release candidate: `v0.3.0-rc.1` (candidate; **not tagged or released**).
> Package version: `0.3.0` (PEP 440). No commit, tag, release or push was
> performed. This checklist records what was verified and what remains open.
> Phase VI results are preserved; Phase VI-B additions are listed separately.

## 1. Source and environment

- [x] Git revision recorded: `3f6a759ad59c85a7a76e25b08087ec1970bab09e`.
- [x] Working tree status recorded; pre-existing user files preserved
  (`Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`).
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

## 7. Release actions explicitly not taken

- No commit.
- No annotated tag.
- No GitHub release.
- No push.

These require explicit user authorization.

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

- [x] Package version `0.3.0` consistent in `pyproject.toml`,
  `jiminy.version.PACKAGE_VERSION` and `jiminy.__version__`.
- [x] Release label `v0.3.0-rc.1`; phase suffix only in the label.
- [x] Wheel `jiminy_engine-0.3.0-py3-none-any.whl` built.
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

### 8.8 Release actions explicitly not taken (Phase VI-B)

- No commit.
- No annotated tag.
- No GitHub release.
- No push.

## 9. Release candidate preparation — v0.3.0-rc.1

### 9.1 Repository audit

- [x] Git status, branch, history, tags and remotes inspected.
- [x] Existing tag `v0.2.0-phase-v` recorded; proposed tag `v0.3.0-rc.1` does not exist.
- [x] Tracked/untracked/ignored files classified.
- [x] Pre-existing user files preserved: `Example.md`, `notebooks/Example.py`,
  `scenarios/jair_alt.yaml` (not staged).
- [x] Large files and generated artifacts identified.
- [x] `.gitignore` updated for caches, builds, agent data and credentials while
  preserving scientific figures.
- [x] OpenCode/Superpowers artifacts classified; external plugins not vendored.
- [x] Security/privacy scan performed; no credentials or internal addresses
  identified in candidate contents; no values reproduced.
- [x] Absolute machine paths identified for review; historical documents
  preserved.

### 9.2 Version consistency

- [x] `pyproject.toml`: `0.3.0`.
- [x] `jiminy.version.PACKAGE_VERSION`: `0.3.0`.
- [x] `jiminy.__version__`: `0.3.0`.
- [x] Release label: `v0.3.0-rc.1`.
- [x] `CHANGELOG.md`, `JIMINY_RELEASE_NOTES.md`, project status, roadmap and this
  checklist updated.
- [x] `README.md` has no conflicting version claim.
- [x] `CITATION.cff` has no version claim.

### 9.3 Validation evidence

- [x] Full suite: **551 passed, 0 skipped** (49.59 s).
- [x] Wheel built: `jiminy_engine-0.3.0-py3-none-any.whl`.
- [x] Clean install in isolated venv with only `pyyaml`.
- [x] CLI `--help`, `validate`, `run`, `explain` passed.
- [x] Package metadata and module version both `0.3.0`.
- [x] Release label `v0.3.0-rc.1`.
- [ ] sdist build: `build` module unavailable; not performed.
- [ ] Additional Python versions: only 3.10.12 available.
- [ ] Remote CI: not observed.

### 9.4 Release actions pending authorization

- [ ] Review `JIMINY_PRE_RELEASE_AUDIT.md` and approve commit strategy.
- [ ] Decide large-artifact distribution (track/LFS/Release assets).
- [ ] Decide whether to sanitize absolute paths in current release documents.
- [ ] `git commit` per approved staging plan.
- [ ] `git tag -a v0.3.0-rc.1`.
- [ ] `git push` (only with explicit authorization).
- [ ] GitHub release creation (only with explicit authorization).
