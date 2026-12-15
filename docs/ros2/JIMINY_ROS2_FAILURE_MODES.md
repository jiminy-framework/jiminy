# JIMINY ROS 2 failure modes

## Implemented and tested

| Failure | Handling | Evidence |
|---|---|---|
| Missing observation | explicit `INCONCLUSIVE` / conservative decision | Demo D; coordinator partial path |
| Stale observation | `STALE` quality + warning; freshness parameter | `_on_observation` |
| Conflicting observation | warning; version increment | `_on_observation` |
| Out-of-order / stale context | `StaleContextError` rejection | `test_stale_context_is_rejected` |
| Invalid configuration | configure returns `FAILURE` with explicit issues | `test_invalid_configuration_is_rejected` |
| Unsafe change while active | parameter callback rejects immutable parameters | `test_immutable_parameter_is_rejected_while_active` |
| Reasoning timeout | explicit `TIMEOUT` status, no completion claim | coordinator budget tests |
| Reasoning resource limit | explicit `RESOURCE_LIMIT` | coordinator budget tests |
| Argumentation failure | `FAILED` stage; `PARTIAL` result in deliberative/restrictive | `test_argumentation_failure_is_explicit_and_never_silent` |
| Worker exception (isolated) | `ProcessIsolationError` | `test_phase_vii_vib18_vib19` |
| Worker timeout (isolated) | forced termination + `ProcessTimeout` | `test_process_isolation_terminates_on_timeout` |

## Not tested / not implemented

- Node restart and subscriber disconnection.
- Duplicate event de-duplication.
- Unavailable reasoning backend (SAT backend absence is reported by the core,
  but no ROS-level test).
- Context changes during an in-flight reasoning call (stale detection is at
  request entry; a mid-call change is not revalidated).
- Worker-process failure inside the ROS node (the primitive exists but is not
  wired in).
- Deadline misses / liveliness QoS.
- rosbag2 replay divergence.

## Principles

- Missing data is never silently replaced with a default.
- Incomplete reasoning is never reported as complete.
- Abstention is not an emergency stop; fallback is external.
- Recommendations are advisory; execution is not assumed.
