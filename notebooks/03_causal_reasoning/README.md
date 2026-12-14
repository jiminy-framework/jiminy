# 03 — Causal reasoning

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_observation_intervention.ipynb` | intermediate | 25 min | Structural causal models, observation vs intervention, prediction and `do`-queries. |
| `02_counterfactuals_actual_causation.ipynb` | advanced | 30 min | Counterfactual abduction, actual causes, responsibility and cause certificates. |

## Learning objective

After this directory you can distinguish observational prediction from
intervention, compute counterfactuals under explicit assumptions, identify
actual causes and interpret responsibility without overclaiming.

## Prerequisites

- `00_getting_started/02_framework_overview.ipynb`.
- For counterfactuals: `03_causal_reasoning/01_observation_intervention.ipynb`.

## Public APIs exercised

- `jiminy.causal.model.CausalModel`
- `jiminy.causal.causes` actual causes and responsibility
- `jiminy.causal.observation` observation sets and quality
- `jiminy.causal.verification` cause certificates and verification

## Validation

Both notebooks are in the smoke tier.  Assertions check deterministic
outcomes, uniqueness flags and certificate verification.

## Limitations

The models are finite, deterministic, acyclic and simulated.  Counterfactual
claims are model-relative.  Actual-cause search is bounded; resource limits are
reported explicitly.
