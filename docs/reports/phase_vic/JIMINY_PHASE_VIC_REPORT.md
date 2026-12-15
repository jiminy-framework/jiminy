# JIMINY Phase VI-C report

## Executive summary

Phase VI-C consolidated, demonstrated and validated the JIMINY reasoning
framework through an executable notebook suite.  The phase delivered:

- **24 notebooks** organized into twelve capability directories plus preserved
  legacy material;
- **24/24 notebooks verified** with fresh kernels, 724 cells (196 code) and zero
  execution failures;
- **553 passing regression tests**;
- a reusable **multirobot security scenario** and shared notebook utilities;
- a **flagship accountability notebook** covering decision, execution, override,
  counterfactual analysis, audit, explanation, verification and replay;
- **scientific-evaluation notebooks** that preserve historical artifacts and
  add bounded new runs;
- a unified visualization story, including the correction of the historical
  fabricated `p=0` stakeholder preference;
- the contribution matrix, notebook catalog, coverage matrix, validation report
  and demonstration guide.

No new reasoning paradigm was introduced.  No ROS 2 dependency was added.  The
phase did not start Phase VII and did not commit, tag, push or release.

## Baseline and constraints

| Item | Baseline |
|---|---|
| Branch | `feature/causal-reasoning-phase-iii` |
| Package version | `0.3.1` |
| Release label | `v0.3.1-rc.1` |
| Python | 3.10.12 |
| Regression suite at start | 551 passed in 58.01 s |
| Regression suite at completion | **553 passed in 47.52 s** |
| Notebook stack | nbformat 5.10.4, nbclient 0.10.4, nbconvert 7.17.0 |
| Graphviz | `dot` available |

Constraints honored:

- no commit, tag, push or release;
- no ROS 2 dependency;
- no new reasoning paradigm;
- historical notebooks preserved;
- historical evaluation artifacts preserved and distinguished from new runs;
- simulated scenarios labelled as simulated;
- every notebook uses actual public APIs, not fabricated outputs.

## Deliverables

| Deliverable | Location | Status |
|---|---|---|
| Executable notebook suite | `notebooks/` | Complete; 24/24 verified |
| Shared notebook utilities | `notebooks/common/jiminy_notebook.py` | Complete |
| Notebook generator | `notebooks/common/build_notebooks.py` | Complete |
| Reusable scenario | `notebooks/scenarios/multirobot_security.py` | Complete |
| Notebook validation harness | `scripts/validate_notebooks.py` | Complete |
| Notebook tree READMEs | `notebooks/README.md` and directory READMEs | Complete |
| Legacy preservation README | `notebooks/legacy/README.md` | Complete |
| Notebook catalog | `JIMINY_NOTEBOOK_CATALOG.md` | Complete |
| Coverage matrix | `JIMINY_NOTEBOOK_COVERAGE_MATRIX.md` | Complete |
| Validation report | `JIMINY_NOTEBOOK_VALIDATION_REPORT.md` | Complete |
| Demonstration guide | `JIMINY_DEMONSTRATION_GUIDE.md` | Complete |
| Contribution matrix | `docs/JIMINY_CONTRIBUTION_MATRIX.md` | Complete |
| Phase VI-C report | `JIMINY_PHASE_VIC_REPORT.md` | This document |
| Validation evidence | `experiments/reproducibility/notebook_validation.json` | Complete |
| Visualization regression tests | `tests/test_visualization_graph.py` | Complete |

Selected showcase notebooks (`00/01`, `01/01` and the flagship `10/05`) retain
executed outputs for inspection.  The validation harness validates their code
without modifying those saved outputs.

## Notebook organization

| Directory | Notebooks | Role |
|---|---|---|
| `00_getting_started` | 2 | Installation, first result, framework map |
| `01_normative_reasoning` | 2 | JIMINY semantics, stakeholder authority |
| `02_structured_argumentation` | 2 | ASPIC+ and JIMINY mapping |
| `03_causal_reasoning` | 2 | SCM, interventions, counterfactuals, causes |
| `04_integrated_reasoning` | 1 | End-to-end composition and non-substitutability |
| `05_decision_making` | 2 | Criteria, policies, argumentation-informed decisions |
| `06_runtime_reasoning` | 2 | Dynamic context, monitoring, budgets |
| `07_runtime_accountability` | 1 | Provenance, audit, replay |
| `08_explainability` | 2 | Why/why-not explanations and verification |
| `09_visualization` | 1 | Unified visualization gallery |
| `10_case_studies` | 5 | Applied narratives and flagship |
| `11_scientific_evaluation` | 2 | Ablation, policy comparison, runtime |

Every notebook follows the 20-heading template: title, motivation and problem
definition, learning objectives, prerequisites, scenario and assumptions,
knowledge representation, step-by-step reasoning, intermediate results, final
results, visualization, validation through assertions, limitations, negative
results, reproduction instructions, relation to the framework, exercises,
expected outputs, further reading, references and summary.

## Legacy preservation

The nine pre-Phase VI-C notebooks were moved from the flat `notebooks/`
directory into `notebooks/legacy/` and their relative paths were updated from
`../scenarios` to `../../scenarios` and from `os.path.abspath("..")` to
`os.path.abspath("../..")`.  Their reasoning content was not rewritten.  They
are preserved for historical reproduction but are not the primary learning path
and are not part of the smoke/standard validation tiers.  See
`notebooks/legacy/README.md`.

## Implementation highlights

### Shared utilities

`notebooks/common/jiminy_notebook.py` provides repository-root discovery,
deterministic seeding, environment metadata, table/markdown display, graph
rendering/export, explanation display, scenario loading, timing and assertion
helpers.  It contains no reasoning logic.

`notebooks/common/build_notebooks.py` generates the notebooks with consistent
20-heading structure and metadata (category, difficulty, estimated minutes,
prerequisites, phase, seed).  The generated notebooks are ordinary `.ipynb`
files; regeneration overwrites them.

### Reusable multirobot scenario

`notebooks/scenarios/multirobot_security.py` is a deterministic simulated
scenario with own LiDAR, sensor health, peer reports, trust, speed,
request-information, danger and harm variables.  It exposes nominal,
sensor-failure, untrusted-peer and lost-communication variants and is reused by
the integrated, runtime, accountability, case-study and flagship notebooks.  It
is not a ROS 2 node.

### Flagship notebook

`10_case_studies/05_autonomous_robot_accountability.ipynb` is the mandatory
end-to-end demonstration.  It follows a nominal stop decision, an
incomplete-information branch, and an external override to continue.  It
computes counterfactuals, actual causes, responsibility, argumentative support,
a decision justification, an accountability record, explanation verification
and replay.  It closes with a non-substitutability summary.

During validation, counterfactual abduction initially failed because the
actual world included the intervened endogenous variable `speed` and its
downstream outcome `harm`.  The notebook now uses the scenario's exogenous
observations for counterfactual queries, so the abduction is consistent and the
intervention is not mistaken for a pre-intervention observation.

### Scientific evaluation

`11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb` displays the
preserved 90-scenario ablation and controlled-ablation artifacts, runs a new
C0/C3/C4/C5 ablation on the ten persisted scenarios, and compares policies on
identical inputs.  `02_runtime_performance.ipynb` displays the preserved
runtime artifact and measures fast/deep latency on the ten scenarios.  Both
notebooks keep historical and new evidence separate, state that the new runs
are reproducibility checks rather than population estimates, and report
negative/inconclusive outcomes.

### Visualization consolidation

The unified views live in `jiminy/visualization/views.py`.  The historical
`stakeholder_preference_graph` fabricated `p=0` labels when the priority map
was empty.  The view now accepts explicit authority, uses effective/base
priorities when available, and labels missing authority `UNAVAILABLE`; it does
not invent preference edges.  Regression coverage is in
`tests/test_visualization_graph.py`.

## Validation evidence

| Check | Result |
|---|---|
| Notebook validation | 24/24 verified, 0 failed |
| Cells (code + markdown) | 724 (196 code + 528 markdown) |
| Total wall-clock | 108.4 s |
| Slowest notebook | Flagship, 28.1 s |
| Regression suite | 553 passed in 47.52 s |
| Fresh kernel per notebook | Yes |
| Independent working directory | Yes (notebook directory; generated assets isolated) |
| Assertions executed | Yes; assertion failures are cell errors |
| Raw evidence | `experiments/reproducibility/notebook_validation.json` |

See `JIMINY_NOTEBOOK_VALIDATION_REPORT.md` for per-notebook durations,
environment and defect history.

## Persistent task matrix

| ID | Capability | Notebook | Priority | Implementation | Execution | Assertions | Visualization | Evidence | Limitations | Next action |
|---|---|---|---|---|---|---|---|---|---|---|
| 00/01 | First run | `00_getting_started/01_hello_jiminy.ipynb` | P0 | Complete | VERIFIED | PASS | Decision graph | Validation JSON | Simulated | Maintain |
| 00/02 | Framework overview | `00_getting_started/02_framework_overview.ipynb` | P0 | Complete | VERIFIED | PASS | Causal graph | Validation JSON | Overview only | Maintain |
| 01/01 | Normative semantics | `01_normative_reasoning/01_jair_normative_reasoning.ipynb` | P0 | Complete | VERIFIED | PASS | Norm graph | Validation JSON | Not deontic logic | Maintain |
| 01/02 | Authority/priority | `01_normative_reasoning/02_stakeholder_priority_authority.ipynb` | P1 | Complete | VERIFIED | PASS | Stakeholder graph | Validation JSON; regression test | Authority is input | Maintain |
| 02/01 | ASPIC+ fundamentals | `02_structured_argumentation/01_aspic_fundamentals.ipynb` | P1 | Complete | VERIFIED | PASS | Argument graph | Validation JSON | Preferred exponential | Maintain |
| 02/02 | JIMINY–ASPIC+ mapping | `02_structured_argumentation/02_jiminy_aspic_mapping.ipynb` | P1 | Complete | VERIFIED | PASS | Argument graph | Validation JSON | Grounded merged theory | Maintain |
| 03/01 | SCM/interventions | `03_causal_reasoning/01_observation_intervention.ipynb` | P0 | Complete | VERIFIED | PASS | Causal graph | Validation JSON | Deterministic acyclic | Maintain |
| 03/02 | Counterfactuals/causes | `03_causal_reasoning/02_counterfactuals_actual_causation.ipynb` | P0 | Complete | VERIFIED | PASS | Counterfactual/cause graph | Validation JSON | Bounded, model-relative | Maintain |
| 04/01 | Integration | `04_integrated_reasoning/01_integrated_reasoning.ipynb` | P1 | Complete | VERIFIED | PASS | Integrated graph | Validation JSON | Grounded merged theory | Maintain |
| 05/01 | Decision policies | `05_decision_making/01_decision_policies.ipynb` | P1 | Complete | VERIFIED | PASS | Decision graph | Validation JSON | Engineering orderings | Maintain |
| 05/02 | Argumentation/decisions | `05_decision_making/02_argumentation_and_decisions.ipynb` | P1 | Complete | VERIFIED | PASS | Argument/decision graphs | Validation JSON | Acceptance not causation | Maintain |
| 06/01 | Dynamic context | `06_runtime_reasoning/01_dynamic_context_updates.ipynb` | P1 | Complete | VERIFIED | PASS | Decision graph | Validation JSON | Simulated snapshots | Maintain |
| 06/02 | Execution monitoring | `06_runtime_reasoning/02_execution_monitoring.ipynb` | P1 | Complete | VERIFIED | PASS | Monitoring graph | Validation JSON | Simulated execution | Maintain |
| 07/01 | Accountability | `07_runtime_accountability/01_decision_episode_accountability.ipynb` | P1 | Complete | VERIFIED | PASS | Provenance graph | Validation JSON | Model-relative replay | Maintain |
| 08/01 | Why/why-not | `08_explainability/01_explanations_why_and_why_not.ipynb` | P1 | Complete | VERIFIED | PASS | Explanation provenance | Validation JSON | Some kinds partial | Maintain |
| 08/02 | Verification | `08_explainability/02_explanation_verification.ipynb` | P1 | Complete | VERIFIED | PASS | Provenance graph | Validation JSON | Bounded completeness | Maintain |
| 09/01 | Visualization gallery | `09_visualization/01_unified_visualization_gallery.ipynb` | P0 | Complete | VERIFIED | PASS | All major views | Validation JSON; regression test | Assets ignored by Git | Maintain |
| 10/01 | Mobile robot | `10_case_studies/01_mobile_robot_navigation.ipynb` | P1 | Complete | VERIFIED | PASS | Causal/decision graphs | Validation JSON | Simulated | Maintain |
| 10/02 | Multirobot security | `10_case_studies/02_multirobot_coordination_security.ipynb` | P1 | Complete | VERIFIED | PASS | Argument/stakeholder/decision | Validation JSON | Simulated; not ROS 2 | Maintain |
| 10/03 | Handover | `10_case_studies/03_human_robot_handover.ipynb` | P1 | Complete | VERIFIED | PASS | Stakeholder/decision graphs | Validation JSON | Simulated | Maintain |
| 10/04 | Sensor failure | `10_case_studies/04_sensor_failure_incomplete_information.ipynb` | P1 | Complete | VERIFIED | PASS | Decision/monitoring graphs | Validation JSON | Simulated | Maintain |
| 10/05 | Flagship accountability | `10_case_studies/05_autonomous_robot_accountability.ipynb` | P0 | Complete | VERIFIED | PASS | Causal/argument/decision/provenance | Validation JSON | Simulated; deterministic | Maintain; use for demonstration |
| 11/01 | Ablation/policies | `11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb` | P2 | Complete | VERIFIED | PASS | Policy comparison plot | Validation JSON; historical artifacts | Ten-scenario reproducibility | Extend to larger set |
| 11/02 | Runtime performance | `11_scientific_evaluation/02_runtime_performance.ipynb` | P2 | Complete | VERIFIED | PASS | Runtime comparison plot | Validation JSON; historical artifact | Single machine; no hard real-time | Measure on target hardware |

## Negative and boundary results

- The dynamic-context notebook reports `INCONCLUSIVE`, `TIMEOUT` and
  `RESOURCE_LIMIT` outcomes explicitly; these are not hidden or treated as
  complete reasoning.
- The scientific-evaluation notebooks report descriptive results on ten
  persisted scenarios and do not claim population-level significance.
- The runtime notebook reports single-machine measurements and states that
  there is no hard real-time guarantee.
- The merged ASPIC+ theory uses grounded semantics because preferred
  enumeration is exponential; this is a tractability boundary.
- The notebooks do not claim real-world robot validation or ROS 2 integration.
- No new reasoning paradigm was introduced in Phase VI-C.
- Pre-existing historical reports and manifests retain machine-specific paths;
  they are preserved as historical evidence and are not part of the Phase VI-C
  notebooks or current release documents.

## Independent audit

An independent reviewer audit was performed on the notebook suite.  It checked
the section structure, executable assertions, absence of fabricated results,
relative-path discipline, limitation statements, validation-harness behaviour
and separation of reasoning layers.  The findings and corrections are:

| Severity | Finding | Correction |
|---|---|---|
| Blocking | Required section template was not actually present; reports claimed it. | Restructured every notebook to the 20-heading template (title, motivation/problem, objectives, prerequisites, scenario/assumptions, representation, step-by-step, intermediate, final, visualization, validation, limitations, negative results, reproduction, relation, exercises, expected outputs, further reading, references, summary). |
| Blocking | Flagship claimed a closing non-substitutability summary that was absent. | Added the summary table and text to the flagship's section 20. |
| Major | Coverage/contribution matrices overclaimed certificate content and scenario reuse. | Corrected primary/supporting notebook mapping; added an explicit engine-contribution assertion to the integrated notebook; added a missing-authority `UNAVAILABLE` graph to the stakeholder notebook. |
| Major | Validation harness could mark a zero-assertion notebook verified, counted stale directory assets, and did not record tiers. | Added an assertion-presence check, isolated per-notebook temporary asset directories, and tier/code-cell metadata. |
| Major | Generated evaluation artifacts embedded machine-local absolute paths. | Removed the generated evaluation directory, redirected harness output to temporary directories, and added `notebooks/assets/generated/` to `.gitignore`. |
| Minor | Documentation cited wrong section numbers and cell counts. | Updated section references and reported total cells as code + markdown. |
| Minor | Several assertions were tautological or too broad. | Strengthened the integrated, dynamic-context and runtime assertions. |
| Minor | Flagship computed override accountability and counterfactual verification without asserting them. | Added explicit assertions for both. |
| Minor | Graphviz fallback was claimed but not implemented. | `display_graph` now writes DOT/JSON fallback files when SVG/PNG rendering is unavailable. |
| Minor | Scientific-evaluation notebooks depended on historical artifacts without a clear failure message. | Added explicit artifact-existence checks and documented the dependency. |

The audit also confirmed that no ROS 2 dependency, Phase VII work or new
reasoning paradigm was introduced, and that the flagship counterfactuals use
exogenous observations only.  The corrected suite was re-executed and reports
24/24 verified.

## Next actions

- Maintain the notebook suite and rerun `scripts/validate_notebooks.py` when
  APIs change.
- Extend the scientific-evaluation notebooks to the larger generated scenario
  set when a pre-registered protocol is available.
- Measure runtime on target hardware with repetitions, jitter and process
  isolation before making deployment claims.
- Keep the legacy notebooks preserved; do not use them as the primary learning
  path.
- Do not start Phase VII or add ROS 2 dependencies without explicit approval.
- Do not commit, tag, push or release without explicit approval.

## Conclusion

Phase VI-C turned the framework into an executable, inspectable and validated
demonstration suite.  The notebooks show the normative, argumentative, causal,
decision, runtime, accountability, explainability, verification and
visualization capabilities as separate but composable contributions.  The
validation evidence is reproducible, the limitations are stated, and the
historical artifacts are preserved.  The next phase should build on this
evidence rather than replace it.
