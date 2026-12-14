# 08 — Explainability

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_explanations_why_and_why_not.ipynb` | intermediate | 25 min | Causal, counterfactual, argumentative, normative and decision explanation records. |
| `02_explanation_verification.ipynb` | advanced | 30 min | Independent verification, completeness assessment and provenance propagation. |

## Learning objective

After this directory you can generate why/why-not explanations, distinguish
explanation kinds, verify them against the model and state whether a
completeness claim is actually supported.

## Prerequisites

- `04_integrated_reasoning/01_integrated_reasoning.ipynb`
- For verification: `08_explainability/01_explanations_why_and_why_not.ipynb`

## Public APIs exercised

- `jiminy.explanation` builders
- `jiminy.explanation.verification.verify_explanation_record`,
  `assess_completeness`
- `jiminy.causal.verification` certificates
- `jiminy.visualization.views.explanation_provenance_graph`

## Validation

Both notebooks are in the standard tier.  Assertions check that verification
is independent, that completeness is not inferred from a record's own field,
and that failed verification is reported rather than hidden.

## Limitations

Completeness is bounded and model-relative.  Some explanation kinds are
explicitly partial.  The scenarios are simulated.
