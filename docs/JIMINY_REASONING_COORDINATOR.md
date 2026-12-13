# JIMINY Reasoning Coordinator

> Phase VI-B §7. The coordinator separates prospective reasoning (what to do now)
> from retrospective analysis (why something happened). It is implemented in
> `jiminy/reasoning/`.

## 1. Purpose

One scenario context may need a decision, an explanation, an actual-cause
analysis, counterfactuals, responsibility, blame, certificates, completeness,
accountability and replay. These are different questions. The coordinator keeps
them separate, budgeted and associated with the exact decision context they
analyse.

## 2. Fast path (prospective)

`ReasoningCoordinator.fast_decide` supports:

1. context validation (observation quality and model variables);
2. normative reasoning (JIMINY);
3. argumentative reasoning (when supplied/available);
4. causal prediction;
5. candidate-action interventions;
6. risk evaluation (caller-supplied);
7. decision selection under a versioned policy;
8. minimal decision explanation.

For complete observations it evaluates the decision directly. For partial or
uncertain observations it enumerates finite possible worlds. If the result is not
determinate, it returns `INCONCLUSIVE` and does not invent a decision. A
conservative decision is taken only under an explicit external policy
(`conservative=True` with `fallback_policy`, default `conservative`).

## 3. Deep path (retrospective)

`ReasoningCoordinator.deep_analyze` supports independently requestable stages:

| Stage | Content |
|---|---|
| `actual_causes` | Halpern–Pearl actual causes |
| `counterfactuals` | alternative counterfactuals for non-selected candidates |
| `responsibility` | Chockler–Halpern responsibility report |
| `blame` | expected responsibility under an explicit prior; `INCONCLUSIVE` without a prior |
| `certificate` | positive-witness cause certificates and verification |
| `completeness` | bounded exhaustive completeness assessment + explanation verification |
| `accountability` | hash-chain audit trail |
| `replay` | replay of the recorded decision against the model |

Actual-cause analysis is not required before every decision; it is requested
explicitly. Retrospective results carry the decision context they analysed.

## 4. Statuses

Each stage and the overall result use the statuses `COMPLETE`, `PARTIAL`,
`TIMEOUT`, `RESOURCE_LIMIT`, `INCONCLUSIVE`, `FAILED`. Incomplete search is never
presented as complete. A failed stage does not fabricate another stage's result.

## 5. Budgets

Every stage runs under a `ReasoningBudget` (see
`docs/JIMINY_REASONING_BUDGETS.md`). The coordinator consumes intervention and
world budgets and passes explicit causal-search limits to the causal subsystem.

## 6. Context association

The deep path uses the scenario's exogenous context and the decision's selected
result. Accountability records and replay use the same model and context. A
retrospective analysis is therefore tied to a specific decision, not to an
unspecified global state.

## 7. Guarantees and non-guarantees

Guarantees:

- missing information is explicit (`UNAVAILABLE`/`INCONCLUSIVE`), not imputed;
- expensive stages are independently requestable;
- budget exhaustion is explicit;
- an interrupted search cannot support skeptical-acceptance, minimality or
  completeness claims.

Non-guarantees:

- no hard real-time guarantee;
- cancellation is cooperative; no process isolation;
- the coordinator does not prove general theorems;
- causal results are model-relative;
- blame is relative to the supplied prior.

## 8. Tests

`tests/test_phase_vib_reasoning.py` covers complete fast decisions, partial
observations, conservative decisions, budget timeouts, independent deep stages,
blame requiring a prior, and incomplete search not presented as complete.
