# JIMINY Phase VI-B Report — Scientific Hardening, Decision Architecture and Runtime Readiness

> Phase VI-B execution record. Protocol:
> AUDIT → REPRODUCE → FORMALIZE → TEST → IMPLEMENT → VERIFY → EXPERIMENT →
> DOCUMENT. Phase VI results are preserved unchanged. No commit, tag, release or
> push was performed. No additional reasoning paradigm was introduced.

## 1. Mission and baseline

Phase VI-B addresses the methodological, architectural and computational
limitations revealed by Phase VI. It prioritises scientific validity, decision
quality, bounded reasoning, incomplete information, semantic verification and
visualization integration.

Baseline verified by execution:

| Field | Value |
|---|---|
| Phase VI baseline | **508 passed, 0 skipped** |
| Phase VI-B suite | **551 passed, 0 skipped** |
| Command | `.venv/bin/python -m pytest -q` |
| Python / pytest | 3.10.12 / 9.0.2 |
| Package | `jiminy-engine` **0.3.0**; release label `v0.3.0-rc.1` (candidate) |
| Executed-code SHA-256 | `2d89a92fea403716c4049c4691e41c60ce9d36e8566fe25d6820db3cc52609d0` (185 files) |
| Source-tree SHA-256 | `927f3ac794408faf159b594de0507a6f1f6797b492128fb72b42f7f5f9e209d9` (191 files) |

Phase VI raw results are immutable historical evidence. Phase VI-B artifacts are
under `experiments/raw_results/phase_vib/`,
`experiments/processed_results/phase_vib/`, `experiments/figures/gallery/` and
`experiments/reproducibility/phase_vib_manifest.json`.

## 2. Methodological audit — principal finding

The Phase VI decision figures contained metric defects:

| Metric | Phase VI | Corrected (same raw records) | Cause |
|---|---:|---:|---|
| Normatively acceptable | 0.3625 | **0.2154** (14/65 selected) | abstentions counted as acceptable (empty violation list) |
| Causally effective | 0.4625 | **0.5692** (37/65 selected) | valid definition, orientation not recorded |
| Argumentatively justified | 0.3385 | **0.3385** (22/65 selected) | denominator undocumented; framework-internal check |
| Abstention | 0.1875 | **0.1875** (15/80) | 12.5% forced by the `abstain` policy variant |
| Avoidable adverse outcome | 0.3375 | **0.2154** (14/65 selected) | abstentions counted as adverse (baseline vs candidates) |

No Phase VI result was modified. The corrected figures are Phase VI-B
recomputations. The detailed audit is in `JIMINY_EXPERIMENTAL_METHOD_AUDIT.md`.

## 3. Decision-engine audit and corrections

Findings: candidate evaluation and selection were interleaved; only three
policies existed without a common interface or version; argumentative status,
evidence quality, reasoning completeness and predicted outcomes were not
represented; there was no decision verification; decision explanations checked
policy presence only. See `JIMINY_DECISION_AUDIT.md`.

Implemented:

- `jiminy/decision/evaluation.py` — explicit `CandidateEvaluation` (applicability,
  feasibility, normative permission/prohibition/obligations/violations,
  argumentative status, predicted outcome, risk, stakeholder preferences,
  evidence quality, reasoning completeness).
- `jiminy/decision/policies.py` — common, versioned `DecisionPolicy` interface;
  historical policies preserved (`pareto_unique`, `lexicographic`, `abstain`,
  version 1); additive `norm_first`, `safety_first`,
  `causal_effectiveness_first`, `argumentation_first`, `risk_aware`,
  `conservative`.
- `jiminy/decision/engine.py` — separated evaluation from selection; records
  policy identifier/version, rationale, rejected alternatives and unavailable
  information; supports outcome-aware selection.
- `jiminy/decision/verification.py` — decision verification: structural,
  criteria recomputation, frontier recomputation, admissibility, policy
  conformance, optimality (only with all alternatives evaluated).
- `jiminy/decision/adapter.py` — common decision adapter for controlled ablation;
  configurations without a normative decision mechanism are `NOT_APPLICABLE`.

## 4. Incomplete information

`jiminy/causal/observation.py` introduces the explicit qualities `KNOWN`,
`UNKNOWN`, `UNCERTAIN`, `CONFLICTING`, `STALE`, `UNAVAILABLE`, `INVALID` and
finite possible-world enumeration. Unknown observations are never treated as
false; invalid inputs are rejected, not imputed; unavailable mechanisms produce
`INCONCLUSIVE`; bounded enumeration produces `RESOURCE_LIMIT` rather than a
false `COMPLETE`. A conservative decision is only taken under an explicit
external policy. See `docs/JIMINY_INCOMPLETE_INFORMATION.md`.

## 5. Reasoning coordinator and budgets

`jiminy/reasoning/` adds a coordinator separating the prospective fast path
(context validation, normative/argumentative/causal reasoning, interventions,
risk, selection, minimal explanation) from the retrospective deep path
(actual causes, alternative counterfactuals, responsibility, blame under an
explicit prior, enrichment, certificates, completeness, accountability, replay).
Expensive stages are independently requestable; actual-cause analysis is not
required before every decision.

`jiminy/reasoning/budgets.py` adds explicit wall-clock, argument, search-state,
causal-world, intervention, extension and memory budgets with statuses
`COMPLETE`, `PARTIAL`, `TIMEOUT`, `RESOURCE_LIMIT`, `INCONCLUSIVE`, `FAILED`.
Incomplete search is never presented as complete. Cancellation is cooperative;
process isolation is not provided. See `docs/JIMINY_REASONING_COORDINATOR.md` and
`docs/JIMINY_REASONING_BUDGETS.md`.

## 6. Causal performance

The causal model now caches its topological order, its serialized hash and
bounded structural evaluations. The cache is invalidated by `clear_cache()`.
This preserves exact results and reduces repeated evaluation cost in
actual-cause searches. Differential/regression tests confirm unchanged results.
No exact algorithm was replaced by an undocumented approximation.

## 7. Verification taxonomy and certificate robustness

`verify_explanation_record` now reports an explicit taxonomy: structural
validity, content integrity, semantic correctness, certificate validity, search
completeness, empirical validity, policy conformance, and the verification
methods used. Decision explanations are verified by policy re-application, not
policy presence. See `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.

Phase VI-B adds 12 certificate-robustness regressions: removed evidence, added
unsupported evidence, wrong model fingerprints, wrong intervention contexts,
wrong counterfactual contexts/uniqueness, wrong attack kinds, wrong extension
claims, acceptance-mode tampering, and semantic tampering with recomputed content
hashes. A content hash is not authentication; semantic verification still rejects
tampered records whose hashes were recomputed.

## 8. Experiments executed

| Experiment | Result | Artifact |
|---|---|---|
| Corrected decision-metric recomputation | 80 Phase VI records; corrected selected-only rates and per-policy breakdown | `experiments/raw_results/phase_vib/decision_eval_vib.json` |
| Controlled ablation (common adapter) | 90 non-perturbation scenarios; C0/C3/C4/C5 applicable; C1/C2 `NOT_APPLICABLE`; shared policy/seed/budget | `experiments/raw_results/phase_vib/controlled_ablation.json` |
| Runtime evaluation | historical full, fast, deep, budget-limited, incomplete; median/mean/stdev/p95/max; 3 repetitions | `experiments/raw_results/phase_vib/runtime_eval.json` |
| Certificate robustness | 12 new regression tests; all tampering detected | `tests/test_phase_vib_certificate_robustness.py` |
| Visualization gallery | 12 views × 10 scenarios × DOT/JSON/SVG/PNG plus abstention/incomplete/failed/inconclusive examples | `experiments/figures/gallery/index.json` |
| Clean install | wheel `jiminy_engine-0.3.0-py3-none-any.whl`; isolated venv; CLI smoke | `/tmp/opencode/jiminy_vib_venv` (recorded) |

Key controlled-ablation result (90 non-perturbation scenarios, `pareto_unique`):

| Config | Applicable | Regime | Abstention | Norm. acceptable (selected) | Causally effective (selected) | Argumentatively justified (selected) | Avoidable adverse (selected) |
|---|---:|---|---:|---:|---:|---:|---:|
| C0 | 90/90 | observation | 0.267 | 0.561 | n/a | n/a | n/a |
| C1 | 0/90 | none | n/a | n/a | n/a | n/a | n/a |
| C2 | 0/90 | none | n/a | n/a | n/a | n/a | n/a |
| C3 | 90/90 | observation | 0.267 | 0.561 | n/a | n/a | n/a |
| C4 | 90/90 | causal | 0.256 | 0.179 | 0.761 | n/a | 0.0 |
| C5 | 90/90 | causal | 0.256 | 0.179 | 0.761 | 0.134 | 0.0 |

The C0/C3 vs C4/C5 difference is an **information-regime** difference (derived
variables absent in the observation regime), not a paradigm-quality ranking. See
`JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md`.

Runtime summary (medians over base scenarios, 3 repetitions):

| Mode | Decision latency (s) | Explanation latency (s) | Retrospective latency (s) | Deadline misses | Resource-limit events | Decision quality | Certificate availability |
|---|---:|---:|---:|---:|---:|---:|---:|
| historical full | 0.0201 | 0 (not isolated) | 0 | 0 | 0 | 1.0 | 0.0 |
| fast | 0.0014 | 0.0012 | 0 | 0 | 0 | 1.0 | 0.0 |
| deep | 0.0014 | 0.0012 | 0.0320 | 0 | 0 | 1.0 | 0.9 |
| budget-limited | 0.0014 | 0.0012 | 0 | 0 | 0 | 1.0 | 0.0 |
| incomplete observations | 0.0013 | 0.0009 | 0 | 0 | 0 | 0.4 | 0.0 |

No hard real-time guarantee is claimed from these observations.

## 9. Visualization integration

The unified visualization engine remains the default for the consolidated CLI
and scenario reports. Legacy CLI, TUI and notebooks retain the legacy renderers
for publication reproduction. The gallery covers all twelve views and includes
abstention, incomplete-observation, failed-reasoning and inconclusive-decision
examples. Graphical semantics are carried by node type, explicit status and
label, and edge type and label; colour/shape are redundant. See
`JIMINY_VISUALIZATION_GALLERY.md` and `docs/JIMINY_VISUAL_GRAMMAR.md`.

## 10. Release consistency

The Phase VI discrepancy (`v0.3.0-phase-vi` vs package `0.1.0`) is resolved by a
single policy: the package version is PEP 440 `0.3.0` (in `pyproject.toml` and
`jiminy.version.PACKAGE_VERSION`); the phase suffix belongs only to the release
label `v0.3.0-rc.1`. The release manifest generator does not include its own
output in the hashed tree; the source-tree hash includes
`scripts/release_code_hash.py` but the manifest is written outside the hashed
scope, so there is no self-referential hashing problem. Wheel build and clean
install were verified in an isolated virtual environment with only `pyyaml`.
Only Python 3.10.12 was available; additional Python versions remain untested.
See `JIMINY_RUNTIME_READINESS_REPORT.md`.

## 11. Classification of results

| Result | Classification |
|---|---|
| 551 passing tests, 0 skipped | verified by execution |
| Decision metric corrections | recomputed from preserved raw records; methodological |
| Decision policy/verification implementation | implemented and regression-tested |
| Observation-quality model | implemented and regression-tested |
| Reasoning coordinator and budgets | implemented and regression-tested |
| Causal caching | implemented; differential/regression-tested |
| Certificate robustness | regression-tested; positive witnesses only |
| Controlled ablation | simulated experimental; information-regime comparison |
| Runtime evaluation | empirical single-machine; descriptive |
| Visualization gallery | generated; graph-data verified; no image-snapshot parity claim |
| Clean install / version consistency | verified by execution |
| General paradigm equivalence | **not claimed** |
| Human-subject effectiveness | **not tested** |
| Real-world robotic performance | **not tested** |
| Scientific novelty | **not claimed** |

## 12. Remaining limitations and work

1. The benchmark is simulated; no real-world or human-subject evidence.
2. The revised protocol was frozen but not externally pre-registered.
3. Argumentative justification remains framework-internal, not independent.
4. The observation-regime adapter inflates normative acceptability by missing
   derived variables; comparisons are information-regime comparisons.
5. Only Python 3.10.12 was available for clean install; other versions untested.
6. Remote CI was not observed.
7. Proof-complexity certificates and cryptographic authentication remain open.
8. Packaged ROS 2 integration was not started (out of scope for this phase).
9. Systematic literature review remains required before any novelty claim.
