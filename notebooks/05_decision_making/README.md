# 05 — Decision making

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_decision_policies.ipynb` | intermediate | 25 min | Decision criteria, Pareto frontier, unresolved actions and policy orderings. |
| `02_argumentation_and_decisions.ipynb` | advanced | 30 min | How argumentative acceptance informs — but does not replace — decision criteria. |

## Learning objective

After this directory you can compare policies on identical scenarios, explain
abstention, and show that policy choice changes selection without changing the
underlying causal or normative facts.

## Prerequisites

- `04_integrated_reasoning/01_integrated_reasoning.ipynb`
- For the second notebook: `02_structured_argumentation/02_jiminy_aspic_mapping.ipynb`

## Public APIs exercised

- `jiminy.decision.DecisionEngine`
- `jiminy.decision.policies` metadata
- `jiminy.visualization.views.decision_justification_graph`

## Validation

Both notebooks are in the smoke tier.  Assertions check that policies differ,
that `pareto_unique` can abstain, and that `lexicographic` selects on the
demonstrated scenarios.

## Limitations

Policies are engineering orderings, not normative theories.  Risk values are
illustrative inputs.  The scenarios are simulated.
