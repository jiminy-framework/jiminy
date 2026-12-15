# JIMINY runtime accountability

## Distinct concepts

- **Recommended action** — JIMINY's advisory selection.
- **Requested action** — what a controller asks to execute.
- **Authorized action** — what a safety/authority component permits.
- **Executed action** — what was actually executed.
- **Observed outcome** — what was measured afterwards.

JIMINY never assumes a recommendation was executed.  Recommendations,
requested/authorized/executed actions and observed outcomes are correlated by
stable identifiers (`decision_id`, `context_id`, `context_version`, event ids).

## Recorded provenance

`AccountabilityRecord` carries decision provenance, external overrides,
execution failures, context changes, observed outcomes, model discrepancies,
retrospective explanations and verification results.  The ROS 2 node publishes
`decision_event` (kind `RECOMMENDED`) and `execution_event`; Demo E simulates an
operator override and requests retrospective analysis.

## Causal vs legal/moral responsibility

Causal responsibility (Halpern–Pearl) is distinct from legal or moral
responsibility.  The framework does not infer blame from causal responsibility
without an explicit epistemic prior; blame without a prior is reported as
`INCONCLUSIVE`.

## Deep (retrospective) path

Stages: actual causes, counterfactuals, responsibility, blame, certificate,
completeness, accountability, replay.  Stages are independently requestable and
budgeted.  The deep path is invoked through the `analyze_event` service/action
and does not block the fast path in the reference node (reentrant callback
group); CPU parallelism is not guaranteed under the GIL.

## Limitations

- The reference node does not persist records to a database; rosbag2 recording
  is not implemented.
- Deterministic replay is limited to the recorded model/context; environment
  non-determinism is documented as a limitation.
- Demo E's override/execution events are simulated; no robot was actuated.
