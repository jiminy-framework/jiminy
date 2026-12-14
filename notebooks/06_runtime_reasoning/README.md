# 06 — Runtime reasoning

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_dynamic_context_updates.ipynb` | advanced | 30 min | Context snapshots, incomplete observations, conservative fallback and explicit budgets. |
| `02_execution_monitoring.ipynb` | advanced | 30 min | Execution monitoring, deviation detection and recovery with bounded reasoning. |

## Learning objective

After this directory you can update a scenario at runtime, distinguish
`INCONCLUSIVE` from `FAILED`, request a conservative fallback, and interpret
`TIMEOUT`/`RESOURCE_LIMIT` statuses without presenting incomplete search as
complete.

## Prerequisites

- `04_integrated_reasoning/01_integrated_reasoning.ipynb`
- For monitoring: `06_runtime_reasoning/01_dynamic_context_updates.ipynb`

## Public APIs exercised

- `jiminy.reasoning.ReasoningCoordinator`, `ReasoningBudget`
- `jiminy.causal.observation.ObservationSet`
- `jiminy.runtime` monitoring APIs
- `jiminy.visualization.views.decision_justification_graph`

## Validation

Both notebooks are in the standard tier.  Assertions check `COMPLETE`,
`INCONCLUSIVE`, `TIMEOUT` and `RESOURCE_LIMIT` outcomes explicitly.

## Limitations

Budgets are cooperative, not hard real-time guarantees.  Cancellation is
cooperative and there is no process isolation.  The scenarios are simulated.
