# JIMINY Incomplete Information

> Phase VI-B §6. Implementation: `jiminy/causal/observation.py`. This document
> specifies the observation-quality model, finite possible-world reasoning and
> the explicit inconclusive/conservative results.

## 1. Observation qualities

| Quality | Meaning | Possible values |
|---|---|---|
| `KNOWN` | observed and trusted | the single value |
| `UNKNOWN` | no value available | the full domain |
| `UNCERTAIN` | value unreliable | declared alternatives, or full domain |
| `CONFLICTING` | incompatible values observed | declared alternatives, or full domain |
| `STALE` | observed earlier; may no longer hold | declared alternatives, or full domain |
| `UNAVAILABLE` | mechanism/variable unavailable | no conclusion |
| `INVALID` | invalid input | rejected, not imputed |

Unknown is **not** false and is **not** zero. Invalid inputs are rejected rather
than silently replaced. An unavailable exogenous mechanism makes the result
inconclusive.

## 2. Possible-world enumeration

`evaluate_possible_worlds` enumerates the finite product of possible exogenous
values and evaluates the model under the candidate interventions. It returns:

- `COMPLETE` only when the enumeration finished without hitting the limit;
- `RESOURCE_LIMIT` when the enumeration would exceed `max_worlds`;
- `INCONCLUSIVE` when the model cannot be evaluated or an exogenous mechanism is
  unavailable;
- `INVALID` when an observation is invalid or out of domain.

`determinate` is true only when the query has a single value across all possible
worlds. A non-determinate complete enumeration is still reported as inconclusive
for decision purposes.

## 3. Partial reasoning

Partial observations are handled by enumeration, not by defaulting. For example,
`obstacle=UNKNOWN, sensor_ok=KNOWN` yields both `obstacle=0` and `obstacle=1`
worlds; the outcome may be determinate or not depending on the model.

## 4. Conservative decisions and abstention

A conservative decision is only taken under an explicit external policy. The
coordinator's conservative path:

1. enumerates possible worlds for the no-action baseline and for each candidate;
2. computes the worst-case outcome across possible worlds (per the declared
   orientation);
3. computes worst-case norm violations and minimum authority/activated counts;
4. feeds explicit `CandidateEvaluation` objects to the `conservative` policy;
5. abstains if no unique candidate has zero violations and no avoidable adverse
   outcome, or if outcome information is incomplete.

The coordinator never invents a fallback action. If no explicit fallback policy is
provided, a partial observation produces `INCONCLUSIVE`.

## 5. Distinctions

- **Invalid model inputs**: rejected (`INVALID`), not imputed.
- **Partial observations**: enumerated; result may be determinate or inconclusive.
- **Uncertain observations**: declared alternatives, or full domain.
- **Inconsistent observations**: `CONFLICTING`; alternatives preserved.
- **Unavailable causal mechanisms**: `UNAVAILABLE`; result `INCONCLUSIVE`.

## 6. Guarantees and limitations

Guarantees:

- unknown is never treated as false;
- missing exogenous values are never silently imputed;
- enumeration limits are explicit and produce `RESOURCE_LIMIT`;
- any fallback action must come from an explicit external policy.

Limitations:

- enumeration is exponential in the number of unknown exogenous variables;
- the model is finite and deterministic;
- stale observations are treated as possible-value sets; no temporal update model
  is provided;
- conservative outcomes are model-relative, not safety guarantees.

## 7. Tests

`tests/test_phase_vib_observation.py` covers unknown-not-false, complete known
observations, invalid rejection, unavailable mechanisms, resource limits,
uncertain/conflicting alternatives and conservative outcomes.
`tests/test_phase_vib_reasoning.py` covers partial observations producing
`INCONCLUSIVE` and conservative decisions under an explicit policy.
