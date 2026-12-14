# Notebook scenarios

## `multirobot_security.py`

A reusable, deterministic simulated multi-robot security scenario.  It reuses
the vocabulary of the original TurtleBot3 examples (own LiDAR, peer reports,
trust, safety, navigation, security and manufacturer stakeholders) without
requiring ROS 2.

The scenario exposes:

- `STAKEHOLDERS`, `RISK`, `CANDIDATE_ACTIONS`, `NORMS`, `CONTRARINESS`;
- `causal_model()`;
- `build_scenario(exogenous=None, policy="pareto_unique")`;
- nominal, sensor-failure, untrusted-peer and lost-communication variants.

It is used by the integrated, runtime, accountability, case-study and flagship
notebooks.

## Persisted phase-v scenarios

The scientific-evaluation notebooks load the YAML scenarios under
`../../scenarios/phase_v/`.  These are the same deterministic scenarios used by
the evaluation harness; notebooks do not overwrite them.

## Simulation boundary

These are simulated scenarios.  They are not ROS 2 nodes and do not claim
real-world robot behaviour.  Predicted outcomes are model-relative.
