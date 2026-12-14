# 10 — Case studies

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_mobile_robot_navigation.ipynb` | intermediate | 25 min | Obstacle avoidance: norms, causal prediction, counterfactual comparison and decision. |
| `02_multirobot_coordination_security.ipynb` | advanced | 35 min | Own sensors, peer trust, safety/security/manufacturer constraints and argumentation. |
| `03_human_robot_handover.ipynb` | intermediate | 25 min | Stakeholder authority, conflicting preferences and decision justification. |
| `04_sensor_failure_incomplete_information.ipynb` | advanced | 30 min | Incomplete observations, `INCONCLUSIVE`, conservative fallback and recovery. |
| `05_autonomous_robot_accountability.ipynb` | advanced | 40 min | **Flagship:** decision, execution, override, accountability, explanation, verification and replay. |

## Learning objective

After this directory you can follow realistic simulated narratives from
scenario to decision to explanation to audit, and explain how each reasoning
layer contributes without conflating them.

## Prerequisites

The case studies assume the relevant earlier directories.  The flagship
assumes `04`, `06`, `07` and `08`.

## Public APIs exercised

- `jiminy.scenario.run_scenario_object`
- `jiminy.decision.DecisionEngine`
- `jiminy.reasoning.ReasoningCoordinator`
- `jiminy.causal.normative.AuditTrail`
- `jiminy.explainability` and `jiminy.visualization`

## Flagship

`05_autonomous_robot_accountability.ipynb` is the mandatory end-to-end
demonstration.  It uses a deterministic simulated multi-robot scenario, three
branches (nominal, incomplete information, external override), counterfactual
analysis, accountability records, explanation verification and a final
non-substitutability summary.

## Validation

All case studies are in the standard tier and are executed by
`scripts/validate_notebooks.py`.  The flagship is also the primary demonstration
path.

## Limitations

All scenarios are simulated and deterministic.  The case studies do not claim
real-world robot validation.  The multi-robot scenario is not a ROS 2 node.
