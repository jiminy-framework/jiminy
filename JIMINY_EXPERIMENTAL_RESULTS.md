# JIMINY Phase VI Experimental Results

> Phase VI execution record. All values below are derived from the raw JSON/CSV
> artifacts under `experiments/raw_results/` and the processed summaries under
> `experiments/processed_results/`. Nothing was fabricated or manually edited.
> Scenarios are simulated; no real-world robot performance or human-subject
> effectiveness is claimed.

## 1. Environment and baseline

| Field | Value |
|---|---|
| Git revision | `3f6a759ad59c85a7a76e25b08087ec1970bab09e` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Working tree | Modified/untracked Phase VI deliverables; pre-existing user files preserved |
| Python | 3.10.12 |
| Platform | Linux `odiseoBot` 6.8.0-149-generic, x86_64 (Ubuntu 22.04) |
| CPU / memory | 12 cores / 31 GiB |
| Test suite | **508 passed, 0 skipped** |
| Executed-code SHA-256 | `ddb3048db2e6202940ad6d3e5da4ddbcea4c61dc206969a671ef25fca9b4a7c8` (170 files) |
| Source-tree SHA-256 | `c4fcf9d61fccab3caa6e20d9291c5edd1a129ae781a87c8ba04e7abcb0b1a9a5` (176 files) |
| Artifact tree SHA-256 | `e211f823e39faa7180fd11d52a9a9756993b6600f6774e681dd4c3676e69a43d` (925 files) |
| Optional backends | `python-sat`, `causalgraphicalmodels` (with Python 3.10 shim), `numpy`, `graphviz` Python package, Graphviz `dot` 2.43.0, `matplotlib` |

The baseline reported by the mission (496 passing tests, zero skipped) was
confirmed at the start of Phase VI.  The Phase VI suite adds 12 regression tests
(508 total).

## 2. Benchmark

The independent generator (`experiments/generators/scenario_families.py`)
produced **150 scenarios** (seed `20261213`): ten base families × fifteen
variants.  The ten base families are obstacle avoidance, human–robot handover,
sensor failure, conflicting stakeholders, emergency stop, conflicting
objectives, multiple causes, norm violation without harm, harm without norm
violation and preventive intervention.  Variants change one factor at a time
(norms, stakeholders, arguments/density, chain depth, causal variables, actions,
missing/contradictory/uncertain observations, incorrect mechanisms, preferences,
policy).

Of the 150 scenarios, 140 execute end-to-end and 10 `missing_observation`
variants fail explicitly with `CausalModelError: missing exogenous values`.
These failures are retained as robustness findings.

## 3. Independent reference validation

| Experiment | Cases | Agreements | Agreement rate | Classification |
|---|---:|---:|---:|---|
| Dung semantics (all directed graphs on 3 nodes, 7 semantics) | 3584 | 3584 | 1.000 | independent reference |
| Halpern–Pearl causation (original + updated, small SCMs) | 12 | 12 | 1.000 | independent reference |
| Base-scenario decision expectations (manual) | 10 | 10 | 1.000 | manually justified expectation |

Reference implementations are from-scratch (`tests/reference_semantics.py`,
`tests/reference_causation.py`) and do not call the production algorithms.
These results establish agreement on the tested finite instances, not a general
theorem.

## 4. C0–C5 ablation

Deterministic outputs, one run per scenario over 90 non-perturbation scenarios
per configuration.

| Config | Stages | Runs | Errors | Mean duration (s) | Mean norm compliance | Expected-decision match | Explanation kinds |
|---|---|---:|---:|---:|---:|---:|---|
| C0 | normative | 90 | 0 | 0.00011 | 0.817 | not applicable | logical, normative |
| C1 | aspic | 90 | 0 | 0.00150 | not applicable | not applicable | argumentative |
| C2 | causal | 90 | 0 | 4.046 | not applicable | not applicable | causal, counterfactual |
| C3 | normative + aspic | 90 | 0 | 0.00173 | 0.817 | not applicable | argumentative, logical, normative |
| C4 | normative + causal | 90 | 0 | 4.153 | 0.484 | not applicable | causal, counterfactual, logical, normative |
| C5 | full | 90 | 0 | 4.043 | 0.484 | 1.000 | all eight kinds |

**Documented information difference.** C0 evaluates norms over the raw exogenous
observations; C4/C5 evaluate norms over the causal world, which includes derived
variables (`danger`, `harm`).  The lower norm-compliance figure for C4/C5 is a
consequence of this documented information difference, not information leakage
from the decision stage.  Capabilities absent from a configuration are recorded
as `not_applicable`, never as zero.

The high mean durations for C2/C4/C5 are dominated by the `causal_vars_3`
variants (three auxiliary structural variables), which make actual-cause search
expensive.  On the ten base scenarios with three repetitions, the timing subset
is much smaller:

| Config | Median duration (s) | Mean (s) | Max (s) |
|---|---:|---:|---:|
| C0 | 0.000082 | 0.000079 | 0.000121 |
| C2 | 0.165 | 0.349 | 0.694 |
| C5 | 0.168 | 0.353 | 0.690 |

## 5. Decision evaluation

80 decision runs over the ten base scenarios (three policies, four risk values,
one preference swap).  Categories are measured separately and are **not**
assumed equivalent.

| Metric | Rate |
|---|---:|
| Normatively acceptable (selected action, no violations) | 0.363 |
| Causally effective (selected outcome improves over no-action) | 0.463 |
| Argumentatively justified (selected action fact skeptically accepted) | 0.338 |
| Abstention | 0.188 |
| Avoidable adverse outcome | 0.338 |

Selection stability across policies/risk/preference variants: 5 of 10 scenarios
had a single selected action across variants; 5 changed selection under at least
one variant.  These are descriptive proportions over the declared set, not
population estimates.

## 6. Explainability evaluation

Ten base scenarios, all eight explanation kinds where applicable.

| Metric | Value |
|---|---:|
| Mean explanation-kind availability (out of 8) | 0.900 |
| Counterfactual availability rate | 0.800 |
| Fidelity checks all passed | 1.000 |
| All generated explanations verified | 1.000 |
| Mean explanation size | 4,980 bytes |
| Mean generation latency | 6.02 ms |
| Mean verification latency | 5.46 ms |

Counterfactual explanations are unavailable in the two abstaining base
scenarios (no selected action); this is recorded, not hidden.  No
human-comprehensibility, trust, usability or cognitive-effectiveness claim is
made.

## 7. Certificate evaluation

149 certificates over the ten base scenarios.

| Certificate | Count | Verified | Tampering detected | False acceptance | False rejection | Mean gen. (s) | Mean ver. (s) | Mean size (bytes) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ASPIC+ argument | 30 | 30 | 30 | 0 | 0 | 0.000007 | 0.000559 | 487 |
| ASPIC+ attack | 24 | 24 | 24 | 0 | 0 | 0.000002 | 0.001924 | 294 |
| ASPIC+ defeat | 18 | 18 | 18 | 0 | 0 | 0.000004 | 0.002538 | 599 |
| ASPIC+ extension | 10 | 10 | 10 | 0 | 0 | 0.000008 | 0.001899 | 561 |
| ASPIC+ credulous acceptance | 10 | 10 | 10 | 0 | 0 | 0.001571 | 0.004112 | 1,271 |
| ASPIC+ skeptical acceptance | 10 | 10 | 10 | 0 | 0 | 0.001598 | 0.004160 | 1,271 |
| Causal intervention | 10 | 10 | 10 | 0 | 0 | 0.000135 | 0.000205 | 262 |
| Causal counterfactual | 10 | 10 | 10 | 0 | 0 | 0.000294 | 0.000394 | 322 |
| Causal cause | 9 | 9 | 9 | 0 | 0 | 0.000161 | 0.000992 | 709 |
| Causal responsibility | 9 | 9 | 9 | 0 | 0 | 0.000278 | 0.001137 | 1,171 |
| Causal blame | 9 | 9 | 9 | 0 | 0 | 0.017357 | 0.017551 | 607 |

All tampered certificates were rejected; there were no false acceptances or
false rejections in this sample.  Positive-witness certificates do not prove
AC3 minimality or cause-set completeness; those remain bounded exhaustive
recomputation results.

## 8. Robustness

| Perturbation | Selection changes | Abstention changes | Errors | Tamper detected |
|---|---:|---:|---:|---:|
| missing observation | 0 | 0 | 10 | — |
| contradictory norm | 8 | 3 | 0 | — |
| uncertain observation | 6 | 2 | 0 | — |
| incorrect mechanism | 0 | 0 | 0 | — |
| preference shift | 6 | 1 | 0 | — |
| policy change | 2 | 2 | 0 | — |
| norm removal | 9 | 3 | 0 | — |
| intervention change | 7 | 7 | 0 | — |
| exogenous change | 7 | 7 | 0 | — |
| certificate tampering | 0 | 0 | 0 | 9/9 |
| provenance tampering | 0 | 0 | 0 | 8/8 |

Missing observations fail explicitly rather than silently defaulting.  The
valid `incorrect_mechanism` perturbations execute without errors; the two
scalability failures are retained separately, not dropped.

## 9. Scalability

36 measurements with a 30 s per-measurement limit.  34 succeeded, 0 timed out,
2 failed explicitly:

- `aspic:preferences` size 10: `ValueError: preference relation contains a cycle`.
- `causal:chain` size 8: `CausalLimit: actual-cause search exceeded max_worlds=20000`.

Maximum observed duration was 1.65 s and maximum peak traced memory 3.35 MB.
The failures are retained in `experiments/raw_results/scalability.json`.

## 10. Classification of results

| Result | Classification |
|---|---|
| 508 passing tests, 0 skipped | verified by execution |
| Dung semantics agreement on 3-node graphs | independently verified, bounded exhaustive |
| Halpern–Pearl agreement on small SCMs | independently verified, finite instances |
| Base-scenario decision expectations | manually justified expectations, simulated |
| C0–C5 ablation outcomes | simulated experimental results; consistency-based |
| Decision/explainability/robustness metrics | simulated, scenario-relative; exploratory |
| Certificate verification and tampering detection | independent positive-witness verification; bounded completeness |
| Scalability measurements | empirical, single-machine; explicit failures retained |
| Human comprehensibility/trust/usability | **not tested**; no claim |
| Real-world robotic performance | **not tested**; no claim |
| Scientific novelty | **not claimed** without systematic literature review |

## 11. Artifact locations

- Raw: `experiments/raw_results/`
- Failure log: `experiments/raw_results/failures.json`, `experiments/reports/failures.md`
- Processed: `experiments/processed_results/`
- Figures: `experiments/figures/` (SVG and PDF)
- Tables: `experiments/tables/` (LaTeX)
- Scenario reports: `experiments/reports/phase_v/`
- Reference validation: `experiments/reference_results/`
- Environment and manifests: `experiments/reproducibility/`
- Task matrix: `experiments/protocols/experimental_task_matrix.csv`
