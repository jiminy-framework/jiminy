# 01 — Normative reasoning

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_jair_normative_reasoning.ipynb` | intermediate | 25 min | JIMINY normative semantics: norms, activation, violation, obligations and priorities. |
| `02_stakeholder_priority_authority.ipynb` | intermediate | 25 min | Stakeholder authority, base priorities, effective priority and the historical `p=0` labeling pitfall. |

## Learning objective

After this directory you can explain why a norm is activated or violated, how
stakeholder authority changes the selected obligation, and why an empty
priority mapping must not be rendered as a genuine `p=0` preference.

## Prerequisites

- `00_getting_started/02_framework_overview.ipynb`.
- Basic familiarity with rules and priorities.

## Public APIs exercised

- `jiminy.engine.Jiminy`
- `jiminy.norms.Norm`
- `jiminy.visualization.views.stakeholder_preference_graph`
- `jiminy.aspic.integration.from_jiminy`

## Validation

Both notebooks are in the smoke tier.  The stakeholder graph regression is
covered by `tests/test_visualization_graph.py`.

## Limitations

JIMINY is a normative procedure, not a full deontic logic.  Authority values
are stakeholder inputs, not objective moral facts.  The scenarios are
simulated.
