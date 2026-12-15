# JIMINY notebook validation report

## Summary

| Metric | Result |
|---|---|
| Notebooks discovered | 40 |
| Notebooks verified | **40** |
| Notebooks failed | **0** |
| Total cells (code + markdown) | 1289 (409 code + 880 markdown) |
| Total wall-clock execution | 136.91 s |
| Slowest notebook | `notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb` (24.60 s) |
| Scenario-gallery subset | **16/16 verified**, 565 cells (213 code), 29.65 s |
| Regression suite | **553 passed in 47.34 s** |
| Validation command | `python scripts/validate_notebooks.py --category all --timeout 600` |
| Raw evidence | `experiments/reproducibility/notebook_validation.json` |

A notebook is marked `VERIFIED` only when a fresh kernel executes every cell
without an error and the notebook contains executable assertions.  Assertion
failures surface as cell errors and are therefore detected.  The harness executes each notebook in its own directory and does not
write outputs back into the source notebooks.  Selected showcase notebooks
(`00/01`, `01/01` and the flagship `10/05`) retain useful executed outputs; the
harness validates their code without modifying those saved outputs.  Generated assets are redirected
to an isolated temporary directory per notebook; shared scenario and historical
artifacts are read-only inputs by design.

## Environment

| Item | Value |
|---|---|
| Python | 3.10.12 |
| Platform | Linux 6.8.0-149-generic x86_64 (glibc 2.35) |
| JIMINY package | 0.3.1 |
| Release label | v0.3.1-rc.1 |
| Git commit | `1bef008` (Phase VI-C); Phase VI-C.1 is uncommitted |
| Seed | 0 |
| Validation timestamp (UTC) | 2026-12-14T08:11:43.952558+00:00 |
| Graphviz | `dot` available |
| Notebook stack | nbformat 5.10.4, nbclient 0.10.4, nbconvert 7.17.0, graphviz 0.21, matplotlib 3.10.8 |
| Kernel | `python3` (same interpreter as the host process) |
| Generated assets | Isolated temporary directory per notebook |

## Per-notebook results — Phase VI-C baseline (24 notebooks)

The table below is the Phase VI-C baseline run. The Phase VI-C.1 addendum at
the end of this report lists the sixteen new notebooks and the full-suite
result.

| Notebook | Tiers | Status | Duration (s) | Code cells | Total cells | SVG | PNG |
|---|---|---:|---:|---:|---:|---:|---:|
| `notebooks/00_getting_started/01_hello_jiminy.ipynb` | smoke, standard | VERIFIED | 1.26 | 8 | 30 | 1 | 0 |
| `notebooks/00_getting_started/02_framework_overview.ipynb` | smoke, standard | VERIFIED | 1.30 | 8 | 30 | 2 | 0 |
| `notebooks/01_normative_reasoning/01_jair_normative_reasoning.ipynb` | smoke, standard | VERIFIED | 4.05 | 9 | 31 | 2 | 0 |
| `notebooks/01_normative_reasoning/02_stakeholder_priority_authority.ipynb` | smoke, standard | VERIFIED | 1.23 | 8 | 30 | 4 | 0 |
| `notebooks/02_structured_argumentation/01_aspic_fundamentals.ipynb` | smoke, standard | VERIFIED | 1.31 | 8 | 30 | 4 | 0 |
| `notebooks/02_structured_argumentation/02_jiminy_aspic_mapping.ipynb` | smoke, standard | VERIFIED | 2.32 | 8 | 30 | 3 | 0 |
| `notebooks/03_causal_reasoning/01_observation_intervention.ipynb` | smoke, standard | VERIFIED | 1.20 | 8 | 30 | 2 | 0 |
| `notebooks/03_causal_reasoning/02_counterfactuals_actual_causation.ipynb` | smoke, standard | VERIFIED | 1.22 | 8 | 30 | 3 | 0 |
| `notebooks/04_integrated_reasoning/01_integrated_reasoning.ipynb` | standard | VERIFIED | 1.38 | 8 | 30 | 6 | 0 |
| `notebooks/05_decision_making/01_decision_policies.ipynb` | smoke, standard | VERIFIED | 1.25 | 8 | 30 | 3 | 0 |
| `notebooks/05_decision_making/02_argumentation_and_decisions.ipynb` | smoke, standard | VERIFIED | 1.24 | 8 | 30 | 3 | 0 |
| `notebooks/06_runtime_reasoning/01_dynamic_context_updates.ipynb` | standard | VERIFIED | 6.41 | 8 | 30 | 1 | 0 |
| `notebooks/06_runtime_reasoning/02_execution_monitoring.ipynb` | standard | VERIFIED | 19.93 | 8 | 30 | 2 | 0 |
| `notebooks/07_runtime_accountability/01_decision_episode_accountability.ipynb` | standard | VERIFIED | 11.81 | 8 | 30 | 3 | 0 |
| `notebooks/08_explainability/01_explanations_why_and_why_not.ipynb` | standard | VERIFIED | 1.28 | 8 | 30 | 1 | 0 |
| `notebooks/08_explainability/02_explanation_verification.ipynb` | standard | VERIFIED | 1.33 | 8 | 30 | 1 | 0 |
| `notebooks/09_visualization/01_unified_visualization_gallery.ipynb` | smoke, standard | VERIFIED | 2.89 | 8 | 30 | 13 | 13 |
| `notebooks/10_case_studies/01_mobile_robot_navigation.ipynb` | standard | VERIFIED | 1.29 | 8 | 30 | 3 | 0 |
| `notebooks/10_case_studies/02_multirobot_coordination_security.ipynb` | standard | VERIFIED | 10.41 | 8 | 30 | 6 | 0 |
| `notebooks/10_case_studies/03_human_robot_handover.ipynb` | standard | VERIFIED | 1.20 | 8 | 30 | 3 | 0 |
| `notebooks/10_case_studies/04_sensor_failure_incomplete_information.ipynb` | standard | VERIFIED | 1.25 | 8 | 30 | 2 | 0 |
| `notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb` | standard | VERIFIED | 28.05 | 11 | 33 | 4 | 0 |
| `notebooks/11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb` | long | VERIFIED | 3.06 | 8 | 30 | 1 | 0 |
| `notebooks/11_scientific_evaluation/02_runtime_performance.ipynb` | long | VERIFIED | 1.70 | 8 | 30 | 1 | 0 |

Assets are counted from an isolated temporary output directory created for each
notebook, so stale files cannot mask a rendering failure.  SVG/PNG counts are
per notebook execution.

## Validation scope

The harness checks:

1. **Format:** every notebook is valid nbformat 4.
2. **Fresh kernel:** every notebook gets a new kernel; no hidden state from a
   previous notebook.
3. **Independent working directory:** execution uses the notebook's own
   directory, matching the intended user workflow.
4. **Cell execution:** every code cell executes without an error.
5. **Assertions:** each notebook's section-11 assertions execute; an assertion
   failure is a cell error.
6. **Assets:** generated SVG/PNG counts are recorded from an isolated temporary
   output directory per notebook, so stale files cannot mask a rendering
   failure.
7. **Assertions present:** a notebook with no executable assertions is marked
   failed rather than silently verified.
8. **Environment:** Python, platform, package version, release label, commit and
   seed are recorded.

It does **not** claim to prove semantic correctness of every statement.  That
is covered by the pytest suite, the contribution matrix and the independent
audit described below.

## Defects found and fixed during Phase VI-C

| Defect | Notebook / file | Resolution | Evidence |
|---|---|---|---|
| Counterfactual abduction failed with `CausalModelError: no exogenous assignment is consistent with the observations` | `10_case_studies/05_autonomous_robot_accountability.ipynb` | Counterfactual queries now use the scenario's exogenous observations rather than the intervened actual world; the intervened variable and its downstream outcome are not treated as pre-intervention observations. | Flagship executes and asserts counterfactual values. |
| Missing authority rendered as a fabricated `p=0` preference | `jiminy/visualization/views.py`, `01_normative_reasoning/02_stakeholder_priority_authority.ipynb` | `stakeholder_preference_graph` now takes explicit authority, uses effective/base priorities when available and labels missing authority `UNAVAILABLE`; no fabricated preference edges. | `tests/test_visualization_graph.py` passes; notebook regression assertions. |
| Runtime notebook used `time` without importing it | `11_scientific_evaluation/02_runtime_performance.ipynb` | Added `import time` to the measurement cell. | Notebook verifies. |
| Dynamic-context notebook was unnecessarily slow | `06_runtime_reasoning/01_dynamic_context_updates.ipynb` | Replaced repeated full end-to-end runs with direct decision evaluation for snapshots and removed the expensive completeness stage from the dynamic deep-analysis demonstration. | Duration reduced from 93.4 s to 6.3 s. |

## Negative and inconclusive results

- The dynamic-context notebook reports `INCONCLUSIVE` for unknown observations
  and `TIMEOUT`/`RESOURCE_LIMIT` for explicit budgets.  These are intentional
  outcomes, not failures.
- The scientific-evaluation notebooks report descriptive results on ten
  persisted scenarios, not population estimates.
- The runtime notebook reports single-machine measurements and explicitly
  states that there is no hard real-time guarantee.
- The merged ASPIC+ theory is evaluated under grounded semantics because
  preferred enumeration is exponential; this is a tractability limitation, not
  a claim of theoretical equivalence.

## Reproducibility instructions

```bash
source .venv/bin/activate
pip install -e ".[test,notebooks]"
python scripts/validate_notebooks.py --category smoke
python scripts/validate_notebooks.py --category standard
python scripts/validate_notebooks.py --category long
python scripts/validate_notebooks.py --category scenario_gallery
python scripts/validate_notebooks.py --category all
python -m pytest -q
```

The validation harness writes JSON and Markdown reports when requested:

```bash
python scripts/validate_notebooks.py --category all \
  --json-out experiments/reproducibility/notebook_validation.json \
  --markdown-out experiments/reproducibility/notebook_validation.md
```

## Independent audit

An independent reviewer audit is documented in
[`JIMINY_PHASE_VIC_REPORT.md`](JIMINY_PHASE_VIC_REPORT.md).  The audit checked
the 20-heading structure, executable assertions, absence of fabricated results,
relative-path discipline, limitation statements, validation-harness behaviour
and separation of reasoning layers.  Blocking and major findings were corrected
before the final validation run: the section template was completed, the
flagship non-substitutability summary was added, coverage matrices were
corrected, the harness gained assertion-presence and isolated-asset checks,
generated evaluation artifacts were moved to temporary directories, and tier
labels were recorded explicitly.  The Phase VI-C final run reports 24/24 verified; the Phase VI-C.1 final run
reports 40/40 verified (see the addendum below).

## Limitations

- The notebooks use deterministic simulated scenarios; they are not
  real-world robot trials.
- The validation is an execution/assertion check, not a formal proof of every
  narrative claim.
- Execution times are descriptive and machine-dependent.
- Generated assets are ignored by Git by default and can be regenerated.
- The legacy notebooks are preserved but not part of the validation tiers.
- The Phase VI-C.1 source corpus is normative-only; causal and decision
  demonstrations use documented derived scenarios.
- Scenario-gallery validation is an execution/assertion check, not a formal
  proof of legal, clinical or safety validity.


## Phase VI-C.1 addendum — scenario gallery

Command:

```bash
python scripts/validate_notebooks.py --category scenario_gallery --timeout 600
```

Result: **16/16 verified**, 0 failed, 565 cells (213 code), 29.65 s, 89 SVG
assets.  Full suite: **40/40 verified**, 0 failed, 1289 cells (409 code),
136.91 s.

| Notebook | Duration (s) | Code cells | Total cells | SVG | Status |
|---|---:|---:|---:|---:|---|
| `12_scenario_gallery/01_jair_classic/01_classic_normative_conflict.ipynb` | 1.7943 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/02_jair_authority/01_dynamic_stakeholder_authority.ipynb` | 1.5403 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/03_smart_speaker_gdpr/01_privacy_and_threat_detection.ipynb` | 1.6456 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/04_comma2026_smart_speaker/01_comma2026_integrated_demo.ipynb` | 1.6479 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/05_jair_alternative/01_alternative_normative_representation.ipynb` | 1.6357 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/06_jiminy_original/01_domestic_safety_and_child_protection.ipynb` | 1.6430 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/07_child_protection_extended/01_multistakeholder_escalation.ipynb` | 1.8862 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/08_candy_context/01_context_dependent_intervention.ipynb` | 1.9488 | 13 | 34 | 7 | VERIFIED |
| `12_scenario_gallery/09_smoke_alarm/01_emergency_reasoning.ipynb` | 1.6585 | 12 | 32 | 6 | VERIFIED |
| `12_scenario_gallery/10_agricultural_robot/01_livestock_gate_safety.ipynb` | 1.7439 | 13 | 34 | 7 | VERIFIED |
| `12_scenario_gallery/11_multirobot_security/01_trust_and_coordination.ipynb` | 1.7902 | 14 | 35 | 8 | VERIFIED |
| `12_scenario_gallery/15_scenario_comparison.ipynb` | 3.7600 | 13 | 33 | 1 | VERIFIED |
| `12_scenario_gallery/extensions/01_smart_speaker_counterfactuals/01_threat_privacy_counterfactuals.ipynb` | 1.5306 | 12 | 32 | 2 | VERIFIED |
| `12_scenario_gallery/extensions/02_child_protection_escalation/01_progressive_evidence.ipynb` | 1.9875 | 13 | 34 | 7 | VERIFIED |
| `12_scenario_gallery/extensions/03_candy_emotional_context/01_controlled_emotional_changes.ipynb` | 1.9132 | 13 | 34 | 7 | VERIFIED |
| `12_scenario_gallery/extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb` | 1.5211 | 12 | 32 | 2 | VERIFIED |

Evidence:

- `experiments/reproducibility/scenario_validation.json`
- `experiments/reproducibility/scenario_validation.md`
- `experiments/reproducibility/notebook_validation.json`
- `experiments/reproducibility/notebook_validation.md`

Source-preservation audit: `docs/SCENARIO_SOURCE_AUDIT.md` and
`JIMINY_SCENARIO_SOURCE_AUDIT.md`.  No original YAML file was modified.
