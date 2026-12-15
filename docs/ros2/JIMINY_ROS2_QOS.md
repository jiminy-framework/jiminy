# JIMINY ROS 2 QoS

## Profiles used

All typed runtime topics (`decision_event`, `reasoning_status`,
`context_snapshot`, `execution_event`, `accountability_record`,
`explanation_record`, `observation`) use:

```text
reliability = RELIABLE
durability  = TRANSIENT_LOCAL
history     = KEEP_LAST
depth       = 10
```

`TRANSIENT_LOCAL` makes the latest status/context snapshot available to late
subscribers.  `RELIABLE` is appropriate for advisory recommendations and
accountability records.

Action servers use the default ROS 2 action QoS profiles (reliable services and
status, best-effort feedback/status publication as provided by `rclpy.action`).

## Not configured

- `deadline`, `lifespan`, `liveliness` are not configured explicitly.
- No best-effort variant is provided for high-frequency observations.
- No QoS-overridable parameters are exposed yet.

## Evaluation status

- Reliable/durable profiles were exercised by the service/action integration
  tests and demos.
- Missing/stale/conflicting observations are handled at the application layer
  (quality tracking, context versioning), not by QoS alone.
- A systematic reliable-vs-best-effort, durability, history-depth and deadline
  matrix was **not** executed.  This is documented as a limitation rather than
  claimed as verified.

## Recommendations

For high-frequency sensor streams, expose a best-effort observation profile and
evaluate deadline/liveliness.  For accountability records, keep reliable +
transient-local.  Do not silently replace missing data with defaults; represent
missing/uncertain observations explicitly.
