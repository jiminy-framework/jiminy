# JIMINY ROS 2 experimental protocol

## Environment

Record the ROS distribution, OS, Python version, CPU/RAM, core commit, package
versions and the exact scenario files.  Phase VII verification used ROS 2 Humble
natively (Ubuntu 22.04 base, Python 3.10.12) and ROS 2 Jazzy in a container
(`ros:jazzy-ros-base`, Python 3.12.3).

## Build

```bash
source /opt/ros/<distro>/setup.bash
export PYTHONPATH=/path/to/jiminy-core:$PYTHONPATH   # if the core is not installed
cd jiminy_ros/python_ws
colcon build --symlink-install
source install/setup.bash
```

## Tests

```bash
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1   # if system pytest plugins conflict
export JIMINY_REPO_ROOT=/path/to/jiminy-core
colcon test --packages-select jiminy_ros_tests
colcon test-result --verbose
```

## Demonstrations

```bash
ros2 launch jiminy_bringup jiminy.launch.py scenario_file:=/abs/scenario.yaml
ros2 run jiminy_examples obstacle_avoidance_demo --ros-args \
  -p scenario_file:=/abs/scenario.yaml
```

Demos A (obstacle), B (handover), C (conflicting stakeholders + argumentative
defeat), D (sensor failure → inconclusive), E (simulated override + retrospective
analysis).

## Metrics

Measure end-to-end decision latency, reasoning-stage latency, transport
overhead, queueing delay, explanation latency, retrospective-analysis latency,
deadline misses, cancellation latency, resource consumption, decision freshness,
decision quality and certificate availability.  Report median, mean, dispersion,
p95, p99 and maximum over sufficient repetitions.

Separate Python-core latency (measure `ReasoningCoordinator.fast_decide` in
process) from ROS 2 overhead (service round-trip minus core latency).

## Reproducibility

Seeds are recorded for generated instances.  Simulated outcomes are labelled
`simulated`.  Do not claim hard real-time guarantees.  Preserve historical
results; report negative results.

## Status

Phase VII executed the build and the interface/lifecycle/service tests on both
Humble (native) and Jazzy (container), and ran Demos A–E on Humble and Demo A on
Jazzy.  The full latency/QoS matrix was **not** executed; see
`JIMINY_ROS2_EXPERIMENTAL_RESULTS.md` for what is and is not verified.
