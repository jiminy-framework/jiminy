# JIMINY runtime accountability report

## Model

JIMINY distinguishes:

- recommended action (advisory selection);
- requested action (controller request);
- authorized action (safety/authority decision);
- executed action (actual execution);
- observed outcome (measurement).

A recommendation is never assumed to have been executed.  Events are correlated
by `decision_id`, `context_id`, `context_version` and event ids.

## Recorded provenance

`AccountabilityRecord` carries decision provenance, external overrides, execution
failures, context changes, observed outcomes, model discrepancies, retrospective
explanations and verification results.  The ROS 2 node publishes
`decision_event` (kind `RECOMMENDED`) and `execution_event`; `analyze_event`
returns the deep-path record.

## Demo E (simulated)

`jiminy_examples.accountability_demo`:

1. calls `reason` and obtains a recommendation;
2. publishes a `REQUESTED` decision event;
3. publishes an `OVERRIDDEN` decision event from an operator;
4. publishes an `ExecutionEvent` with status `OVERRIDDEN` (simulated; no robot);
5. calls `analyze_event` with actual-cause, counterfactual, responsibility,
   certificate, completeness, accountability and replay stages.

Observed result: retrospective status `COMPLETE` with all deep stages present.

## Causal vs legal/moral responsibility

Causal responsibility (Halpern–Pearl) is distinct from legal or moral
responsibility.  Blame requires an explicit epistemic prior; without one the
blame stage is `INCONCLUSIVE`.  The framework does not infer blame from causal
responsibility.

## Limitations

- No persistent database; no rosbag2/MCAP recording.
- Deterministic replay is limited to the recorded model/context; environment
  non-determinism is documented.
- The override/execution events in Demo E are simulated.
- The deep path is budgeted and cooperative; it is not hard real-time.
- Process isolation exists as a primitive but is not wired into the node.
