# JIMINY runtime context management

## Context snapshot

A `ContextSnapshot` (ROS 2 message and Python-side record) associates a reasoning
operation with:

- context identifier and version;
- observation timestamps and quality;
- model fingerprint (`CausalModel.hash()`);
- knowledge-base fingerprint;
- policy identifier and version;
- reasoning configuration and budget;
- candidate-action set.

## Staleness detection

The ROS 2 node tracks the current context id and version.  A request is rejected
as stale when observations have established a current context and:

- the request names a different `context_id`; or
- the request's `context_version` is older than the current version.

A request may establish a new context only while no observations exist yet.

## Out-of-order and concurrent updates

Observation callbacks increment the context version and log conflicting values
for the same variable.  Observations older than `observation_max_age_seconds`
are marked `STALE` and warned about.  The node does **not** silently replace
missing data with defaults; missing/uncertain observations lead to an explicit
`INCONCLUSIVE` or conservative decision.

## Limitations

- Versioning is monotonic per node; there is no distributed context consensus.
- Concurrent reasoning requests are handled by a reentrant callback group but are
  not guaranteed to observe a single immutable snapshot under heavy contention.
- Out-of-order delivery is detected for quality, not fully ordered causally.
- Process isolation for expensive reasoning is available as a primitive
  (`jiminy.reasoning.run_in_process`) but is not wired into the ROS 2 node by
  default.
