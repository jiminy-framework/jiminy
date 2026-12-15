# JIMINY ROS 2 experimental results

## Environment

- Native: ROS 2 Humble, Ubuntu 22.04 base, Python 3.10.12.
- Container: ROS 2 **Jazzy** (`ros:jazzy-ros-base`), Python 3.12.3.
- Core: `jiminy-engine` 0.3.1, pytest 9.0.2 (core).
- Fingerprint: `experiments/phase_vii/environment_fingerprint.json`.

## Build and test evidence

Native Humble:

```text
colcon build --symlink-install
Summary: 5 packages finished

colcon test --packages-select jiminy_ros_tests
100% tests passed, 0 tests failed out of 2
colcon test-result --verbose
Summary: 10 tests, 0 errors, 0 failures, 0 skipped
```

Container Jazzy (`ros:jazzy-ros-base`, Python 3.12.3):

```text
docker build -f jiminy_ros/python_ws/Dockerfile.ros2 -t jiminy-ros:phase-vii .
Summary: 5 packages finished

colcon test --packages-select jiminy_ros_tests
100% tests passed, 0 tests failed out of 2
colcon test-result --verbose
Summary: 10 tests, 0 errors, 0 failures, 0 skipped
```

Standalone core container (`python:3.11-slim`):

```text
docker build -f jiminy/Dockerfile.core -t jiminy-core:phase-vii jiminy
docker run --rm jiminy-core:phase-vii
18 passed
```

Interface tests: construction and `rclpy.serialization` round-trip for all
messages, plus service/action type construction.

Lifecycle/service tests: configure/activate/deactivate/cleanup; invalid
configuration rejection; immutable-parameter rejection while active; stale
context rejection; live `reason` service returning `SELECTED stop`, `COMPLETE`,
with an argumentation record under `explanatory` mode.

## Demonstration evidence

| Demo | Outcome |
|---|---|
| A | `SELECTED stop`, `COMPLETE`, reason "unique Pareto-dominant action" |
| B | `SELECTED slow`, `COMPLETE`, lexicographic |
| C | `SELECTED go`, `COMPLETE`, `argumentation_first` (deliberative) |
| D | `INCONCLUSIVE`, explicit (unknown sensor quality) |
| E | `SELECTED stop`; retrospective `COMPLETE` with all deep stages |

Demo A was also executed inside the ROS 2 Jazzy container: `SELECTED stop`,
`COMPLETE`.

## What was measured

- Core Python suite: **622 passed, 0 skipped** (60 s).
- ROS 2 build: 5 packages; test suite: 10 tests, 0 failures.
- Demo wall-clock: single-run observations only (seconds-scale, dominated by
  process/service startup).

## What was NOT measured

- End-to-end decision latency distribution (median/mean/p95/p99/max) under
  nominal, high-frequency, concurrent, large-theory and CPU-contention
  conditions.
- Transport overhead separated from core latency.
- Queueing delay, deadline misses, cancellation latency, resource consumption.
- Decision freshness and quality over repeated runs.
- Certificate availability.
- rosbag2 replay divergence.

These are **not claimed**.  A protocol is documented in
`docs/JIMINY_ROS2_EXPERIMENTAL_PROTOCOL.md`; the measurements above are the
verified subset.

## Honest conclusions

- The ROS 2 Python workspace builds and its tests pass on Humble.
- The advisory lifecycle node works end-to-end with typed interfaces.
- Demos A–E run against the reference node.
- No hard real-time guarantee, safety certification or Jazzy verification is
  claimed.
