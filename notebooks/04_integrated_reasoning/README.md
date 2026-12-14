# 04 — Integrated reasoning

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_integrated_reasoning.ipynb` | advanced | 35 min | End-to-end integration of normative, argumentative and causal reasoning, with explicit separation of concerns. |

## Learning objective

After this directory you can run a scenario through all three reasoning
paradigms, inspect the merged ASPIC+ theory, and explain why the engines are
composable but not substitutable.

## Prerequisites

- `01_normative_reasoning/02_stakeholder_priority_authority.ipynb`
- `02_structured_argumentation/02_jiminy_aspic_mapping.ipynb`
- `03_causal_reasoning/02_counterfactuals_actual_causation.ipynb`

## Public APIs exercised

- `jiminy.scenario.run_scenario_object`
- `jiminy.end_to_end.run_scenario`
- `jiminy.aspic.integration.from_jiminy`
- `jiminy.causal.aspic_bridge`

## Validation

The notebook is in the standard tier.  It asserts that the record contains
separate causal, normative and argumentative contributions and that the merged
theory is evaluated under grounded semantics.

## Limitations

The merged theory uses grounded acceptance for tractability.  The scenario is
simulated.  Integration is an engineering composition, not a claim that one
formalism subsumes the others.
