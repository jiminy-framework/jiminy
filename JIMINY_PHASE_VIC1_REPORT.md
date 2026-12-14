# JIMINY — Phase VI-C.1 report

## 1. Objective

Phase VI-C.1 extends the Phase VI-C notebook collection with scenario-based
executable demonstrations. The extension recovers and extends the original
JIMINY scenario approach using the actual implementation. It does not start
Phase VI-D or Phase VII, does not introduce ROS 2 dependencies and does not
redesign the reasoning architecture.

## 2. Scope

Delivered:

- Eleven primary scenario notebooks (C01–C11).
- Four extension notebooks (E01–E04).
- One cross-scenario comparison notebook.
- Sixteen notebooks in total, all executable with fresh kernels.

Preserved:

- All existing Phase VI-C notebooks.
- All ten original YAML sources.
- The nine historical notebooks under `notebooks/legacy/`.

Not performed:

- No commit, tag, push or release.
- No Phase VI-D or Phase VII work.
- No ROS 2 dependency.
- No reasoning-engine redesign.

## 3. Source audit

The ten requested sources are present in `scenarios/`:

`jair_base.yaml`, `jair_authority.yaml`, `jair.yaml`,
`demo_COMMA2026_jair.yaml`, `jair_alt.yaml`, `jiminy.yaml`,
`jiminy_extended.yaml`, `candy_unified.yaml`, `smoke_alarm.yaml`,
`agrobot.yaml`.

All ten load through `jiminy.yaml_loader.load_scenario`. None validates against
schema v1 because they are normative-only sources. Original files were not
modified.

Key defects documented rather than silently repaired:

- `jair.yaml`/`jair_base.yaml`: near-duplicates; `i_no_threat` unreachable.
- `jair_alt.yaml`: undefined `i1`, literal `not-w3`, unreachable rules,
  precedence literals not interpreted as priorities, no authority.
- `jiminy_extended.yaml`: missing authority for `ChildProtection` and `Ethics`;
  asymmetric contrariety edges.
- `candy_unified.yaml`: legacy head priorities and `contraries` syntax.
- `smoke_alarm.yaml`: legacy sections; alarm availability is not used by any
  norm.
- `agrobot.yaml`: empty-body `M2` rule is vacuously true; legacy head
  priorities; no authority.

Detailed audit: `docs/SCENARIO_SOURCE_AUDIT.md` and
`JIMINY_SCENARIO_SOURCE_AUDIT.md`.

## 4. Derived scenarios

Three documented schema-v1 files were added under
`notebooks/12_scenario_gallery/scenarios/`:

| File | Source | Purpose |
|---|---|---|
| `agrobot_decision.yaml` | `agrobot.yaml` | causal model, candidate actions, conditional safety rule, authority-based decision |
| `smart_speaker_counterfactual.yaml` | `jair_base.yaml` | deterministic privacy/threat causal model for counterfactuals |
| `multirobot_security.yaml` | new scenario inspired by historical multirobot examples | trust/coordination, ASPIC+, causal prediction, decision |

The original YAML files remain immutable. Context variations for the normative
sources use runtime fact selections; no derived YAML is needed for those.

## 5. Notebooks

### Primary scenarios

| ID | Notebook | Source | Main capability |
|---|---|---|---|
| C01 | `01_jair_classic/01_classic_normative_conflict.ipynb` | `jair.yaml` | classic normative conflict |
| C02 | `02_jair_authority/01_dynamic_stakeholder_authority.ipynb` | `jair_authority.yaml` | authority escalation |
| C03 | `03_smart_speaker_gdpr/01_privacy_and_threat_detection.ipynb` | `jair_base.yaml` | GDPR/privacy context |
| C04 | `04_comma2026_smart_speaker/01_comma2026_integrated_demo.ipynb` | `demo_COMMA2026_jair.yaml` | COMMA 2026 comparison |
| C05 | `05_jair_alternative/01_alternative_normative_representation.ipynb` | `jair_alt.yaml` | alternative representation and defects |
| C06 | `06_jiminy_original/01_domestic_safety_and_child_protection.ipynb` | `jiminy.yaml` | domestic safety |
| C07 | `07_child_protection_extended/01_multistakeholder_escalation.ipynb` | `jiminy_extended.yaml` | multistakeholder escalation |
| C08 | `08_candy_context/01_context_dependent_intervention.ipynb` | `candy_unified.yaml` | context-dependent intervention |
| C09 | `09_smoke_alarm/01_emergency_reasoning.ipynb` | `smoke_alarm.yaml` | emergency reasoning |
| C10 | `10_agricultural_robot/01_livestock_gate_safety.ipynb` | `agrobot.yaml` + derived | gate safety and decision |
| C11 | `11_multirobot_security/01_trust_and_coordination.ipynb` | derived | trust, ASPIC+, causal and decision |

### Extensions

| ID | Notebook | Source | Main capability |
|---|---|---|---|
| E01 | `extensions/01_smart_speaker_counterfactuals/01_threat_privacy_counterfactuals.ipynb` | `jair_base.yaml` + derived | counterfactuals |
| E02 | `extensions/02_child_protection_escalation/01_progressive_evidence.ipynb` | `jiminy_extended.yaml` | progressive escalation |
| E03 | `extensions/03_candy_emotional_context/01_controlled_emotional_changes.ipynb` | `candy_unified.yaml` | controlled emotional context |
| E04 | `extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb` | `agrobot.yaml` + derived | observation quality and abstention |

### Comparison

`15_scenario_comparison.ipynb` compares the eleven primary scenarios using
actual parsed data and charts capability coverage.

Every notebook follows the mandatory 22-section structure: title/scenario
description, motivation, problem, objectives, source YAML, assumptions,
stakeholders, facts/context, normative knowledge, contrariety/priorities,
initial execution, intermediate results, final conclusions, decision evaluation
(where supported), explainability, visualization, context variation, comparison,
validation assertions, discussion, limitations and conclusions.

## 6. Implementation details

- Source loading uses `jiminy.yaml_loader.load_scenario`; derived scenarios use
  `jiminy.scenario.schema.load_scenario_file`.
- Normative results use `Jiminy.compute_jiminy`, `generate_arguments` and
  `compute_extension`.
- ASPIC+ results use `jiminy.aspic.integration.from_jiminy`, actual attacks,
  defeats and grounded acceptance.
- Causal results use `CausalModel.evaluate` and `CausalModel.counterfactual`.
- Decision results use `DecisionEngine`.
- Runtime observation quality uses `ReasoningCoordinator` and `ObservationSet`.
- Visualizations use the unified `jiminy.visualization.views` API.
- Missing authority is rendered as `UNAVAILABLE`; the historical `p=0` issue is
  not reintroduced.
- No reasoning logic is duplicated in the notebooks or helpers; helpers only
  load and format actual records.

## 7. Validation

### Scenario gallery

- **16/16 verified**, 0 failed.
- 565 cells (213 code).
- 29.65 s total.
- 89 generated SVG assets.
- Slowest notebook: `15_scenario_comparison.ipynb` (3.76 s).

### Full notebook suite

- **40/40 verified**, 0 failed.
- 1289 cells (409 code).
- 136.91 s total.
- Slowest notebook: Phase VI-C flagship accountability notebook (24.60 s).

### Regression suite

- **553 passed** in 47.34 s.

### Environment

- Python 3.10.12.
- JIMINY `0.3.1`, release label `v0.3.1-rc.1`.
- Commit `1bef008` (Phase VI-C); Phase VI-C.1 is uncommitted.
- nbformat 5.10.4, nbclient 0.10.4, nbconvert 7.17.0, graphviz 0.21,
  matplotlib 3.10.8, Graphviz `dot` 2.43.0.

Raw evidence:

- `experiments/reproducibility/scenario_validation.json`
- `experiments/reproducibility/scenario_validation.md`
- `experiments/reproducibility/notebook_validation.json`
- `experiments/reproducibility/notebook_validation.md`

## 8. Scientific distinctions

The notebooks distinguish:

- Normative conclusions (`E`, `P`, `O`).
- Argumentative acceptance (ASPIC+ grounded skeptical/credulous).
- Causal predictions and counterfactuals.
- Decision recommendations.
- Simulated observations.
- Actual experimental measurements (none claimed).

They do not claim:

- Causal responsibility from correlation.
- Formal verification from ordinary assertions.
- Safety guarantees from decision rankings.
- Legal GDPR compliance, clinical assessment or real child-protection
  assessment.
- Probabilistic uncertainty handling.

## 9. Known limitations

- The original corpus is normative-only; causal and decision demonstrations
  require documented derived scenarios.
- Derived models are deterministic and illustrative.
- `jair_alt.yaml` has unreachable rules and literal precedence conclusions.
- `jiminy_extended.yaml` lacks authority for two norm stakeholders.
- `agrobot.yaml` has a vacuous empty-body rule.
- `smoke_alarm.yaml` does not model alarm unavailability.
- The historical YAML files contain asymmetric contrariety edges.
- No ROS 2, real robot or empirical safety validation is included.

## 10. Deliverables

Created:

- `JIMINY_PHASE_VIC1_REPORT.md`
- `JIMINY_SCENARIO_CATALOG.md`
- `JIMINY_SCENARIO_SOURCE_AUDIT.md`
- `JIMINY_SCENARIO_VALIDATION_REPORT.md`
- `JIMINY_SCENARIO_COVERAGE_MATRIX.md`
- `docs/SCENARIO_SOURCE_AUDIT.md`
- `notebooks/12_scenario_gallery/` (README, helpers, builder, derived scenarios,
  sixteen notebooks)
- `experiments/reproducibility/scenario_validation.json` and `.md`

Updated:

- `JIMINY_PROJECT_STATUS.md`
- `JIMINY_MASTER_ROADMAP.md`
- `JIMINY_NOTEBOOK_CATALOG.md`
- `JIMINY_NOTEBOOK_VALIDATION_REPORT.md`
- `JIMINY_DEMONSTRATION_GUIDE.md`
- `README.md`
- `scripts/validate_notebooks.py` (scenario-gallery category and nested
  discovery)

## 11. Task matrix

| Task | Status | Evidence |
|---|---|---|
| Source audit | COMPLETE | `docs/SCENARIO_SOURCE_AUDIT.md`; 10/10 parsed |
| Scenario mapping | COMPLETE | `JIMINY_SCENARIO_CATALOG.md`; 11 primary + 4 extensions |
| Notebook design | COMPLETE | 22-section structure in all 16 notebooks |
| Implementation | COMPLETE | 16 notebooks; actual APIs |
| Execution | COMPLETE | 16/16 fresh-kernel verified |
| Visualization | COMPLETE | 89 SVG assets; unified API |
| Validation | COMPLETE | 16/16 scenario; 40/40 full suite; 553 tests |
| Documentation | COMPLETE | Phase VI-C.1 deliverables and updates |
| Commit/tag/push | NOT PERFORMED | Explicitly withheld per instruction |

## 12. Verdict

Phase VI-C.1 is complete. The scenario gallery is executable, documented and
validated. The historical sources are preserved, every adaptation is documented,
and unsupported capabilities are clearly identified. No commit, tag, push or
release was performed.
