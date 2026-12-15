# JIMINY Reasoning Budgets

> Phase VI-B §8. Implementation: `jiminy/reasoning/budgets.py`. This document
> states what each budget mechanism guarantees and what it does not.

## 1. Budget fields

| Field | Meaning | Enforcement |
|---|---|---|
| `deadline_seconds` | wall-clock deadline | cooperative check before/during bounded stages; `TIMEOUT` |
| `max_generated_arguments` | maximum generated arguments | counter; `RESOURCE_LIMIT` |
| `max_search_states` | maximum search states | counter; `RESOURCE_LIMIT` |
| `max_causal_worlds` | maximum causal worlds/evaluations | passed to causal searches; `RESOURCE_LIMIT`/`CausalLimit` |
| `max_interventions` | maximum candidate interventions | counter; `RESOURCE_LIMIT` |
| `max_extensions` | maximum argumentation extensions | counter; `RESOURCE_LIMIT` |
| `max_memory_bytes` | traced memory limit | best-effort `tracemalloc` check; `RESOURCE_LIMIT` |

## 2. Statuses

`COMPLETE`, `PARTIAL`, `TIMEOUT`, `RESOURCE_LIMIT`, `INCONCLUSIVE`, `FAILED`.

- `COMPLETE`: the bounded stage finished within budget.
- `PARTIAL`: some stages completed and some were limited or inconclusive.
- `TIMEOUT`: the wall-clock deadline was exceeded.
- `RESOURCE_LIMIT`: a counter or memory limit was exceeded.
- `INCONCLUSIVE`: the available model/information cannot support a conclusion.
- `FAILED`: an explicit error occurred.

## 3. Guarantees

- A budget check is performed before and during bounded stages.
- Exceeding a limit stops the stage and returns an explicit status.
- An interrupted search cannot produce a `COMPLETE` claim.
- An interrupted search cannot support skeptical-acceptance, minimality or
  completeness claims.
- Deep stages are independent; a limited stage does not fabricate another stage's
  result.

## 4. Non-guarantees

- No hard real-time guarantee. Observed execution times are descriptive.
- Cancellation is cooperative. The coordinator does not kill threads/processes.
- Process isolation is not provided.
- Memory enforcement is best-effort; Python allocations may not be fully traced.
- Causal actual-cause search remains exponential in the worst case; `max_worlds`
  is an explicit bound, not a complexity improvement.

## 5. Usage

```python
from jiminy.reasoning import ReasoningBudget, ReasoningCoordinator

budget = ReasoningBudget(
    deadline_seconds=0.5,
    max_causal_worlds=1_000,
    max_interventions=8,
)
coordinator = ReasoningCoordinator(scenario, budget=budget)
result = coordinator.fast_decide()
```

`result.status` and each `result.stages[name].status` report completeness. A
`TIMEOUT` or `RESOURCE_LIMIT` result must not be interpreted as complete.

## 6. Tests

`tests/test_phase_vib_reasoning.py` covers deadline timeout, budget-limited deep
search (`RESOURCE_LIMIT` → `PARTIAL`) and the rule that incomplete search is not
presented as complete.
