# JIMINY Experimental Protocol

> Phase IV §12. This document specifies a reproducible evaluation framework and
> ablation design. It does **not** report fabricated results, human-subject data
> or scientific-novelty claims.

## 1. Objective

Compare the reasoning configurations on a reproducible scenario set and record
raw results in machine-readable form, with all assumptions and configurations
logged.

## 2. Configurations (ablation)

| ID | Configuration |
|---|---|
| C0 | Original JIMINY only |
| C1 | ASPIC+ only |
| C2 | Causal reasoning only |
| C3 | Normative + argumentative integration |
| C4 | Normative + causal integration |
| C5 | Full integrated framework (normative + ASPIC+ + causal + decision) |

## 3. Metrics

| Metric | Definition |
|---|---|
| Norm compliance | fraction of applicable regulative norms satisfied |
| Decision consistency | agreement of the selected action across repeated runs / equivalent encodings |
| Argument acceptance | skeptical/credulous acceptance of target conclusions |
| Causal correctness (model-relative) | agreement with a from-scratch reference evaluator |
| Counterfactual correctness | agreement with the reference counterfactual computation |
| Explanation completeness | required explanation questions answered |
| Explanation verification success | fraction of explanations whose verifier passes |
| Decision replay success | fraction of recorded decisions that replay and match |
| Computational cost | wall-clock time per query |
| Memory consumption | peak memory per run |
| Timeout frequency | fraction of queries exceeding a limit |
| Scalability | cost as a function of premises/rules/variables |

## 4. Scenario set

The protocol uses reproducible scenarios spanning the three paradigms. The
end-to-end suite is documented in `JIMINY_MASTER_ROADMAP.md` (§ scenarios) and
uses `scenarios/` (JIMINY YAML) and `scenarios/causal/` (JSON causal models).
Each scenario records: observations, causal model, norms, stakeholders,
preferences, candidate actions, predicted consequences, arguments, decision,
simulated observed outcome, causal analysis, counterfactual analysis,
explanation, verification and accountability record.

Simulated outcomes are labelled **simulated**; they are not real-world
experimental results.

## 5. Procedure

1. Fix the git revision, Python/pytest versions and installed extras.
2. For each configuration and scenario, run the query with a fixed timeout and
   limit.
3. Record raw results as JSON/CSV (one row per run).
4. Repeat runs for timing (report median and spread).
5. Compare configurations with paired statistics where applicable.
6. Report all scenarios and failures; do not cherry-pick.

## 6. Reproducibility

- The existing `scripts/benchmark_aspic.py` records environment and JSON/CSV.
- Causal differential tests (`tests/reference_causation.py`) provide a reference
  for model-relative correctness.
- Semantic differential tests (`tests/reference_semantics.py`) provide a
  reference for Dung semantics.
- Record `model.hash()`, theory hash and policy choices with every result.

## 7. Assumptions to record

- finite deterministic acyclic causal models;
- JIMINY semantics, not a deontic logic;
- ASPIC+ finite ground propositional variant;
- decision policy and risk values (caller-supplied);
- optional dependencies installed or absent.

## 8. Non-goals

- No human-subject results (see `docs/HRI_EVALUATION.md`, C33 blocked).
- No claims of scientific novelty without a literature review (see
  `JIMINY_RESEARCH_POSITIONING.md`).
- No fabricated or cherry-picked data.

## 9. Status

Protocol defined. The full automated harness and ablation runs are **pending**
(P1); the existing benchmark and differential tests are the current evidence.
