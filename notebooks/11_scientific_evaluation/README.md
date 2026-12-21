# 11 — Scientific evaluation

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_ablation_and_policy_comparison.ipynb` | advanced | 35 min | Preserved ablation artifacts, a new reproducibility run, and policy comparison on identical inputs. |
| `02_runtime_performance.ipynb` | advanced | 35 min | Preserved runtime results, new fast/deep measurements and honest non-guarantees. |
| `03_engineering_integration_evaluation.ipynb` | advanced | 30 min | Integrated prospective/retrospective checks, explanation and certificate verification, tamper rejection, budget governance, determinism and argumentation modes. |

## Learning objective

After this directory you can distinguish historical evidence from newly
executed evidence, reproduce a bounded evaluation, interpret negative or
non-significant results, and avoid overclaiming statistical significance or
hard real-time performance.

## Prerequisites

- `05_decision_making/01_decision_policies.ipynb`
- `06_runtime_reasoning/01_dynamic_context_updates.ipynb`
- `10_case_studies/01_mobile_robot_navigation.ipynb`

## Public APIs exercised

- `jiminy.evaluation.EvaluationHarness`, `ExperimentConfig`
- `jiminy.reasoning.ReasoningCoordinator`
- `jiminy.decision` policies

## Historical artifacts

These notebooks require the preserved artifacts under `experiments/raw_results/`.
If an artifact is missing they fail with a clear error instead of fabricating a
historical result.  New harness runs are written to a temporary directory and
removed after the summary is computed, so no machine-local absolute paths are
persisted.

## Validation

All three notebooks are in the long tier.  Assertions check artifact
preservation, run completeness, absence of errors, policy differences,
explanation and certificate verification, explicit budget statuses, determinism
and argumentation modes.  The engineering-integration notebook deliberately
does not reproduce the companion IWINAC head-collapse timing benchmark.

## Limitations

The new runs use ten persisted scenarios, not the historical 90-scenario
generated set.  Measurements are single-machine, descriptive and include
notebook overhead.  No statistical-significance or hard real-time claim is
made.  The scenarios are simulated.
