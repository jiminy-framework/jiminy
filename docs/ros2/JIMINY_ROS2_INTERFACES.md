# JIMINY ROS 2 interfaces

Package `jiminy_interfaces`.  Essential runtime data is typed; extensible
evidence/certificates use versioned JSON payload strings.  Every interface has
a documented purpose in the `.msg`/`.srv`/`.action` file header.

## Messages

| Message | Purpose |
|---|---|
| `Observation` | one observation with timestamp, source, quality, confidence |
| `ObservationQuality` | explicit quality for one variable |
| `ContextSnapshot` | versioned context + fingerprints + policy + budget |
| `CandidateAction` | candidate interventions |
| `CandidateEvaluation` | per-candidate explicit evaluation (statuses, criteria) |
| `ReasoningStatus` | stage statuses, elapsed time, completeness claim |
| `Decision` | advisory decision with outcome enum and provenance JSON |
| `DecisionEvent` | recommended/requested/authorized/executed/overridden events |
| `ExecutionEvent` | observed execution/deviation |
| `ExplanationRecord` | explanation with verification/completeness |
| `Certificate` | machine-checkable certificate (not a safety guarantee) |
| `VerificationReport` | independent verification report |
| `AccountabilityRecord` | complete decision-episode accountability |

## Services (bounded synchronous)

| Service | Request → Response |
|---|---|
| `Reason` | scenario/context/observations/candidates/policy/mode/deadline → decision JSON + status |
| `Explain` | scenario/observations/policy/mode → explanation JSON |
| `Counterfactual` | scenario/observations/interventions/query → model-relative result JSON |
| `AnalyzeEvent` | scenario/observations/policy/mode/stages/prior → deep-analysis JSON |
| `VerifyComplexClaim` | claim/evidence → explicit failure (not implemented) |

## Actions (expensive operations, with feedback and cancellation)

`Reason`, `Explain`, `Counterfactual`, `AnalyzeEvent`.  Each has a goal, result
and feedback (`stage`, `elapsed_seconds`, `status`).  Cancellation is accepted
and checked before and after the core call.

## Decision outcome values

`SELECTED`, `ABSTAINED`, `INCONCLUSIVE`, `NO_FEASIBLE_ACTION`,
`REQUEST_INFORMATION`, `ESCALATE`, `DEFER_TO_SAFETY_CONTROLLER`, `TIMEOUT`,
`RESOURCE_LIMIT`, `FAILED`.

## Serialization

Typed messages are serialized with `rclpy.serialization`; round-trip tests exist
in `jiminy_ros_tests/test/test_interfaces.py`.  Opaque JSON is limited to
extensible evidence, certificates and provenance payloads; essential runtime
data (selected action, outcome, policy, context version, statuses) is typed.

## Not implemented

`VerifyComplexClaim` is defined but explicitly unsupported: the node returns
`success=false` with an explanatory error rather than fabricating a verdict.
