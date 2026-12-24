# JIMINY Master Roadmap and Requirements Matrix

> **Current stable release:** `v0.4.0` (2026-12-24), package version `0.4.0`,
> on `main`. It consolidates Phase VI-C/VI-C.1, Phase VII, repository
> consolidation, consolidated terminal interfaces and repaired GitHub Actions
> workflows. See §12.

> Phase VI-C and Phase VI-C.1 consolidated roadmap. This is the single ordered
> plan for the repository. It supersedes the per-phase roadmaps for *status*;
> the historical roadmaps (`ASPIC_PLUS_ROADMAP.md`,
> `CAUSAL_REASONING_ROADMAP.md`) remain the detailed records of A01–A25 and
> C01–C33. Phase VI and Phase VI-B results are preserved; Phase VI-C adds
> VIC-01..VIC-15 and Phase VI-C.1 adds VIC1-01..VIC1-10.
>
> States: TODO, IN_PROGRESS, IMPLEMENTED, VERIFIED, EXPERIMENTAL, BLOCKED,
> DEFERRED. Implementation and independent verification are distinguished.

## 1. Snapshot

| Field | Value |
|---|---|
| Git revision (HEAD) | `see annotated tag v0.4.0` |
| Executed-code SHA-256 | `3876a5ec4e20704e6bb6f754f434b6a23094e57dd486bb73bd251761a13203b6` (216 files) |
| Source-tree SHA-256 | `b0e682a1feeea5f1e3808fedd29afe31b6df38a9a2f3ab624e0d42013cd90489` (224 files) |
| Artifact-tree SHA-256 (Phase VI-B) | `55583ec42e46e0322131cb144b32b370de32aee4c9a3b90c76523c213767ca16` (raw/processed); gallery `ba2a801b0f18ef699427f731a877d20426b916945d7694a7a76bd6051bc19b20` |
| Release | `v0.4.0` **stable released**; supersedes the `v0.3.1-rc.1` release candidate |
| Branch | `main` |
| Test suite | 673 passed, 0 skipped (current, clean checkout); matrix verified on Python 3.9, 3.10 and 3.11; remote CI green |
| Package | `jiminy-engine` 0.4.0 (PEP 440) |
| Environment | Python 3.10.12, pytest 9.0.2, `python-sat`, `causalgraphicalmodels` (Python 3.10 shim), `numpy`, `graphviz`, `matplotlib`, Graphviz `dot` 2.43.0 |
| Notebook validation | 40/40 verified; 1289 cells (409 code); 136.91 s (v0.3.1-rc.1 snapshot) |
| Scenario gallery | 16/16 verified; 565 cells (213 code); 29.65 s (v0.3.1-rc.1 snapshot) |
| Working tree | Clean on `main` at release `v0.4.0`. Pre-existing user files remain local, untracked and ignored as recorded in the checklist. |

## 2. Inherited subsystems (summary)

### 2.1 ASPIC+ (A01–A25)

- **VERIFIED:** A01–A12, A13–A21, A24–A25.
- **EXPERIMENTAL:** A22 (quotient cycle), A23 (restricted correspondence).
- Evidence: `ASPIC_PLUS_ROADMAP.md`, `ASPIC_PLUS_INDEPENDENT_AUDIT.md`.

### 2.2 Causal (C01–C33)

- **VERIFIED:** C01–C31 (+ C30).
- **IMPLEMENTED (separated queries):** C32 — a composed semantics is still not
  claimed; `coordination.py` provides one query per changed object.
- **BLOCKED:** C33 (HRI study, no human-subject data).
- Phase IV correction: `temporal.py` `least_fixed_point` domain validation
  (see `CAUSAL_REASONING_INDEPENDENT_AUDIT.md` §5).
- Phase IV-B: `least_fixed_point` now checks the monotonicity precondition and
  records explicit guarantees (`check_monotone`, `require_monotone`).

### 2.3 Phase IV-B hardening (H01–H08)

- **FIXED:** H01 (unknown observations), H02 (literal collisions), H03
  (axiom/premise merge), H04 (function dependencies), H07 (optional-dependency
  tests in the verification environment), H08 (least-fixed-point
  preconditions/guarantees).
- **IMPROVED:** H05 (independent witness checks + certificate layer; completeness
  remains bounded exhaustive recomputation).
- **ADDRESSED:** H06 (persistent reports/roadmaps updated and historical reports
  marked superseded).
- **REVIEW PASS:** an independent review found and corrected additional defects
  in `merge_theories` (undercut/preference remapping, metadata), literal
  canonicalisation and claim IDs, certificate validation (self-causes, unknown
  queries/variables, unsorted inputs, function-equation fingerprints), ASPIC+
  certificate checks (`top_rule`, rebut consistency, credulous witness), the
  monotonicity total-order precondition, and `abduct` error propagation. Each
  has a regression test in `test_phase_ivb_review_regressions.py`.

## 3. Phase IV requirements matrix

| ID | Requirement | Formal source | Implementation | Verification | Evidence | Tests | Limitations | Dependencies | Next action |
|---|---|---|---|---|---|---|---|---|---|
| P4-01 | Consolidated baseline | Phase IV §3 | `JIMINY_PROJECT_STATUS.md` | VERIFIED | revision, env, 300→301 tests | — | counts in old reports stale | none | keep updated |
| P4-02 | Independent causal audit | Phase IV §4; Pearl, HP, CH | `CAUSAL_REASONING_INDEPENDENT_AUDIT.md` | VERIFIED | audit + 1 defect corrected | `test_causal_*` (122+3) | recomputation-based verification | P4-01 | maintain regression tests |
| P4-03 | Unified conceptual model | Phase IV §5 | `docs/JIMINY_ARCHITECTURE.md` | IMPLEMENTED | concept→engine table; no forced unification | — | no shared schema enforced | none | align explanation schema |
| P4-04 | Formal integration | Phase IV §6 | `docs/JIMINY_FORMAL_INTEGRATION.md` | VERIFIED (restricted) | bridges + counterexamples; R′ 3/4-head exhaustive | `test_aspic_integration_policies.py` | no general equivalence | P4-02 | prove R′ for arbitrary n |
| P4-05 | Counterfactual composition | Phase IV §7; C32 | `jiminy/causal/coordination.py` | IMPLEMENTED | two-step workflow; no equivalence | `test_counterfactual_coordination.py` | coordinated queries, not a composed semantics | P4-04 | formalise restricted soundness |
| P4-06 | Decision engine | Phase IV §8 | `jiminy/decision/` | VERIFIED | pareto/abstain/lexicographic; provenance | `test_decision.py` (9) | deterministic, caller-supplied risk | P4-04 | add risk models; multi-step planning |
| P4-07 | Unified explanation | Phase IV §9 | `docs/JIMINY_EXPLANATION_MODEL.md`; `jiminy/explanation/` | VERIFIED | schema 1.0; eight kinds; generation vs verification | `test_explanation_schema.py`; `test_phase_vi.py` | envelope plus typed payloads, not one semantics | P4-03 | maintain |
| P4-08 | Accountability & replay | Phase IV §10 | `causal/normative.py` (`decision_provenance`, `replay_decision`, `AuditTrail.replay`) | VERIFIED | ids/versions/replay/tamper | `test_decision_replay.py`, `test_causal_integration.py` | hash chain ≠ authenticity | P4-06 | external anchoring/signing |
| P4-09 | End-to-end scenarios | Phase IV §11 | `jiminy/end_to_end.py`, `tests/test_end_to_end_scenarios.py` | IMPLEMENTED | 10 scenarios (obstacle, handover, sensor failure, conflicting stakeholders, emergency stop, conflicting objectives, multiple causes, preventive, violation-without-harm, harm-without-violation) | `test_end_to_end_scenarios.py` (16) | scenario files not yet persisted | P4-06/P4-08 | persist scenario files |
| P4-10 | Scientific evaluation | Phase IV §12 | `docs/JIMINY_EXPERIMENTAL_PROTOCOL.md`; `scripts/benchmark_aspic.py` | IMPLEMENTED (protocol) | C0–C5, metrics, ablations | differential + benchmark | automated harness pending | P4-06 | build harness, export raw JSON/CSV |
| P4-11 | ROS 2 integration | Phase IV §13 | `docs/JIMINY_ROS2_INTEGRATION.md`; `jiminy/ros2_adapter.py`; `scripts/ros2_simulated_demo.py` | IMPLEMENTED (adapter + design) | interfaces, lifecycle, timing, failure modes, advisory demo | `test_ros2_adapter.py` (5) | packaged node not implemented | P4-06/P4-08 | implement packaged ROS 2 node |
| P4-12 | Research positioning | Phase IV §14 | `docs/JIMINY_RESEARCH_POSITIONING.md` | IMPLEMENTED (positioning) | established work, gaps, conjectures | — | no systematic review | none | conduct systematic review |
| P4-13 | Persistent deliverables | Phase IV §15 | this document + docs | VERIFIED (present) | requirements matrix | — | some docs design-only | P4-01…P4-12 | keep updated per work block |
| H01 | Unknown observation variables in abduction | Pearl abduction | `causal/model.py` | VERIFIED | clear errors for unknown/out-of-domain observations | `test_phase_ivb_regressions.py` | none | — | — |
| H02 | Causal literal collisions from sanitisation | injective encoding | `causal/aspic_bridge.py` | VERIFIED | type-tagged, percent-encoded values/contexts; bare ints preserved | `test_phase_ivb_regressions.py` | hash is not a cryptographic commitment | H01 | — |
| H03 | Axiom/premise merge conflict | ASPIC+ KB disjointness | `causal/aspic_bridge.py` | VERIFIED | axiom wins; conflict recorded; descriptions preserved | `test_phase_ivb_regressions.py` | engineering resolution | — | — |
| H04 | Undeclared function-equation dependencies | structural-equation graph | `causal/model.py` | VERIFIED | function equations receive only declared parents | `test_phase_ivb_regressions.py` | functions cannot be checked statically | — | — |
| H05 | Independence of explanation verification | verification taxonomy | `causal/verification.py`, `causal/certificates.py`, `aspic/certificates.py` | VERIFIED (positive witness); completeness recomputation-based | independent AC/attack/defeat/extension checks; negative tests | `test_causal_certificates.py`, `test_aspic_certificates.py` | completeness/minimality require exhaustive recomputation | H01–H04 | proof-complexity certificates (not claimed) |
| H06 | Stale/inconsistent reports | documentation | root reports + this matrix | ADDRESSED | superseded notes + corrected counts | — | historical reports preserved as claims | H01–H05 | keep updated |
| H07 | Skipped optional-dependency tests | environment | optional deps installed | VERIFIED | 0 skipped, 386 passed | `test_causal_external.py`, `test_aspic_backends.py` | CI must install optional deps | — | add CI optional job |
| H08 | Least-fixed-point preconditions/guarantees | Kleene fixed-point theorem | `causal/temporal.py` | VERIFIED | `check_monotone`, `require_monotone`, `guarantees` | `test_phase_ivb_regressions.py` | monotonicity check is bounded | — | — |
| P4-14 | Verification architecture | Phase IV-B §3 | `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` | VERIFIED | five verification kinds; shared-dependency audit; certificate table | certificate tests | empirical validation not implemented | H05 | — |
| P4-15 | Independently checkable certificates | Phase IV-B §3 | `causal/certificates.py`, `aspic/certificates.py` | VERIFIED (positive witness + bounded completeness) | AC1/AC2/AC3 distinction; acceptance modes | `test_causal_certificates.py`, `test_aspic_certificates.py` | no general proof; no cryptographic auth | P4-14 | — |
| P4-16 | A23 exhaustive correspondence | Phase IV-B §4 | `tests/test_aspic_correspondence_exhaustive.py`, `scripts/verify_aspic_correspondence.py` | VERIFIED (bounded); general case REFUTED | R/R′ 3–4 heads, 0 mismatches; counterexample | `test_aspic_correspondence_exhaustive.py` | bounded exhaustive, not a general proof | P4-04 | arbitrary-size proof |
| P4-17 | Separated counterfactual interface (C32) | Phase IV-B §5 | `causal/coordination.py` | VERIFIED (separated) | 7 query kinds; no composition/equivalence claimed | `test_counterfactual_query_interface.py` | composed semantics not implemented | P4-05 | formal composition (open) |
| P4-18 | End-to-end ASPIC+ integration | Phase IV-B §6 | `jiminy/end_to_end.py` | VERIFIED | arguments/attacks/defeats/grounded acceptance + explanation verification | `test_end_to_end_scenarios.py` | merged theory uses grounded for tractability | P4-09/P4-15 | — |

## 3.1 Phase V requirements matrix

| ID | Requirement | Formal source | Implementation | Verification | Evidence | Tests | Limitations | Dependencies | Next action |
|---|---|---|---|---|---|---|---|---|---|
| P5-01 | Versioned unified explanation schema | Phase V §4 | `jiminy/explanation/schema.py` | VERIFIED | schema `1.0`; eight kinds; typed payloads | `test_explanation_schema.py` | envelope + payloads, not one semantics | P4-07 | keep versioned |
| P5-02 | Explanation generation for all kinds | Phase V §4 | `jiminy/explanation/builders.py` | VERIFIED | adapters from each engine | `test_explanation_schema.py` | no paradigm translation | P5-01 | extend adapters |
| P5-03 | Explanation verification | Phase V §4 | `jiminy/explanation/verification.py` | VERIFIED | structural, integrity, causal/counterfactual/ASPIC+ semantics, completeness | `test_explanation_schema.py`; `test_phase_vi.py` | positive witness is not completeness | P5-01 | maintain built-in verifier |
| P5-04 | Explanation rendering | Phase V §4 | `jiminy/explanation/rendering.py` | VERIFIED | Markdown + text | `test_explanation_schema.py` | not independently verified | P5-01 | — |
| P5-05 | Legacy explanation migration | Phase V §4 | `jiminy/explanation/migration.py` | VERIFIED | non-destructive wrapping | `test_explanation_schema.py` | migrated records are UNVERIFIED | P5-01 | — |
| P5-06 | Shared intermediate graph | Phase V §5 | `jiminy/visualization/graph.py` | VERIFIED | typed nodes/edges; deterministic serialization | `test_visualization_graph.py` | backend-independent | P4-03 | — |
| P5-07 | Visual grammar and compact legends | Phase V §5 | `jiminy/visualization/graph.py`; `docs/JIMINY_VISUAL_GRAMMAR.md` | VERIFIED | shape/colour/style/label; used-only legends | `test_visualization_graph.py` | colour not sole carrier | P5-06 | — |
| P5-08 | Twelve visualization views | Phase V §6 | `jiminy/visualization/views.py` | VERIFIED | data compared with reasoning results | `test_visualization_graph.py`; `test_scenario_reports.py` | presentation only | P5-06 | — |
| P5-09 | DOT/SVG/PNG/JSON/Mermaid backends | Phase V §6 | `jiminy/visualization/graph.py` | VERIFIED (SVG/PNG require Graphviz) | `render_graph`; clear `BackendUnavailable` | `test_visualization_graph.py`; `test_scenario_reports.py` | optional deps optional | P5-06 | — |
| P5-10 | Visualization verification | Phase V §7 | `tests/test_visualization_graph.py` | VERIFIED | identity, direction, attack vs defeat, determinism, escaping, large/empty/disconnected | `test_visualization_graph.py` | data-based, not image snapshots | P5-08 | — |
| P5-11 | Persisted scenario files | Phase V §8 | `scenarios/phase_v/`; `jiminy/scenario/schema.py` | VERIFIED | ten versioned files; loader/validator/runner | `test_scenario_schema.py` | simulated | P4-09 | — |
| P5-12 | Scenario reports | Phase V §9 | `jiminy/scenario/reports.py` | VERIFIED | JSON, Markdown, graphs, certificates, verification, accountability | `test_scenario_reports.py` | SVG/PNG optional | P5-11 | — |
| P5-13 | Consolidated CLI | Phase V §10 | `cli/main.py` | VERIFIED | `main()`; subcommands; exit codes; JSON | `test_cli_main.py` | legacy CLIs preserved | P5-11 | — |
| P5-14 | Packaging and CI | Phase V §11 | `pyproject.toml`; `.github/workflows/phase_v.yml`; wheel | VERIFIED (wheel/clean install); CI remote not observed | packages declared; wheel built; clean install verified | CI workflow; `test_phase_vi.py` | remote run not observed | P5-13 | observe remote CI |
| P5-15 | Evaluation harness (C0–C5) | Phase V §12 | `jiminy/evaluation/`; `experiments/` | VERIFIED (infrastructure + execution) | seeds, environment, timing, memory, metrics, JSON/CSV; ablations executed | `test_evaluation_harness.py`; Phase VI experiments | simulated; deterministic single runs | P5-11 | see `JIMINY_EXPERIMENTAL_RESULTS.md` |
| P5-16 | Persistent deliverables | Phase V §13 | root reports + docs | VERIFIED (present) | Phase V report; schema/visualization/scenario/CLI docs; matrix | — | some docs design-only | P5-01…P5-15 | keep updated |
| P5-17 | Legacy CLI import safety | Phase V §10 | `cli/jiminy_cli.py` | VERIFIED | `main(argv=None)`; no import-time execution | `test_cli_main.py` | not a console entry point | P5-13 | — |
| P5-18 | Stable release manifest with executed-code hash | Phase VI release candidate | `scripts/release_code_hash.py`; `experiments/reproducibility/final_manifest.json` | VERIFIED (reproducible) | executed-code hash `ddb304...`; source-tree hash `c4fcf9...`; 508 passed | `scripts/release_code_hash.py` | hash covers source tree, not runtime binary | P5-16 | publish annotated tag and GitHub release only with authorization |

## 3.2 Phase VI requirements matrix

| ID | Requirement | Implementation | Verification | Evidence | Limitations | Next action |
|---|---|---|---|---|---|---|
| P6-01 | Phase V consolidation audit | `jiminy/explanation/verification.py`, `jiminy/scenario/reports.py`, `cli/main.py`, `jiminy/engine.py` | VERIFIED | built-in ASPIC+ verifier; status propagation; completeness; report verification; packaging fix; `tests/test_phase_vi.py` | legacy visualization paths preserved | maintain regression tests |
| P6-02 | Unified verification | explanation + certificate layers | VERIFIED (positive witness + bounded completeness) | structural/integrity/semantic/certificate/completeness separated | no proof-complexity certificates | add cryptographic authentication |
| P6-03 | Visualization integration | unified engine in CLI/reports/public API | VERIFIED (graph-data) | all twelve views per persisted scenario | no image-snapshot parity claim | add notebook integration |
| P6-04 | Experimental protocol | `experiments/protocols/phase_vi_protocol.md` | FROZEN | RQ1–RQ7, controls, metrics, limits | not externally pre-registered | external pre-registration in future |
| P6-05 | C0–C5 ablation | `experiments/scripts/run_ablation.py` | EXECUTED | 540 runs, 0 errors; capabilities not_applicable | simulated; C0/C4 information difference | extend to real-world traces |
| P6-06 | Scenario benchmark | `experiments/generators/scenario_families.py` | EXECUTED | 150 scenarios; 140 runnable; 10 explicit failures | simulated | add trace-derived scenarios |
| P6-07 | Ground truth | reference implementations | INDEPENDENTLY VERIFIED (finite) | 3584/3584 semantics; 12/12 causation; 10/10 expectations | bounded to small instances | extend exhaustive checks |
| P6-08 | Decision evaluation | `run_decision_eval.py` | EXECUTED | 80 runs; separate category rates | categories not equivalent | add calibrated risk models |
| P6-09 | Explainability evaluation | `run_explainability.py` | EXECUTED | availability 0.9; fidelity 1.0; verification 1.0 | no human-subject evidence | ethics-approved HRI study |
| P6-10 | Certificate evaluation | `run_certificate_eval.py` | EXECUTED | 149 certificates; all tampering detected | positive witness not completeness | proof-complexity certificates |
| P6-11 | Robustness evaluation | `run_robustness.py` | EXECUTED | 110 records; failures retained | synthetic perturbations | add imputation |
| P6-12 | Scalability evaluation | `run_scalability.py` | EXECUTED (2 explicit failures) | 34/36 ok; 0 timeouts | single machine | compare backends |
| P6-13 | Experimental artifacts | `experiments/` | VERIFIED (fingerprinted) | raw/processed/figures/tables/reports | generated not curated | keep reproducible |
| P6-14 | Scientific figures | `make_figures.py` | REPRODUCIBLE | 13 figures in SVG/PDF | descriptive only | add uncertainty bands |
| P6-15 | Reproducibility package | `experiments/reproducibility/` | VERIFIED (clean install) | wheel + clean install with pyyaml only | remote CI not observed | repeat on more Python versions |
| P6-16 | Scientific interpretation | `JIMINY_EXPERIMENTAL_RESULTS.md` | DOCUMENTED | established/verified/bounded/simulated/exploratory classification | no novelty or real-world claim | systematic review |
| P6-17 | Manuscript outline | `docs/JIMINY_MANUSCRIPT_OUTLINE.md` | DOCUMENTED | 17 sections + contribution map | missing evidence identified | literature review |
| P6-18 | Persistent deliverables | reports + task matrix | VERIFIED (present) | task matrix with statuses and raw locations | some items open | keep updated |

## 4. Priority ordering

### P0 (do first)
- P4-01 baseline ✅
- P4-02 causal audit ✅
- P4-03 conceptual model ✅
- P4-04 formal integration ✅ (restricted)
- P4-07 explanation verification ✅ (unified schema; built-in ASPIC+ verifier; completeness indicators)

### P1
- P4-06 decision engine ✅ (minimal; extend)
- P4-05 counterfactual coordination ✅ (two-step)
- P4-08 accountability/replay ✅
- P4-09 end-to-end scenarios ✅ (10 scenarios in tests; persist files)
- P4-10 scientific evaluation harness (protocol done; harness pending)

### P2
- P4-11 ROS 2 adapter ✅ (pure-Python adapter + simulated demo; packaged node pending)
- Performance optimization (pending)
- Usability (pending)
- Visualization (existing; extend)

### P3
- Additional logical formalisms (pending)
- Additional causal variants (partial: updated HP, normality, probabilistic,
  cyclic, relational)
- Advanced learning (limited deterministic learner only)

Do not prioritize P3 over unresolved P0/P1.

## 5. Remaining work (ordered)

1. **Observe the CI workflow remotely** (P5-14). The jobs are defined; remote
   success has not been observed and must not be claimed until it is.
2. **Extend the benchmark with real-world or trace-derived scenarios** (P6-05/
   P6-06). The Phase VI ablation is complete; simulated results are not
   empirical human-subject evidence.
3. **Packaged ROS 2 node** (P4-11): lifecycle, diagnostics, rosbag2/MCAP,
   simulated demo. Keep actuation advisory. (The pure-Python adapter is done.)
4. **Prove/refute R′** for arbitrary head counts (P4-04 / A23). The general case
   is refuted; the restricted R/R′ families are exhaustively checked for 3–4
   heads.
5. **Restricted counterfactual composition soundness** (P4-05 / C32). The
   separated query interface exists; no composed semantics is claimed.
6. **Systematic literature review** (P4-12) before any novelty claim.
7. **HRI study** (C33) with ethics approval (external, blocked).
8. **Proof-complexity certificates and cryptographic authentication** (P6-02/
   P6-10); positive witnesses do not establish completeness.

Completed in Phase V: unified explanation serializer (P4-07 / P5-01–P5-05),
persisted scenarios (P4-09 / P5-11), evaluation harness infrastructure
(P4-10 / P5-15), consolidated CLI (P5-13), legacy CLI import safety (P5-17),
and CI optional-dependency jobs (P5-14, remote observation pending).

Completed in Phase VI: Phase V consolidation audit (P6-01), built-in ASPIC+
semantic verification and status propagation (P6-02), visualization integration
audit (P6-03), frozen protocol (P6-04), C0–C5 ablation (P6-05), parameterised
benchmark (P6-06), independent reference validation (P6-07), decision (P6-08),
explainability (P6-09), certificate (P6-10), robustness (P6-11) and scalability
(P6-12) experiments, artifacts (P6-13), figures (P6-14), reproducibility package
with clean install (P6-15), scientific interpretation (P6-16), manuscript
outline (P6-17) and persistent deliverables (P6-18). Remote CI observation,
systematic literature review, HRI study, packaged ROS 2 node, arbitrary-size A23
proof, composed C32 semantics, proof-complexity certificates and cryptographic
authentication remain open.

## 6. Requirements matrix for inherited items (pointer)

The detailed A01–A25 and C01–C33 matrices (with per-item evidence, tests,
limitations and next actions) are preserved in:
- `ASPIC_PLUS_ROADMAP.md`
- `CAUSAL_REASONING_ROADMAP.md`

Phase IV corrected their stale test counts (see `JIMINY_PROJECT_STATUS.md` §2.1)
and added the causal audit corrections (see
`CAUSAL_REASONING_INDEPENDENT_AUDIT.md` §5).

## 7. Maintenance rule

Update this roadmap and `JIMINY_PROJECT_STATUS.md` after every significant work
block and before context compaction. Do not commit or push unless explicitly
requested.

## 8. Phase VI-B roadmap (VIB-01–VIB-20)

Full task matrix: `experiments/protocols/phase_vib_task_matrix.csv`.
Frozen protocol: `experiments/protocols/phase_vib_protocol.md`.

| ID | Priority | Item | Status | Evidence |
|---|---|---|---|---|
| VIB-01 | P0 | Baseline verification | COMPLETE | 508 baseline; 551 Phase VI-B tests, 0 skipped |
| VIB-02 | P0 | Experimental methodology audit | COMPLETE | `JIMINY_EXPERIMENTAL_METHOD_AUDIT.md`; corrected metrics from preserved raw records |
| VIB-03 | P0 | Decision-engine audit | COMPLETE | `JIMINY_DECISION_AUDIT.md` |
| VIB-04 | P0 | Versioned decision-policy interface | COMPLETE | `jiminy/decision/policies.py`; historical policies preserved |
| VIB-05 | P0 | Explicit candidate evaluation | COMPLETE | `jiminy/decision/evaluation.py` |
| VIB-06 | P0 | Decision verification | COMPLETE | `jiminy/decision/verification.py`; admissibility vs optimality |
| VIB-07 | P0 | Incomplete-information model | COMPLETE | `jiminy/causal/observation.py` |
| VIB-08 | P0 | Reasoning coordinator | COMPLETE | `jiminy/reasoning/coordinator.py` |
| VIB-09 | P0 | Reasoning budgets | COMPLETE | `jiminy/reasoning/budgets.py` |
| VIB-10 | P1 | Causal performance | COMPLETE | Caches in `jiminy/causal/model.py`; differential tests |
| VIB-11 | P0 | Verification taxonomy | COMPLETE | `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` |
| VIB-12 | P0 | Certificate robustness | COMPLETE | 12 new tampering regressions |
| VIB-13 | P1 | Controlled ablation | EXECUTED | `controlled_ablation.json`; C1/C2 `NOT_APPLICABLE` |
| VIB-14 | P1 | Runtime evaluation | EXECUTED | `runtime_eval.json`; 3 repetitions; no hard real-time claim |
| VIB-15 | P1 | Visualization gallery | COMPLETE | 12 views × 10 scenarios + 4 explicit examples |
| VIB-16 | P0 | Release consistency | COMPLETE | Package 0.3.1; label `v0.3.1-rc.1`; isolated clean install |
| VIB-17 | P1 | Persistent deliverables | COMPLETE | Phase VI-B reports/docs/task matrix |
| VIB-18 | P2 | Expanded independent validation | DEFERRED | Phase VI reference results preserved; larger/seeded instances not run |
| VIB-19 | P2 | Process isolation for expensive operations | NOT IMPLEMENTED | Cooperative cancellation only |
| VIB-20 | P2 | Additional Python versions | NOT TESTED | Only Python 3.10.12 available |

### 8.1 Next actions

1. Extend the controlled ablation to the 90 non-perturbation scenarios and add
   seeded larger independent-validation instances (VIB-18).
2. Add a worker-process option for expensive causal searches (VIB-19).
3. Test clean install on Python 3.9/3.11/3.12 when available (VIB-20).
4. Observe remote CI; do not claim success until observed.
5. Add proof-complexity certificates and cryptographic authentication.
6. Conduct the systematic literature review before any novelty claim.
7. Keep Phase VI and Phase VI-B artifacts separate and immutable.
8. Commit, tag, release and push only with explicit user authorization (granted
   for the `v0.3.1-rc.1` remediation).

## 9. Phase VI-C roadmap (VIC-01–VIC-15)

| ID | Priority | Item | Status | Evidence |
|---|---|---|---|---|
| VIC-01 | P0 | Baseline verification | COMPLETE | 553 passed, 0 skipped |
| VIC-02 | P0 | Notebook architecture and 20-heading template | COMPLETE | `notebooks/README.md`; 24 notebooks |
| VIC-03 | P0 | Shared presentation/reproducibility utilities | COMPLETE | `notebooks/common/jiminy_notebook.py` |
| VIC-04 | P0 | Reusable simulated multirobot scenario | COMPLETE | `notebooks/scenarios/multirobot_security.py` |
| VIC-05 | P0 | Core notebooks 00–09 | COMPLETE | 17 notebooks; 24/24 verified |
| VIC-06 | P0 | Four case studies | COMPLETE | `notebooks/10_case_studies/01`–`04` |
| VIC-07 | P0 | Flagship accountability notebook | COMPLETE | `notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb` |
| VIC-08 | P1 | Scientific-evaluation notebooks | COMPLETE | `notebooks/11_scientific_evaluation/01`–`02` |
| VIC-09 | P0 | Legacy preservation and path migration | COMPLETE | `notebooks/legacy/`; README |
| VIC-10 | P0 | Visualization consolidation and `p=0` correction | COMPLETE | `jiminy/visualization/views.py`; `tests/test_visualization_graph.py` |
| VIC-11 | P0 | Fresh-kernel notebook validation harness | COMPLETE | `scripts/validate_notebooks.py`; 24/24 verified |
| VIC-12 | P0 | Persistent Phase VI-C deliverables | COMPLETE | `JIMINY_PHASE_VIC_REPORT.md` and companion reports |
| VIC-13 | P0 | Contribution matrix and non-substitutability | COMPLETE | `docs/JIMINY_CONTRIBUTION_MATRIX.md` |
| VIC-14 | P1 | Independent notebook audit and corrections | COMPLETE | Audit findings and corrections in Phase VI-C report |
| VIC-15 | P0 | Final validation and regression | COMPLETE | 24/24 notebooks; 553 tests |

### 9.1 Next actions

1. Maintain the notebooks and rerun `scripts/validate_notebooks.py` when APIs
   change.
2. Extend the scientific-evaluation notebooks to the larger generated scenario
   set under a pre-registered protocol.
3. Measure runtime on target hardware with repetitions, jitter and process
   isolation before deployment claims.
4. Keep Phase VI, Phase VI-B, Phase VI-C and Phase VI-C.1 artifacts separate and
   immutable.
5. Do not start Phase VII, add ROS 2 dependencies, or commit/tag/push/release
   without explicit authorization.

## 9.2 Phase VI-C.1 roadmap (VIC1-01–VIC1-10)

| ID | Priority | Item | Status | Evidence |
|---|---|---|---|---|
| VIC1-01 | P0 | Audit ten original YAML sources and map scenarios | COMPLETE | `docs/SCENARIO_SOURCE_AUDIT.md`; 10/10 parsed |
| VIC1-02 | P0 | Preserve original YAML files and document adaptations | COMPLETE | originals unchanged; derived scenarios documented |
| VIC1-03 | P0 | Build primary scenario notebooks C01–C11 | COMPLETE | eleven notebooks; verified |
| VIC1-04 | P0 | Build extension notebooks E01–E04 | COMPLETE | four notebooks; verified |
| VIC1-05 | P0 | Cross-scenario comparison notebook | COMPLETE | `15_scenario_comparison.ipynb`; verified |
| VIC1-06 | P0 | Use actual JIMINY APIs for normative, ASPIC+, causal, decision and runtime results | COMPLETE | notebooks; no engine duplication |
| VIC1-07 | P0 | Unified visualizations with missing authority `UNAVAILABLE` | COMPLETE | 89 SVG assets; no `p=0` regression |
| VIC1-08 | P0 | Fresh-kernel validation and reports | COMPLETE | 16/16 scenario; 40/40 full suite; 553 tests |
| VIC1-09 | P0 | Scenario catalog, coverage matrix and Phase VI-C.1 report | COMPLETE | `JIMINY_SCENARIO_CATALOG.md`, `JIMINY_SCENARIO_COVERAGE_MATRIX.md`, `JIMINY_PHASE_VIC1_REPORT.md` |
| VIC1-10 | P0 | Documentation updates and source-preservation audit | COMPLETE | README, status, roadmap, notebook catalog/validation, demonstration guide |

### 9.3 Phase VI-C.1 next actions

1. Maintain the scenario gallery and rerun
   `python scripts/validate_notebooks.py --category scenario_gallery` when APIs
   change.
2. Keep the derived scenarios documented; do not silently repair historical
   source defects.
3. Add further derived scenarios only with explicit causal models, candidate
   actions and scientific limitations.
4. Keep Phase VI-C.1 artifacts separate and immutable.
5. Do not commit, tag, push or release without explicit authorization.

## 10. Release candidate (v0.3.1-rc.1)

| Item | Status | Evidence |
|---|---|---|
| Package version `0.3.1` | VERIFIED | `pyproject.toml`, `jiminy.version`, `jiminy.__version__` |
| Release label/tag `v0.3.1-rc.1` | TAGGED | annotated tag created and pushed |
| Full regression suite at tag | VERIFIED | 551 passed, 0 skipped; current suite 553 passed |
| Wheel build | VERIFIED | `jiminy_engine-0.3.1-py3-none-any.whl` |
| Clean install | VERIFIED | isolated venv, only `pyyaml`; CLI smoke |
| Repository hygiene | IMPLEMENTED | `.gitignore` updated; user files untracked; scientific artifacts preserved |
| Security/privacy audit | PERFORMED | no credentials/internal addresses in candidate contents |
| OpenCode/Superpowers audit | PERFORMED | external plugins not vendored; plans tracked; local caches ignored |
| Pre-release audit | DOCUMENTED | `JIMINY_PRE_RELEASE_AUDIT.md` (superseded note added) |
| Commit/tag/push | COMPLETE | `v0.3.1-rc.1`; withdrawn `v0.3.0-rc.1` deleted locally and remotely |
| Release-process remediation | COMPLETE | user files untracked; manifest regenerated; release docs updated |
| Large artifact distribution | DECIDED | track figures/reports as-is; stale wheel ignored |
| Absolute-path review | DECIDED | historical docs/manifests preserved as historical records |
| sdist build | NOT PERFORMED | `build` module unavailable |
| Additional Python versions | NOT TESTED | only 3.10.12 available (historical; v0.4.0 verified 3.9/3.10/3.11) |
| Remote CI | NOT OBSERVED | not claimed (historical; workflows repaired for v0.4.0) |

## 11. Phase VII roadmap (VII-01–VII-26)

| ID | Priority | Requirement | Status | Evidence |
|---|---|---|---|---|
| VII-01 | P0 | Baseline verification | DONE | 553 at start; 622 current |
| VII-02 | P1 | VIB-18/19/20 completion | PARTIAL | VIB-18/19 done; VIB-20 not tested |
| VII-03 | P0 | Fast-path audit | DONE | ASPIC+ omitted historically |
| VII-04 | P0 | ASPIC+ integration modes | DONE | 4 modes; 9 tests |
| VII-05 | P0 | Nine-policy evaluation | DONE | policy comparison artifact |
| VII-06 | P1 | Normative taxonomy | DONE | 9 categories; opt-in |
| VII-07 | P0 | ROS 2 workspace | DONE | 5 packages; colcon build on Humble and Jazzy container |
| VII-08 | P0 | ROS 2 interfaces | DONE | 13 msgs/5 srv/4 actions |
| VII-09 | P0 | Lifecycle node | DONE | lifecycle tests |
| VII-10 | P0 | Runtime architecture | PARTIAL | isolation not wired; GIL limits |
| VII-11 | P0 | Recommendation semantics | DONE | explicit outcome enum |
| VII-12 | P1 | Context management | PARTIAL | stale rejection; concurrency untested |
| VII-13 | P1 | Runtime accountability | PARTIAL | Demo E; no persistence |
| VII-14 | P1 | rosbag2 replay | NOT IMPLEMENTED | — |
| VII-15 | P1 | QoS/failure handling | PARTIAL | profiles + app handling |
| VII-16 | P2 | Diagnostics | NOT IMPLEMENTED | — |
| VII-17 | P0 | Visualization consolidation | DONE | unified default + legacy mode |
| VII-18 | P1 | Visual grammar | DONE | themes + provenance |
| VII-19 | P0 | Visualization acceptance | DONE | JAIR/priority artifacts |
| VII-20 | P1 | ROS 2 demos | PARTIAL | A–E verified; Gazebo not |
| VII-21 | P2 | Nav2/PlanSys2/BT | NOT IMPLEMENTED | design only |
| VII-22 | P1 | Runtime experiments | PARTIAL | no latency matrix |
| VII-23 | P0 | Testing | DONE | 622 core + 10 ROS |
| VII-24 | P2 | Containers | DONE | core and ROS 2 Jazzy images built and run |
| VII-25 | P0 | Documentation | DONE | 11 Phase VII docs |
| VII-26 | P0 | Persistent deliverables | DONE | reports + task matrix |

Next actions (priority order):

1. Execute the latency/QoS/failure-injection matrix.
2. Integrate rosbag2/MCAP record and replay.
3. Wire process isolation into expensive ROS 2 stages.
4. Implement non-invasive Nav2/PlanSys2/BehaviorTree advisory adapters.
5. Add Gazebo Harmonic demonstrations.
6. Run the full core suite on Python 3.12 (3.9 and 3.11 verified for v0.4.0).

## 12. Release v0.4.0 (2026-12-24)

| Item | Status | Evidence |
|---|---|---|
| Package version `0.4.0` | VERIFIED | `pyproject.toml`, `jiminy.version`, `jiminy.__version__` |
| Release label/tag `v0.4.0` | RELEASED | annotated tag, branch push and GitHub release |
| Full regression suite | VERIFIED | 673 passed, 0 skipped on a clean checkout |
| Python matrix (`.[all]`) | VERIFIED | 673 passed each on Python 3.9, 3.10 and 3.11 (local and remote CI) |
| Minimal install | VERIFIED | 639 passed, 24 skipped locally with Graphviz; 637 passed, 26 skipped in CI without Graphviz `dot` (optional TUI/Graphviz tests skip explicitly) |
| Remote CI | VERIFIED | All four workflows green on `f20296b`: Jiminy Tests, ASPIC+ Formal Validation, JIMINY Phase V (7/7 jobs), Doxygen Pages (build + deploy) |
| Wheel build | VERIFIED | `jiminy_engine-0.4.0-py3-none-any.whl` |
| Clean install | VERIFIED | isolated venv, only `pyyaml`; CLI import and validate smoke |
| Release manifest | REGENERATED | `docs/releases/JIMINY_RELEASE_MANIFEST.{json,md}` |
| GitHub Actions | REPAIRED | Ubuntu 24.04 runner for Python 3.9, `.[all]` extras, TUI/Graphviz test guards, tracked authority scenario, Doxygen paths, action upgrades; remote CI green |
| Release tooling | FIXED | `scripts/release_code_hash.py` writes under `docs/releases/` |
| Superseded candidate | RETAINED | `v0.3.1-rc.1` remains available as a prerelease |
