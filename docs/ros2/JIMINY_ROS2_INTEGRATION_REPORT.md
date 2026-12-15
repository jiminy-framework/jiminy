# JIMINY ROS 2 integration report

## Scope and environment

- Target: ROS 2 Jazzy / Ubuntu 24.04.
- Verified natively: ROS 2 **Humble** / Ubuntu 22.04 base / Python 3.10.12.
- Verified in a container: ROS 2 **Jazzy** (`ros:jazzy-ros-base`, Python
  3.12.3): all five packages built, all 10 tests passed, Demo A ran.

## Workspace layout

`jiminy_ros/python_ws/src/`:

- `jiminy_interfaces` — ament_cmake; 13 messages, 5 services, 4 actions.
- `jiminy_ros` — ament_python; lifecycle node.
- `jiminy_bringup` — ament_cmake; launch + parameter YAML.
- `jiminy_examples` — ament_python; demos A–E.
- `jiminy_ros_tests` — ament_cmake; interface + lifecycle/service tests.

The existing C++ `jiminy_msgs`/`jiminy_ros`/`jiminy_terminal` packages in the
same repository are untouched; the Python workspace is independent.

## Core independence

The Python core (`jiminy-engine`) is installable without ROS 2.  The ROS 2 node
imports `jiminy.reasoning.ReasoningCoordinator`, `jiminy.scenario` and
`jiminy.causal`.  No reasoning algorithm is duplicated in ROS 2 packages.

## Lifecycle node

`JiminyNode` implements configure/activate/deactivate/cleanup/shutdown/error.
Parameters are validated; immutable parameters are rejected while active.
Services and actions are created on activation and destroyed on deactivation.
Observation callbacks maintain context version and observation quality.

## Verified build and tests

```text
colcon build --symlink-install  -> 5 packages finished
colcon test --packages-select jiminy_ros_tests -> 10 tests, 0 failures, 0 errors, 0 skipped
```

Tests cover:

- message/service/action construction and serialization round-trip;
- lifecycle transitions;
- invalid configuration rejection;
- immutable-parameter rejection while active;
- stale-context rejection;
- a live `reason` service call returning a typed decision.

## Verified demonstrations

| Demo | Scenario | Result |
|---|---|---|
| A — obstacle avoidance | `obstacle_avoidance.yaml` | `SELECTED stop`, `COMPLETE` |
| B — human–robot handover | `hri_handover.yaml` | `SELECTED slow`, `COMPLETE` (lexicographic) |
| C — conflicting stakeholders | `conflicting_stakeholders.yaml` | `SELECTED go`, `COMPLETE` (`argumentation_first`, deliberative) |
| D — sensor failure | `sensor_failure.yaml` (unknown sensor) | `INCONCLUSIVE` (explicit) |
| E — runtime accountability | `obstacle_avoidance.yaml` + simulated override | retrospective `COMPLETE` (all deep stages) |

Demo E publishes `decision_event` and `execution_event` and calls `analyze_event`.
The override/execution is simulated; no robot was actuated.

## Not implemented / not verified

- Gazebo Harmonic.
- rosbag2/MCAP record/replay.
- Diagnostics / Prometheus metrics.
- Nav2, PlanSys2, BehaviorTree.CPP adapters (design proposals only).
- Full QoS/failure-injection matrix.
- Wiring the process-isolation primitive into the node.

## Advisory semantics

JIMINY is advisory.  The node never actuates.  Recommendations, requested,
authorized and executed actions are distinct.  Abstention is not an emergency
stop; fallback is external.  No safety certification or hard real-time guarantee
is claimed.
