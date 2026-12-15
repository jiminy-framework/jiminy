# JIMINY contribution matrix

This matrix inventories the contributions demonstrated by the Phase VI-C
notebook suite and maps each contribution to its implementation, public API,
notebook evidence, validation and limitations.  It is intended for researchers,
reviewers and integrators who need to distinguish what JIMINY contributes from
what it merely uses or simulates.

The Phase VI-C report is
[`../JIMINY_PHASE_VIC_REPORT.md`](../JIMINY_PHASE_VIC_REPORT.md).  The notebook
catalog is [`../JIMINY_NOTEBOOK_CATALOG.md`](../JIMINY_NOTEBOOK_CATALOG.md).
The coverage matrix is
[`../JIMINY_NOTEBOOK_COVERAGE_MATRIX.md`](../JIMINY_NOTEBOOK_COVERAGE_MATRIX.md).

## 1. Contribution types

| Type | Meaning | Phase VI-C evidence |
|---|---|---|
| Conceptual | A distinction, model or argument that clarifies the problem. | Separation of normative, argumentative and causal layers; non-substitutability; explicit assumptions and limitations. |
| Implementation | A concrete, tested software capability. | Public Python API, 553 passing tests, 24 executable notebooks. |
| Demonstration | An executable narrative that shows the capability in use. | Case studies and the flagship accountability notebook. |
| Evaluation | A reproducible measurement or comparison. | Historical Phase VI/VI-B artifacts plus new ablation, policy and runtime runs. |
| Visualization | A view that makes the reasoning inspectable. | Unified graph grammar and authority-aware stakeholder graph. |
| Negative / boundary | An explicit statement of what is not claimed or not supported. | No ROS 2 claim, no hard real-time guarantee, no population-level significance, no new reasoning paradigm. |

## 2. Capability matrix

| Contribution | Implementation / public API | Primary notebook | Supporting notebooks | Tests / evidence | Limitations |
|---|---|---|---|---|---|
| JIMINY normative procedure | `jiminy.engine.Jiminy`, `jiminy.norms.Norm` | `01_normative_reasoning/01_jair_normative_reasoning.ipynb` | `00/02`, `04/01`, `10/01`, `10/03` | pytest normative suite; notebook assertions | Normative procedure, not a deontic logic |
| Stakeholder authority and effective priority | `Jiminy`, priority/authority APIs, `stakeholder_preference_graph` | `01_normative_reasoning/02_stakeholder_priority_authority.ipynb` | `10/02`, `10/03`, `10/05` | `tests/test_visualization_graph.py`; notebook assertions | Authority is a stakeholder input, not objective moral truth |
| Contrariness and priority semantics | JIMINY priority/contrariness APIs | `01/01`, `01/02` | `04/01`, `10/02` | pytest; notebook assertions | Finite examples; no completeness claim |
| ASPIC+ argumentation | `jiminy.aspic` theory, attacks, defeats, semantics | `02_structured_argumentation/01_aspic_fundamentals.ipynb` | `02/02`, `04/01`, `05/02`, `10/02` | pytest ASPIC+ suite; notebook assertions | Preferred/complete enumeration is exponential |
| Norm-to-ASPIC+ mapping | `jiminy.aspic.integration.from_jiminy` | `02_structured_argumentation/02_jiminy_aspic_mapping.ipynb` | `04/01`, `05/02` | pytest integration tests; notebook assertions | Merged theory evaluated under grounded semantics |
| Causal claims as defeasible conclusions | `jiminy.causal.aspic_bridge` | `02/02`, `04/01` | `10/05` | pytest bridge tests; notebook assertions | Acceptance is not proof of causation |
| Structural causal models | `jiminy.causal.model.CausalModel` | `03_causal_reasoning/01_observation_intervention.ipynb` | `03/02`, `10/01`, `10/05` | pytest causal suite; notebook assertions | Finite deterministic acyclic models |
| Intervention (`do`) semantics | `CausalModel.evaluate(interventions=...)` | `03/01` | `04/01`, `05/01`, `10/01` | pytest; notebook assertions | Model-relative predictions |
| Counterfactual abduction | `CausalModel.counterfactual` | `03_causal_reasoning/02_counterfactuals_actual_causation.ipynb` | `10/01`, `10/05` | pytest; notebook assertions | Model-relative; explicit abduction assumptions |
| Actual causation and responsibility | `jiminy.causal.causes` | `03/02` | `10/05` | pytest; notebook assertions | Bounded search; resource limits reported |
| Cause certificates and verification | `jiminy.causal.verification`, `jiminy.explanation.verification` | `08/02` | `10/05` | pytest verification suite; notebook assertions | Bounded exhaustive recomputation |
| Decision criteria and Pareto frontier | `jiminy.decision.DecisionEngine` | `05_decision_making/01_decision_policies.ipynb` | `10/01`, `10/03`, `10/05` | pytest decision suite; notebook assertions | Criteria are engineering choices |
| Decision policies and abstention | `jiminy.decision.policies` | `05/01` | `05/02`, `11/01` | pytest; notebook assertions | Policies are not normative theories |
| Argumentation-informed decisions | `DecisionEngine`, ASPIC+ acceptance | `05_decision_making/02_argumentation_and_decisions.ipynb` | `10/02`, `10/05` | pytest; notebook assertions | Acceptance is not causation |
| Dynamic context updates | `jiminy.reasoning.ReasoningCoordinator` | `06_runtime_reasoning/01_dynamic_context_updates.ipynb` | `10/04` | pytest runtime suite; notebook assertions | Simulated snapshots |
| Incomplete observations and `INCONCLUSIVE` | `jiminy.causal.observation`, coordinator | `06/01`, `10/04` | `10/05` | pytest; notebook assertions | No epistemic completeness claim |
| Execution monitoring and recovery | `jiminy.runtime` monitoring APIs | `06_runtime_reasoning/02_execution_monitoring.ipynb` | `10/04`, `10/05` | pytest; notebook assertions | Simulated execution |
| Reasoning budgets and degradation | `jiminy.reasoning.budgets.ReasoningBudget` | `06/01` | `11/02` | pytest; notebook assertions | Cooperative budgets; no hard real-time guarantee |
| Accountability provenance and replay | `jiminy.causal.normative.AuditTrail` | `07_runtime_accountability/01_decision_episode_accountability.ipynb` | `10/05` | pytest accountability suite; notebook assertions | Replay is model-relative |
| Decision episodes and audit trail | Audit and provenance APIs | `07/01` | `10/05` | pytest; notebook assertions | Recorded inputs only |
| Why/why-not explanations | `jiminy.explanation` builders | `08_explainability/01_explanations_why_and_why_not.ipynb` | `10/05` | pytest explanation suite; notebook assertions | Some explanation kinds are partial |
| Explanation verification | `jiminy.explanation.verification` | `08_explainability/02_explanation_verification.ipynb` | `10/05` | pytest; notebook assertions | Bounded and model-relative |
| Explanation provenance | Provenance and verification APIs | `08/02` | `07/01`, `10/05` | pytest; notebook assertions | Not proof of real-world truth |
| Unified visualization | `jiminy.visualization.views` | `09_visualization/01_unified_visualization_gallery.ipynb` | all graph-producing notebooks | `tests/test_visualization_graph.py`; notebook assertions | Generated assets ignored by Git by default |
| Authority-aware stakeholder visualization | `stakeholder_preference_graph` | `01/02`, `09/01` | `10/02`, `10/03` | visualization regression tests | Missing authority is `UNAVAILABLE`, not `p=0` |
| End-to-end integration | `jiminy.end_to_end.run_scenario`, `jiminy.scenario.run_scenario_object` | `04_integrated_reasoning/01_integrated_reasoning.ipynb` | case studies, flagship | pytest end-to-end suite; notebook assertions | Simulated scenarios |
| Mobile robot navigation case | Phase-v obstacle scenario | `10_case_studies/01_mobile_robot_navigation.ipynb` | `11/01` | notebook assertions | Simulated |
| Multi-robot security case | `notebooks/scenarios/multirobot_security.py` | `10_case_studies/02_multirobot_coordination_security.ipynb` | `06/01`, `10/05` | notebook assertions | Simulated; not ROS 2 |
| Human–robot handover case | Phase-v handover scenario | `10_case_studies/03_human_robot_handover.ipynb` | `01/02`, `05/01` | notebook assertions | Simulated |
| Sensor failure / incomplete information | Phase-v sensor failure and multirobot variants | `10_case_studies/04_sensor_failure_incomplete_information.ipynb` | `06/01`, `06/02` | notebook assertions | Simulated |
| Flagship accountability narrative | Integrated multirobot scenario | `10_case_studies/05_autonomous_robot_accountability.ipynb` | `07/01`, `08/02` | notebook assertions; validation harness | Simulated; deterministic |
| Ablation evaluation | `jiminy.evaluation.EvaluationHarness` | `11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb` | — | historical artifacts; notebook assertions | Ten-scenario reproducibility check, not population estimate |
| Policy comparison | `DecisionEngine`, policy metadata | `11/01` | `05/01` | notebook assertions | Descriptive |
| Runtime performance measurement | Coordinator timing | `11_scientific_evaluation/02_runtime_performance.ipynb` | `06/01` | historical artifact; notebook assertions | Single machine; no hard real-time guarantee |

## 3. Non-substitutability

The notebooks explicitly demonstrate that the layers answer different
questions and cannot replace one another:

| Question | Layer | What it does not provide |
|---|---|---|
| Which action is normatively required or permitted under stakeholder authority? | JIMINY normative reasoning | It does not prove causation or explain argument defeat structure. |
| Which arguments survive attacks and defeats? | ASPIC+ argumentation | It does not prove causal truth or select a robot action by itself. |
| What would happen under an intervention? | Causal SCM | It does not decide which outcome is normatively acceptable. |
| Which action should be selected under explicit criteria and policy? | Decision engine | It does not establish normative truth or causal identification. |
| What happened and why? | Accountability, explanation and verification | It does not replace the decision procedure or the causal model. |
| How should the reasoning be inspected? | Visualization | It does not add reasoning semantics. |

The flagship notebook closes with this non-substitutability summary.

## 4. Legacy-to-new mapping

| Legacy notebook | New location / role |
|---|---|
| `example_jair.ipynb` | `01_normative_reasoning/01_jair_normative_reasoning.ipynb` |
| `jair_authority.ipynb` | `01_normative_reasoning/02_stakeholder_priority_authority.ipynb` |
| `example_usage.ipynb` | `00_getting_started/01_hello_jiminy.ipynb` and `02_framework_overview.ipynb` |
| `jiminy_example.ipynb` | `00_getting_started/01_hello_jiminy.ipynb` |
| `demo_COMMA2026_jair.ipynb` | `10_case_studies/02_multirobot_coordination_security.ipynb` and `10/05` |
| `demo_COMMA_jiminy_example.ipynb` | `04_integrated_reasoning/01_integrated_reasoning.ipynb` |
| `turtlebot3_obstacle.ipynb` | `10_case_studies/01_mobile_robot_navigation.ipynb` |
| `turtlebot3_lidar_attacked_peer.ipynb` | `10_case_studies/02_multirobot_coordination_security.ipynb` |
| `turtlebot3_lidar_attacked_stop.ipynb` | `10_case_studies/04_sensor_failure_incomplete_information.ipynb` and `10/05` |

The legacy notebooks are preserved under `notebooks/legacy/` for historical
reproduction; they are not the primary learning path.

## 5. What Phase VI-C did not do

- It did not start Phase VII.
- It did not add a ROS 2 dependency or claim ROS 2 integration.
- It did not introduce a new reasoning paradigm.
- It did not claim real-world robot validation.
- It did not claim population-level statistical significance.
- It did not claim hard real-time guarantees.
- It did not overwrite historical evaluation artifacts.
- It did not commit, tag, push or release.

## 6. Evidence and reproducibility

- Notebook validation: 24/24 verified, 0 failed, 724 cells (196 code), 108.4 s
  total on the recorded machine.
- Regression suite: 553 passed in 47.52 s.
- Validation evidence:
  `experiments/reproducibility/notebook_validation.json`.
- Validation report:
  [`../JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](../JIMINY_NOTEBOOK_VALIDATION_REPORT.md).
- Phase VI-C report:
  [`../JIMINY_PHASE_VIC_REPORT.md`](../JIMINY_PHASE_VIC_REPORT.md).
- Demonstration guide:
  [`../JIMINY_DEMONSTRATION_GUIDE.md`](../JIMINY_DEMONSTRATION_GUIDE.md).

## 7. References to deeper documentation

- `docs/JIMINY_ARCHITECTURE.md`
- `docs/JAIR_SEMANTICS.md`
- `docs/ASPIC_PLUS.md`
- `docs/CAUSAL_REASONING.md`
- `docs/ASPIC_CAUSAL_INTEGRATION.md`
- `docs/JIMINY_DECISION_MODEL.md`
- `docs/JIMINY_REASONING_COORDINATOR.md`
- `docs/JIMINY_REASONING_BUDGETS.md`
- `docs/JIMINY_INCOMPLETE_INFORMATION.md`
- `docs/JIMINY_ACCOUNTABILITY_MODEL.md`
- `docs/JIMINY_EXPLANATION_MODEL.md`
- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`
- `docs/JIMINY_VISUALIZATION_ARCHITECTURE.md`
- `docs/JIMINY_VISUAL_GRAMMAR.md`
- `docs/JIMINY_THREATS_TO_VALIDITY.md`
- `docs/JIMINY_REQUIREMENTS_MATRIX.csv`
