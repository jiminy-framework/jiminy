# JIMINY ROS 2 Integration

> Phase IV §13. Investigation and design of an optional ROS 2 layer. The
> reasoning core stays independent of ROS 2. No unvalidated decision policy is
> connected to physical robot actuation.

## 1. Environment

| Field | Value |
|---|---|
| Target | ROS 2 Jazzy where compatible |
| Observed in this environment | ROS 2 **Humble** (`/opt/ros/humble`), `rclpy` present |
| Core dependency | none — `jiminy`, `jiminy.aspic`, `jiminy.causal`, `jiminy.decision` do not import ROS 2 |

The core must remain importable without ROS 2. Any ROS 2 adapter is an isolated
optional layer.

## 2. Boundary

```
ROS 2 topics/services/actions
        │  (adapter: message ↔ dataclass)
        ▼
jiminy.ros2_adapter  (pure Python, no rclpy at import)
        │
        ▼
jiminy.decision / jiminy.causal / jiminy.engine / jiminy.aspic
```

The adapter translates between ROS 2 message-shaped dictionaries and the
framework's plain dataclasses. It never calls actuators.

## 3. Interfaces

| Interface | ROS 2 mechanism | Direction | Payload |
|---|---|---|---|
| Context updates | topic (`jiminy/context`) | in | facts, exogenous values |
| Observations | topic (`jiminy/observations`) | in | observed outcomes |
| Candidate actions | service (`jiminy/evaluate`) | in/out | candidate interventions → evaluation |
| Decision evaluation | action (`jiminy/decide`) | in/out | decision request → decision + feedback |
| Normative assessment | service (`jiminy/norms`) | in/out | context → norm statuses |
| Causal queries | service (`jiminy/causal`) | in/out | do / counterfactual / causes |
| Explanation requests | service (`jiminy/explain`) | in/out | subject → structured explanation |
| Accountability events | topic (`jiminy/accountability`) | out | provenance records |

## 4. Node design

- **Lifecycle node** (`unconfigured → inactive → active → finalized`): configure
  loads the model and scenario; activate enables evaluation; deactivate stops
  producing decisions.
- **Diagnostics** (`diagnostic_msgs`): report model hash, scenario hash, policy,
  last decision id, replay status, timeouts.
- **rosbag2 / MCAP**: record the accountability topic for offline replay. The
  recorded `model_hash`/versions make replay possible with `replay_decision`.
- **Parameters**: model path, scenario path, policy, risk map, limits, frame ids.

## 5. Timing constraints and failure modes

| Concern | Constraint / mitigation |
|---|---|
| Causal enumeration | bounded by `max_worlds`; exceed → explicit `CausalLimit`, not a partial result |
| Cause search | bounded by `max_worlds`; timeout → abstain, do not actuate |
| ASPIC+ semantics | bounded by `max_subsets`; exceed → explicit limit |
| Decision | default `pareto_unique`; incomparable → **abstain**, publish unresolved set |
| Actuation | never direct; decisions are advisory; a separate validated controller actuates |
| Stale context | include timestamps; reject stale observations |
| Model drift | model hash/version in provenance; replay detects mismatch |
| Failure | publish a diagnostic and abstain; never fabricate a decision |

## 6. Feasibility

The adapter can be implemented as a pure-Python translation layer plus an
optional `rclpy` node guarded by an import check. The reasoning core is already
deterministic and bounded. A simulated demonstration can run the adapter with
synthetic observations and candidate actions without a physical robot.

**Not done in this phase:** a packaged `ament`/`colcon` ROS 2 package, message
definitions (`.msg`/`.srv`/`.action`), lifecycle node implementation, and
rosbag2/MCAP recording. These are P2 and require a ROS 2 workspace build. The
core boundary and the translation contract are specified here.

## 7. Safety note

Do not connect unvalidated decision policies directly to physical robot
actuation. Decisions are advisory and must pass an independent safety layer. The
default policy abstains on incomparable actions. Simulated outcomes are labelled
simulated, not real-world results.

## 8. Verification requirements (when implemented)

- Adapter round-trip tests (dataclass ↔ message-shaped dict).
- Decision/abstention behaviour under timeouts.
- Replay from recorded accountability events.
- Diagnostic reporting of limits and mismatches.
