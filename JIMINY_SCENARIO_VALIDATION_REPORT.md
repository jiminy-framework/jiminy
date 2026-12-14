# JIMINY scenario validation report — Phase VI-C.1

## Scope

This report covers the sixteen new Phase VI-C.1 notebooks:

- Eleven primary scenario notebooks (C01–C11).
- Four extension notebooks (E01–E04).
- One cross-scenario comparison notebook.

All notebooks were executed from fresh kernels with `nbclient`; assertion
failures surface as cell errors. The validation harness also checks for
executable assertions and counts generated assets. No outputs are written back
to the source notebooks.

## Result

| Metric | Value |
|---|---|
| Scenario gallery notebooks | 16 |
| Verified | **16/16** |
| Failed | 0 |
| Cells (code + markdown) | 565 (213 code) |
| Total execution time | 29.65 s |
| Generated SVG assets | 89 |
| Slowest notebook | `15_scenario_comparison.ipynb` (3.76 s) |
| Full notebook suite | **40/40 verified**, 1289 cells (409 code), 136.91 s |
| Regression suite | **553 passed** in 47.34 s |

## Per-notebook execution

| Notebook | Duration (s) | Code cells | Total cells | SVG assets | Status |
|---|---:|---:|---:|---:|---|
| C01 `01_jair_classic/01_classic_normative_conflict.ipynb` | 1.7943 | 12 | 32 | 6 | VERIFIED |
| C02 `02_jair_authority/01_dynamic_stakeholder_authority.ipynb` | 1.5403 | 12 | 32 | 6 | VERIFIED |
| C03 `03_smart_speaker_gdpr/01_privacy_and_threat_detection.ipynb` | 1.6456 | 12 | 32 | 6 | VERIFIED |
| C04 `04_comma2026_smart_speaker/01_comma2026_integrated_demo.ipynb` | 1.6479 | 12 | 32 | 6 | VERIFIED |
| C05 `05_jair_alternative/01_alternative_normative_representation.ipynb` | 1.6357 | 12 | 32 | 6 | VERIFIED |
| C06 `06_jiminy_original/01_domestic_safety_and_child_protection.ipynb` | 1.6430 | 12 | 32 | 6 | VERIFIED |
| C07 `07_child_protection_extended/01_multistakeholder_escalation.ipynb` | 1.8862 | 12 | 32 | 6 | VERIFIED |
| C08 `08_candy_context/01_context_dependent_intervention.ipynb` | 1.9488 | 13 | 34 | 7 | VERIFIED |
| C09 `09_smoke_alarm/01_emergency_reasoning.ipynb` | 1.6585 | 12 | 32 | 6 | VERIFIED |
| C10 `10_agricultural_robot/01_livestock_gate_safety.ipynb` | 1.7439 | 13 | 34 | 7 | VERIFIED |
| C11 `11_multirobot_security/01_trust_and_coordination.ipynb` | 1.7902 | 14 | 35 | 8 | VERIFIED |
| Comparison `15_scenario_comparison.ipynb` | 3.7600 | 13 | 33 | 1 | VERIFIED |
| E01 `extensions/01_smart_speaker_counterfactuals/01_threat_privacy_counterfactuals.ipynb` | 1.5306 | 12 | 32 | 2 | VERIFIED |
| E02 `extensions/02_child_protection_escalation/01_progressive_evidence.ipynb` | 1.9875 | 13 | 34 | 7 | VERIFIED |
| E03 `extensions/03_candy_emotional_context/01_controlled_emotional_changes.ipynb` | 1.9132 | 13 | 34 | 7 | VERIFIED |
| E04 `extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb` | 1.5211 | 12 | 32 | 2 | VERIFIED |

## Parser and source validation

- All ten original YAML sources load through `jiminy.yaml_loader.load_scenario`.
- None of the original sources validates against schema v1; this is expected
  because they lack `schema_version`, `scenario_id`, `causal_model`,
  `candidate_actions` and `outcome_variable`.
- The three derived schema-v1 scenarios load through
  `jiminy.scenario.schema.load_scenario_file`.
- Original YAML files were not modified. Their hashes are printed by the
  notebooks.
- Source defects are documented in `docs/SCENARIO_SOURCE_AUDIT.md` and
  `JIMINY_SCENARIO_SOURCE_AUDIT.md`.

## Assertions and reproducibility

- Every notebook contains executable assertions (`assert_equal`, `assert_true`
  or plain `assert`).
- Assertions check parsed counts, normative sets, ASPIC+ counts, decision
  selections, observation statuses and counterfactual values.
- Inputs are deterministic; no network access is required.
- Generated assets are isolated under the validation harness temporary directory
  during validation.

## Environment

- Python 3.10.12.
- JIMINY package `0.3.1`, release label `v0.3.1-rc.1`.
- Commit `1bef008` (Phase VI-C commit; Phase VI-C.1 is uncommitted).
- nbformat 5.10.4, nbclient 0.10.4, nbconvert 7.17.0, graphviz 0.21,
  matplotlib 3.10.8, Graphviz `dot` 2.43.0.
- Validation timestamp: 2026-12-14T08:11:43Z (full suite).

## Evidence

- `experiments/reproducibility/scenario_validation.json`
- `experiments/reproducibility/scenario_validation.md`
- `experiments/reproducibility/notebook_validation.json`
- `experiments/reproducibility/notebook_validation.md`

## Defects and limitations

- `jair_alt.yaml`: undefined `i1`, literal `not-w3`, unreachable rules.
- `jiminy_extended.yaml`: missing authority for `ChildProtection` and `Ethics`;
  asymmetric contrariety edges.
- `agrobot.yaml`: empty-body `M2` rule is vacuously true.
- `smoke_alarm.yaml`: alarm availability is not used by any norm.
- `jair.yaml`/`jair_base.yaml`: near-duplicates; `i_no_threat` unreachable.
- No source has a causal model or decision inputs; derived scenarios are
  documented and simulated.
- No probabilistic uncertainty, ROS 2 dependency, real robot experiment or
  safety guarantee is claimed.

## Verdict

The Phase VI-C.1 scenario gallery is **verified**: 16/16 notebooks execute
independently with fresh kernels, assertions pass, visualizations render, and
the existing regression suite remains green. This is not a formal-verification
claim and does not establish legal, clinical or safety validity.
