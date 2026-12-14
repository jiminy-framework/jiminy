# 00 — Getting started

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_hello_jiminy.ipynb` | beginner | 10 min | Installation check, first normative/decision result, basic graph. |
| `02_framework_overview.ipynb` | beginner | 15 min | Capability map and the separation between normative, argumentative, causal and decision layers. |

## Learning objective

After this directory you can install JIMINY, load a scenario, inspect a
decision record, render a graph and explain which engine answers which
question.

## Prerequisites

- Python 3.10+ and the repository virtual environment.
- No prior JIMINY knowledge.
- Graphviz `dot` for rendered graphs (optional; notebooks fall back to DOT
  source if rendering is unavailable).

## Public APIs exercised

- `jiminy.engine.Jiminy`
- `jiminy.scenario.run_scenario_object`
- `jiminy.decision.DecisionEngine`
- `jiminy.visualization`

## Validation

Both notebooks are in the smoke tier and are executed by
`scripts/validate_notebooks.py`.  See
`../../JIMINY_NOTEBOOK_VALIDATION_REPORT.md`.

## Limitations

The scenarios are deterministic simulations.  The overview is a map, not a
substitute for the dedicated notebooks.
