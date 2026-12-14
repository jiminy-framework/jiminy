# 07 — Runtime accountability

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_decision_episode_accountability.ipynb` | advanced | 30 min | Decision episodes, provenance, audit trail, replay and accountability records. |

## Learning objective

After this directory you can create an accountability record for a selected
decision, replay it against the same model and inspect what is and is not
proven by replay.

## Prerequisites

- `06_runtime_reasoning/02_execution_monitoring.ipynb`

## Public APIs exercised

- `jiminy.causal.normative.AuditTrail`
- `jiminy.scenario.run_scenario_object`
- accountability and replay helpers
- `jiminy.visualization.views.explanation_provenance_graph`

## Validation

The notebook is in the standard tier.  Assertions check that replay verifies
the recorded decision and that the accountability record carries provenance.

## Limitations

Replay verifies internal consistency relative to the recorded model and inputs;
it does not prove that the real world matched the model.  The scenario is
simulated.
