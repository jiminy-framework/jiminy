# JIMINY ROS 2 architecture

## Target and verified environment

- Target: ROS 2 **Jazzy**, Ubuntu 24.04.
- Verified natively: ROS 2 **Humble**, Ubuntu 22.04 base, Python 3.10.12.
- Verified in a container: ROS 2 **Jazzy** (`ros:jazzy-ros-base`, Python
  3.12.3).  All five packages built with `colcon`, all 10 ROS tests passed, and
  Demo A ran end-to-end.
- Remaining unverified: Gazebo, rosbag2, diagnostics, Nav2/PlanSys2/BT adapters,
  full QoS/latency matrix.

## Workspace

`jiminy_ros/python_ws/src/` (a Python workspace, separate from the existing C++
`jiminy_msgs`/`jiminy_ros` packages so the two do not collide):

| Package | Type | Purpose |
|---|---|---|
| `jiminy_interfaces` | ament_cmake | Typed messages, services and actions |
| `jiminy_ros` | ament_python | Lifecycle-managed advisory reasoning node |
| `jiminy_bringup` | ament_cmake | Launch file and parameter file |
| `jiminy_examples` | ament_python | Reproducible demos A–E |
| `jiminy_ros_tests` | ament_cmake | Interface and lifecycle/service tests |

The Python core (`jiminy-engine`) remains installable without ROS 2.  ROS 2
packages depend on the core; the core does not depend on ROS 2.  No reasoning
algorithm is duplicated in the ROS 2 packages: the node calls
`jiminy.reasoning.ReasoningCoordinator` and `jiminy.scenario`.

## Lifecycle node

`jiminy_ros.jiminy_node.JiminyNode` implements `on_configure`, `on_activate`,
`on_deactivate`, `on_cleanup`, `on_shutdown` and `on_error`.

Parameters (validated at configure): `scenario_file`, `knowledge_base`,
`policy`, `policy_version`, `argumentation_mode`, `argumentation_semantics`,
`reasoning_mode`, `deadline_seconds`, `max_causal_worlds`,
`max_generated_arguments`, `max_search_states`, `observation_max_age_seconds`,
`enable_explanations`, `enable_certificates`, `visualization_theme`,
`context_id`.

Immutable-while-active parameters (`scenario_file`, `knowledge_base`, `policy`,
`policy_version`, `argumentation_mode`, `argumentation_semantics`,
`reasoning_mode`) are rejected by the parameter callback while the node is
active.

## Reasoning paths

- **Fast / prospective**: observation → context validation → (ASPIC+ if
  configured) → causal prediction → candidate evaluation → policy → decision.
  Served by `reason` (service) and `reason_action` (action with feedback and
  cancellation).
- **Deep / retrospective**: decision → actual causes → counterfactuals →
  responsibility → blame (requires prior) → certificates → completeness →
  accountability → replay.  Served by `analyze_event` / `analyze_event_action`.

Services and actions use a `ReentrantCallbackGroup`; the executable uses a
`MultiThreadedExecutor`.  This improves responsiveness but does **not** provide
CPU parallelism for pure-Python reasoning because of the GIL.  A process-based
isolation primitive exists (`jiminy.reasoning.run_in_process`, VIB-19) but is
not wired into the node by default.

## Advisory semantics

JIMINY is advisory by default.  The node never actuates a robot.  Decision
outcomes include `SELECTED`, `ABSTAINED`, `INCONCLUSIVE`, `NO_FEASIBLE_ACTION`,
`REQUEST_INFORMATION`, `ESCALATE`, `DEFER_TO_SAFETY_CONTROLLER`, `TIMEOUT`,
`RESOURCE_LIMIT`, `FAILED`.  Abstention is not an emergency stop.  Fallback
behaviour must be configured by an external policy or robot safety component.

## Not implemented (explicit)

- rosbag2/MCAP recording and replay.
- ROS 2 diagnostics / Prometheus metrics.
- Nav2, PlanSys2 and BehaviorTree.CPP adapters (design proposals only).
- Gazebo Harmonic integration.
- Full QoS/failure-injection matrix.
