# JIMINY Master Roadmap and Requirements Matrix

> Phase IV consolidated roadmap. This is the single ordered plan for the
> repository. It supersedes the per-phase roadmaps for *status*; the historical
> roadmaps (`ASPIC_PLUS_ROADMAP.md`, `CAUSAL_REASONING_ROADMAP.md`) remain the
> detailed records of A01–A25 and C01–C33.
>
> States: TODO, IN_PROGRESS, IMPLEMENTED, VERIFIED, EXPERIMENTAL, BLOCKED,
> DEFERRED. Implementation and independent verification are distinguished.

## 1. Snapshot

| Field | Value |
|---|---|
| Git revision (base) | `c746c76a6d7e06850789e692f174588ee3dc2dc4` |
| Executed-code SHA-256 | `8f137a8dc1d8513f89d0e36612aa65e71ac5c2ba52155c547034077f9d058585` |
| Release | `v0.2.0-phase-v` (annotated tag; `docs/JIMINY_RELEASE_MANIFEST.json`) |
| Branch | `feature/causal-reasoning-phase-iii` |
| Test suite | 496 passed, 0 skipped (Phase V; optional deps installed) |
| Environment | Python 3.10.12, pytest 9.0.2, `python-sat`, `causalgraphicalmodels`, `numpy`, `graphviz`, `matplotlib` installed for verification |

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
| P4-07 | Unified explanation | Phase IV §9 | `docs/JIMINY_EXPLANATION_MODEL.md` | IMPLEMENTED (partial) | kinds, questions, generation vs verification | existing verifiers | no single enforced schema | P4-03 | implement unified serializer |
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
| P5-03 | Explanation verification | Phase V §4 | `jiminy/explanation/verification.py` | VERIFIED | structural, id/answer-hash integrity, causal delegation | `test_explanation_schema.py` | recomputation for non-causal kinds | P5-01 | add ASPIC+ verifier callback wiring |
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
| P5-14 | Packaging and CI | Phase V §11 | `pyproject.toml`; `.github/workflows/phase_v.yml` | PARTIAL | packages declared; CI jobs defined | CI workflow | remote run not observed | P5-13 | observe remote CI |
| P5-15 | Evaluation harness (C0–C5) | Phase V §12 | `jiminy/evaluation/` | VERIFIED (infrastructure) | seeds, environment, timing, memory, metrics, JSON/CSV | `test_evaluation_harness.py` | no scientific results claimed | P5-11 | run ablations |
| P5-16 | Persistent deliverables | Phase V §13 | root reports + docs | VERIFIED (present) | Phase V report; schema/visualization/scenario/CLI docs; matrix | — | some docs design-only | P5-01…P5-15 | keep updated |
| P5-17 | Legacy CLI import safety | Phase V §10 | `cli/jiminy_cli.py` | VERIFIED | `main(argv=None)`; no import-time execution | `test_cli_main.py` | not a console entry point | P5-13 | — |
| P5-18 | Stable release manifest with executed-code hash | Phase V release | `scripts/release_code_hash.py`; `docs/JIMINY_RELEASE_MANIFEST.json` | VERIFIED (reproducible) | executed-code hash `8f137a...`; source-tree hash `35b194...`; 496 passed | `scripts/release_code_hash.py` | hash covers source tree, not runtime binary | P5-16 | publish annotated tag and GitHub release |

## 4. Priority ordering

### P0 (do first)
- P4-01 baseline ✅
- P4-02 causal audit ✅
- P4-03 conceptual model ✅
- P4-04 formal integration ✅ (restricted)
- P4-07 explanation verification (partial; unified serializer next)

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

1. **Observe the Phase V CI workflow remotely** (P5-14). The jobs are defined;
   remote success has not been observed and must not be claimed until it is.
2. **Run the C0–C5 ablation study** (P5-15) and record raw JSON/CSV results.
   Do not interpret simulated results as empirical human-subject evidence.
3. **Packaged ROS 2 node** (P4-11): lifecycle, diagnostics, rosbag2/MCAP,
   simulated demo. Keep actuation advisory. (The pure-Python adapter is done.)
4. **Prove/refute R′** for arbitrary head counts (P4-04 / A23). The general case
   is refuted; the restricted R/R′ families are exhaustively checked for 3–4
   heads.
5. **Restricted counterfactual composition soundness** (P4-05 / C32). The
   separated query interface exists; no composed semantics is claimed.
6. **Systematic literature review** (P4-12) before any novelty claim.
7. **HRI study** (C33) with ethics approval (external, blocked).

Completed in Phase V: unified explanation serializer (P4-07 / P5-01–P5-05),
persisted scenarios (P4-09 / P5-11), evaluation harness infrastructure
(P4-10 / P5-15), consolidated CLI (P5-13), legacy CLI import safety (P5-17),
and CI optional-dependency jobs (P5-14, remote observation pending).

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
