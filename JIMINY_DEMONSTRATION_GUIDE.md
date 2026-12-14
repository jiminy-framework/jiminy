# JIMINY demonstration guide

This guide explains how to run the Phase VI-C and Phase VI-C.1 notebooks, what
each learning path demonstrates, and how to reproduce the reported results.  It assumes a Unix-like
shell; Windows users can adapt the activation command.

## 1. Setup

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[test,notebooks]"
```

`[test,notebooks]` installs the test and notebook dependencies.  Graphviz `dot`
is optional for rendered graphs; notebooks fall back to DOT source when it is
unavailable.

Verify the environment:

```bash
python -c "import jiminy, nbformat, nbclient, matplotlib; print(jiminy.PACKAGE_VERSION, jiminy.RELEASE_LABEL)"
```

Expected package version: `0.3.1`; release label: `v0.3.1-rc.1`.

## 2. Launch the notebooks

```bash
jupyter lab
```

Open the notebook tree under `notebooks/` and run a notebook with
"Run All Cells".  Notebooks find the repository root from `pyproject.toml`, so
they work from JupyterLab, VS Code or the command line.

Alternatively, execute a single notebook without saving outputs:

```bash
python -m nbclient notebooks/00_getting_started/01_hello_jiminy.ipynb
```

(The validation harness below is preferred because it records results and
checks assertions.)

## 3. Validate notebooks

```bash
python scripts/validate_notebooks.py --category smoke
python scripts/validate_notebooks.py --category standard
python scripts/validate_notebooks.py --category long
python scripts/validate_notebooks.py --category scenario_gallery
python scripts/validate_notebooks.py --category all
```

Each notebook is executed in its own directory with a fresh kernel.  The
harness prints `VERIFIED` or `FAILED`, and can write JSON/Markdown reports:

```bash
python scripts/validate_notebooks.py --category all \
  --json-out experiments/reproducibility/notebook_validation.json \
  --markdown-out experiments/reproducibility/notebook_validation.md
```

The current evidence is in
[`JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](JIMINY_NOTEBOOK_VALIDATION_REPORT.md)
and [`JIMINY_SCENARIO_VALIDATION_REPORT.md`](JIMINY_SCENARIO_VALIDATION_REPORT.md).

## 4. 15-minute guided tour

1. `notebooks/00_getting_started/01_hello_jiminy.ipynb` — installation check,
   first normative/decision result and graph.
2. `notebooks/09_visualization/01_unified_visualization_gallery.ipynb` — the
   visual grammar used across the suite.
3. `notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb`,
   sections 7–10 — the flagship decision, override, counterfactual,
   accountability and explanation narrative.

For a live demonstration, run the cells in sections 1–10 of the flagship rather
than the entire notebook; the later sections add audit and replay.

### Scenario-gallery tour

1. `notebooks/12_scenario_gallery/15_scenario_comparison.ipynb` — overview of the
   eleven primary scenarios and capability coverage.
2. `notebooks/12_scenario_gallery/02_jair_authority/01_dynamic_stakeholder_authority.ipynb`
   — stakeholder authority escalation.
3. `notebooks/12_scenario_gallery/08_candy_context/01_context_dependent_intervention.ipynb`
   — context-dependent intervention.
4. `notebooks/12_scenario_gallery/10_agricultural_robot/01_livestock_gate_safety.ipynb`
   — safety versus task, including the original empty-body rule.
5. `notebooks/12_scenario_gallery/11_multirobot_security/01_trust_and_coordination.ipynb`
   — trust, ASPIC+, causal prediction and decision.
6. `notebooks/12_scenario_gallery/extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb`
   — observation quality and abstention.

## 5. Full learning path

Run in order:

1. `00_getting_started/01_hello_jiminy.ipynb`
2. `00_getting_started/02_framework_overview.ipynb`
3. `01_normative_reasoning/01_jair_normative_reasoning.ipynb`
4. `01_normative_reasoning/02_stakeholder_priority_authority.ipynb`
5. `02_structured_argumentation/01_aspic_fundamentals.ipynb`
6. `02_structured_argumentation/02_jiminy_aspic_mapping.ipynb`
7. `03_causal_reasoning/01_observation_intervention.ipynb`
8. `03_causal_reasoning/02_counterfactuals_actual_causation.ipynb`
9. `04_integrated_reasoning/01_integrated_reasoning.ipynb`
10. `05_decision_making/01_decision_policies.ipynb`
11. `05_decision_making/02_argumentation_and_decisions.ipynb`
12. `06_runtime_reasoning/01_dynamic_context_updates.ipynb`
13. `06_runtime_reasoning/02_execution_monitoring.ipynb`
14. `07_runtime_accountability/01_decision_episode_accountability.ipynb`
15. `08_explainability/01_explanations_why_and_why_not.ipynb`
16. `08_explainability/02_explanation_verification.ipynb`
17. `09_visualization/01_unified_visualization_gallery.ipynb`
18. `10_case_studies/01_mobile_robot_navigation.ipynb`
19. `10_case_studies/02_multirobot_coordination_security.ipynb`
20. `10_case_studies/03_human_robot_handover.ipynb`
21. `10_case_studies/04_sensor_failure_incomplete_information.ipynb`
22. `10_case_studies/05_autonomous_robot_accountability.ipynb`
23. `11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb`
24. `11_scientific_evaluation/02_runtime_performance.ipynb`
25. `12_scenario_gallery/15_scenario_comparison.ipynb`
26. `12_scenario_gallery/01_jair_classic/01_classic_normative_conflict.ipynb`
27. `12_scenario_gallery/02_jair_authority/01_dynamic_stakeholder_authority.ipynb`
28. `12_scenario_gallery/03_smart_speaker_gdpr/01_privacy_and_threat_detection.ipynb`
29. `12_scenario_gallery/04_comma2026_smart_speaker/01_comma2026_integrated_demo.ipynb`
30. `12_scenario_gallery/05_jair_alternative/01_alternative_normative_representation.ipynb`
31. `12_scenario_gallery/06_jiminy_original/01_domestic_safety_and_child_protection.ipynb`
32. `12_scenario_gallery/07_child_protection_extended/01_multistakeholder_escalation.ipynb`
33. `12_scenario_gallery/08_candy_context/01_context_dependent_intervention.ipynb`
34. `12_scenario_gallery/09_smoke_alarm/01_emergency_reasoning.ipynb`
35. `12_scenario_gallery/10_agricultural_robot/01_livestock_gate_safety.ipynb`
36. `12_scenario_gallery/11_multirobot_security/01_trust_and_coordination.ipynb`
37. `12_scenario_gallery/extensions/01_smart_speaker_counterfactuals/01_threat_privacy_counterfactuals.ipynb`
38. `12_scenario_gallery/extensions/02_child_protection_escalation/01_progressive_evidence.ipynb`
39. `12_scenario_gallery/extensions/03_candy_emotional_context/01_controlled_emotional_changes.ipynb`
40. `12_scenario_gallery/extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb`

## 6. What to expect

- Phase VI-C notebooks follow the 20-heading template: title, motivation and
  problem definition, learning objectives, prerequisites, scenario and
  assumptions, knowledge representation, step-by-step reasoning, intermediate
  results, final results, visualization, validation through assertions,
  limitations, negative results, reproduction instructions, relation to the
  framework, exercises, expected outputs, further reading, references and
  summary.
- Phase VI-C.1 notebooks follow the mandatory 22-section structure: title and
  scenario description, motivation, problem, objectives, source YAML,
  assumptions, stakeholders, facts/context, normative knowledge,
  contrariness/priorities, initial execution, intermediate results, final
  conclusions, decision evaluation (where supported), explainability,
  visualization, context variation, comparison, validation assertions,
  discussion, limitations and conclusions.
- Assertions fail loudly if the demonstrated result changes.
- Generated figures are written under `notebooks/assets/generated/`; the files
  are ignored by Git by default.
- The flagship demonstrates the complete narrative: a nominal stop, an
  incomplete-information branch, and an external override to continue.  It then
  computes counterfactuals, builds an accountability record, verifies
  explanations and replays the decision.
- The scientific-evaluation notebooks distinguish historical artifacts from
  newly executed results and report limitations and non-significant/negative
  results.
- The scenario gallery preserves the original YAML sources; derived causal and
  decision scenarios are documented in `docs/SCENARIO_SOURCE_AUDIT.md`.
- Scenario-gallery notebooks report normative, argumentative, causal and
  decision layers separately; no legal, clinical, safety or probabilistic claim
  is made.

## 7. Reproduce the experiments

The notebooks preserve historical artifacts under `experiments/` and do not
overwrite them.  The new evaluation runs use the persisted scenarios:

```bash
python -m pytest -q
python scripts/validate_notebooks.py --category scenario_gallery
python scripts/validate_notebooks.py --category all
```

The evaluation notebooks write figures under
`notebooks/assets/generated/11_scientific_evaluation/`; new harness runs use a
temporary output directory that is removed after the summary is computed.
Historical results remain under `experiments/raw_results/` and are displayed
separately.

## 8. Troubleshooting

- **`ModuleNotFoundError: jiminy`** — activate the virtual environment and
  install with `pip install -e ".[test,notebooks]"`.
- **Graph rendering falls back to DOT** — install Graphviz and ensure `dot` is
  on `PATH`; the notebooks still execute.
- **Notebook cannot find `pyproject.toml`** — launch from the repository root
  or a subdirectory of it; the helper walks upward to the root.
- **Kernel uses the wrong Python** — select the `.venv` kernel in JupyterLab.
- **Validation timeout** — increase `--timeout`; the default is 300 s and the
  slowest notebook is about 28 s on the recorded machine.
- **Generated assets stale** — delete `notebooks/assets/generated/` and rerun
  the notebook or validation harness.

## 9. Boundaries

- All scenarios are deterministic simulations.  They are not ROS 2 nodes and do
  not claim real-world robot validation.
- Runtime measurements are descriptive and machine-dependent; there is no hard
  real-time guarantee.
- The evaluation notebooks do not claim population-level statistical
  significance.
- Phase VI-C did not introduce a new reasoning paradigm, and the legacy
  notebooks remain historical artifacts rather than the primary learning path.

## 10. Where to look next

- Contribution map: [`docs/JIMINY_CONTRIBUTION_MATRIX.md`](docs/JIMINY_CONTRIBUTION_MATRIX.md)
- Notebook catalog: [`JIMINY_NOTEBOOK_CATALOG.md`](JIMINY_NOTEBOOK_CATALOG.md)
- Coverage matrix: [`JIMINY_NOTEBOOK_COVERAGE_MATRIX.md`](JIMINY_NOTEBOOK_COVERAGE_MATRIX.md)
- Validation report: [`JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](JIMINY_NOTEBOOK_VALIDATION_REPORT.md)
- Phase VI-C report: [`JIMINY_PHASE_VIC_REPORT.md`](JIMINY_PHASE_VIC_REPORT.md)
