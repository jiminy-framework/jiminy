# 02 — Structured argumentation

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_aspic_fundamentals.ipynb` | intermediate | 25 min | ASPIC+ arguments, attacks, defeats and grounded/preferred acceptance. |
| `02_jiminy_aspic_mapping.ipynb` | intermediate | 30 min | Mapping JIMINY norms and causal claims into ASPIC+ without conflating acceptance with truth. |

## Learning objective

After this directory you can build an argumentation theory, distinguish
rebuttal/undercut attacks from defeats, compute grounded acceptance, and explain
why argument acceptance is not proof of causation.

## Prerequisites

- `00_getting_started/02_framework_overview.ipynb`.
- `01_normative_reasoning/01_jair_normative_reasoning.ipynb` (for the mapping
  notebook).

## Public APIs exercised

- `jiminy.aspic` argumentation theory, attacks, defeats and semantics.
- `jiminy.aspic.integration.from_jiminy`
- `jiminy.causal.aspic_bridge` for causal claims.

## Validation

Both notebooks are in the smoke tier.  The mapping notebook uses grounded
semantics for the merged theory and states the tractability rationale.

## Limitations

Preferred/complete enumeration is exponential and is not used for the merged
large theory.  The notebooks do not claim that ASPIC+ acceptance establishes
causal truth.
