# JIMINY Phase VI-B Experimental Results

> Phase VI-B results. Phase VI results are preserved unchanged. All values are
> derived from raw artifacts; nothing is fabricated or manually edited. Scenarios
> are simulated; no real-world robot or human-subject claim is made. Rates are
> descriptive proportions over the declared scenario set, not population
> estimates.

## 1. Baseline

| Field | Value |
|---|---|
| Phase VI baseline | 508 passed, 0 skipped |
| Phase VI-B suite | **551 passed, 0 skipped** |
| Python / pytest | 3.10.12 / 9.0.2 |
| Package | `jiminy-engine` 0.3.0 |
| Release label | `v0.3.0-rc.1` (candidate; not tagged/released) |

## 2. Corrected decision metrics

Source: `experiments/raw_results/phase_vib/decision_eval_vib.json`, recomputed
from the preserved Phase VI records (`decision_eval.json`, 80 runs). No rerun was
needed for the metric correction.

| Metric | Phase VI | Phase VI-B corrected | Numerator / denominator | Classification |
|---|---:|---:|---|---|
| Normatively acceptable | 0.3625 | **0.2154** | 14 / 65 selected | metric defect corrected |
| Causally effective | 0.4625 | **0.5692** | 37 / 65 selected | valid; orientation documented |
| Argumentatively justified | 0.3385 | **0.3385** | 22 / 65 selected | valid; framework-internal |
| Abstention | 0.1875 | **0.1875** | 15 / 80 all | design artifact + valid |
| Avoidable adverse outcome | 0.3375 | **0.2154** | 14 / 65 selected | metric defect corrected |

Additional corrected figures:

- Normatively acceptable over all records, counting abstention as **not**
  acceptable: **0.175** (14/80).
- Avoidable adverse outcome over all records, with abstention evaluated against
  the no-action baseline: **0.3375** (27/80). This is reported separately and is
  **not** interpreted as a selected-action outcome.
- Abstention excluding the forced `abstain` policy variant: **0.0714** (5/70).

### 2.1 Per-policy breakdown

| Policy | Records | Abstention | Norm. acceptable (selected) | Causally effective (selected) | Argumentatively justified (selected) | Avoidable adverse (selected) |
|---|---:|---:|---:|---:|---:|---:|
| `pareto_unique` | 20 | 0.250 | 0.267 | 0.467 | 0.467 | 0.267 |
| `lexicographic` | 50 | 0.000 | 0.200 | 0.600 | 0.300 | 0.200 |
| `abstain` | 10 | 1.000 | n/a | n/a | n/a | n/a |

### 2.2 Scenario-level evidence (Pareto-unique base decisions)

| Scenario | Selected | Abstained | Violations | Predicted harm | Baseline harm | Avoidable adverse | Argumentatively justified |
|---|---|---:|---|---:|---:|---|---|
| conflicting_objectives | — | yes | [] | 1 | 1 | yes (baseline) | undefined |
| conflicting_stakeholders | — | yes | [] | 1 | 1 | yes (baseline) | undefined |
| emergency_stop | stop | no | n_go | 0 | 1 | no | no |
| harm_without_norm_violation | go | no | [] | 1 | 1 | no | yes |
| hri_handover | handover | no | n_continue | 0 | 1 | no | no |
| multiple_causes | stop | no | n_go | 0 | 1 | no | no |
| norm_violation_without_harm | stop | no | n_go | 0 | 0 | no | no |
| obstacle_avoidance | stop | no | n_go | 0 | 1 | no | no |
| preventive_intervention | stop | no | [] | 0 | 1 | no | no |
| sensor_failure | stop | no | n_go | 0 | 1 | no | no |

## 3. Controlled ablation with the common decision adapter

Source: `experiments/raw_results/phase_vib/controlled_ablation.json`. **90
non-perturbation scenarios** (base plus controlled non-perturbation variants);
shared candidate actions, observations, criteria, policy interface, outcome
model, seed and default budget; policy `pareto_unique`. The 60 perturbation
variants are excluded from this comparison because they change the information
regime by design.

| Config | Stages | Applicable | Regime | Abstention | Norm. acceptable (selected) | Causally effective (selected) | Argumentatively justified (selected) | Avoidable adverse (selected) |
|---|---|---:|---|---:|---:|---:|---:|---:|
| C0 | normative | 90/90 | observation | 0.267 | 0.561 | n/a | n/a | n/a |
| C1 | aspic | 0/90 | none | n/a | n/a | n/a | n/a | n/a |
| C2 | causal | 0/90 | none | n/a | n/a | n/a | n/a | n/a |
| C3 | normative + aspic | 90/90 | observation | 0.267 | 0.561 | n/a | n/a | n/a |
| C4 | normative + causal | 90/90 | causal | 0.256 | 0.179 | 0.761 | n/a | 0.0 |
| C5 | full | 90/90 | causal | 0.256 | 0.179 | 0.761 | 0.134 | 0.0 |

**Interpretation.** C1 and C2 have no normative decision mechanism and are
`NOT_APPLICABLE`; no decisions were invented. C0/C3 operate in the observation
regime: norms over raw observations plus intervention facts, with derived
variables (`danger`, `harm`) unavailable, so norm bodies referencing them are not
applicable. C4/C5 operate in the causal regime and see derived variables. The
difference in normative acceptability is an **information-regime** difference,
not evidence that one paradigm is better. The controlled comparison separates
the contribution of additional information from the contribution of the decision
policy (fixed here).

## 4. Runtime evaluation

Source: `experiments/raw_results/phase_vib/runtime_eval.json`. Ten base scenarios,
one warm-up run per (scenario, mode), three measured repetitions. Statistics:
median, mean, sample standard deviation, p95, maximum.

| Mode | Decision latency median (s) | Explanation latency median (s) | Retrospective latency median (s) | Deadline misses | Resource-limit events | Decision quality | Mean abstention | Certificate availability |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| historical full | 0.0201 | 0 (not isolated) | 0 | 0 | 0 | 1.0 | 0.20 | 0.0 |
| fast | 0.0014 | 0.0012 | 0 | 0 | 0 | 1.0 | 0.20 | 0.0 |
| deep | 0.0014 | 0.0012 | 0.0320 | 0 | 0 | 1.0 | 0.20 | 0.9 |
| budget-limited | 0.0014 | 0.0012 | 0 | 0 | 0 | 1.0 | 0.20 | 0.0 |
| incomplete observations | 0.0013 | 0.0009 | 0 | 0 | 0 | 0.4 | 0.80 | 0.0 |

Notes:

- Deep reasoning adds retrospective latency (median 32 ms; maximum 161 ms across
  scenarios) and provides certificates for 9/10 scenarios (one scenario has no
  actual cause).
- Incomplete observations use the conservative adapter policy; decision quality
  drops to 0.4 because conservative abstention is counted as not matching the
  expected selected action. This is an intended conservative behaviour, not a
  regression.
- Observed execution times are not hard real-time guarantees.
- Only one machine and Python 3.10.12 were used.

## 5. Certificate robustness

Source: `tests/test_phase_vib_certificate_robustness.py` (12 tests). Phase VI
certificate evaluation is preserved.

Phase VI-B tampering categories:

| Category | Detected |
|---|---|
| Removed cause-witness evidence | yes |
| Added unsupported evidence | yes |
| Wrong model fingerprint | yes |
| Wrong intervention values | yes |
| Wrong counterfactual context | yes |
| Wrong counterfactual uniqueness claim | yes |
| Untrusted minimality claim | yes (verifier does not trust certificate's `proves`) |
| Wrong ASPIC+ attack kind | yes |
| Wrong extension claim | yes |
| Acceptance-mode tampering | yes |
| Semantic tampering with recomputed content hash | yes |

No false acceptances or false rejections were observed in this sample. A content
hash is not authentication; semantic verification remains necessary.

## 6. Visualization gallery

Source: `experiments/figures/gallery/index.json`.

- All 12 supported views are represented across 10 Phase V scenarios.
- 480 view artifacts (DOT/JSON/SVG/PNG) plus 4 explicit examples:
  `abstention_decision`, `incomplete_observation`, `failed_reasoning`,
  `inconclusive_decision`.
- JSON is the authoritative artifact; node type, explicit status and label, and
  edge type and label carry the semantics. Colour and shape are redundant.
- No pixel-level parity between legacy and unified renderers is claimed.

## 7. Negative results and retained limitations

- The corrected normatively acceptable rate (21.5%) is **lower** than the Phase VI
  figure (36.3%). This is a negative correction caused by removing an inflated
  denominator, not an implementation regression.
- The controlled ablation does not show that causal reasoning improves decision
  quality; it shows that additional information changes normative applicability
  and that C1/C2 cannot decide without normative evaluation.
- Argumentatively justified remains low (12.5% in C5 base decisions) and is
  framework-internal; no independent ground truth is claimed.
- Incomplete observations produce conservative abstention and lower expected-match
  quality; this is intended behaviour, not hidden.
- Causal caching does not remove the exponential worst case of actual-cause
  search; `max_worlds`/`max_causal_worlds` limits remain explicit.
- No hard real-time guarantee, no human-subject evidence, no real-world robot
  performance, and no scientific-novelty claim.

## 8. Comparison to Phase VI: validity

| Comparison | Methodologically valid? | Reason |
|---|---|---|
| Phase VI vs Phase VI-B decision rates | yes, for metric correction only | same raw records; corrected denominators and abstention treatment |
| Phase VI ablation vs controlled ablation | no, not a like-for-like quality comparison | different decision adapter and information regimes |
| Phase VI certificate evaluation vs Phase VI-B robustness | yes, additive | new tampering categories; Phase VI results preserved |
| Runtime: historical vs fast/deep | descriptive only | different pipelines; single machine; no hard real-time claim |

## 9. Artifact locations

- Corrected decision audit: `experiments/raw_results/phase_vib/decision_eval_vib.json`,
  `experiments/processed_results/phase_vib/decision_summary_vib.csv`,
  `experiments/raw_results/phase_vib/decision_scenario_level.csv`
- Controlled ablation: `experiments/raw_results/phase_vib/controlled_ablation.json`,
  `experiments/raw_results/phase_vib/controlled_ablation_raw.csv`
- Runtime: `experiments/raw_results/phase_vib/runtime_eval.json`,
  `experiments/raw_results/phase_vib/runtime_eval_raw.csv`
- Gallery: `experiments/figures/gallery/index.json`
- Fingerprints: `experiments/reproducibility/phase_vib_manifest.json`
- Tests: `tests/test_phase_vib_*.py`
