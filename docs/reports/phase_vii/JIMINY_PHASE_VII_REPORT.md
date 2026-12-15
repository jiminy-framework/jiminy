# JIMINY Phase VII report

## Mission

Turn JIMINY into a reusable advisory cognitive-reasoning component for robotic
systems: ROS 2 integration, runtime reasoning, decision quality, execution
monitoring, runtime accountability, explainability, visualization consolidation
and reproducible experiments — while keeping the Python core independent of ROS 2
and preserving historical behaviour.

## Baseline verification

- Reported baseline: 551 tests.  Actual baseline at the start of Phase VII:
  **553 passed, 0 skipped** (`pytest -q`, 67 s).  The discrepancy is documented,
  not hidden.
- After Phase VII: **622 passed, 0 skipped** (Python core suite).
- ROS 2 (Humble) workspace: **10 tests, 0 failures, 0 errors, 0 skipped**.

Environment: `experiments/phase_vii/environment_fingerprint.json`.

## Work completed

### 1. Fast-path audit and ASPIC+ contribution

- Audited `ReasoningCoordinator.fast_decide`: historically it **never** built an
  ASPIC+ theory or supplied `argumentative_status`.  This explains why the
  `argumentation_first` policy always abstained and why C0/C3 and C4/C5 produced
  identical aggregate metrics.
- Implemented explicit modes `off` (default, historical), `explanatory`,
  `deliberative`, `restrictive` in `jiminy.reasoning.argumentation`.
- Tests: `tests/test_phase_vii_argumentation_modes.py` (9).
- Report: `JIMINY_ASPIC_CONTRIBUTION_REPORT.md`.

### 2. Decision-policy evaluation

- Evaluated all nine policies on the same ten Phase V scenarios with common
  inputs and a shared argumentative-status map.
- Metrics reported conditionally on selection and over all opportunities.
- Artifacts: `experiments/phase_vii/policy_comparison/`.
- Report: `JIMINY_DECISION_POLICY_COMPARISON.md`.

### 3. Normative violation taxonomy

- Added a versioned, opt-in taxonomy (`jiminy/normative_taxonomy.py`) with nine
  documented categories.  Historical JIMINY semantics are unchanged.
- Tests: `tests/test_phase_vii_normative_taxonomy.py` (10).

### 4. Visualization consolidation

- Added themes (`scientific`, `presentation`, `compact`, `debug`, `accessible`,
  `legacy`), PDF support, priority provenance, and explicit legacy views in the
  consolidated CLI.
- Regenerated the JAIR and stakeholder-priority examples from current reasoning
  results, with DOT/JSON/SVG/PNG/PDF and legacy PNGs plus side-by-side
  validation.
- Investigated `p=0`: it is a legacy-renderer default when `jim.priorities` is
  empty, not a declared priority; the unified graph reports `UNAVAILABLE` and
  provenance instead of fabricating zero.
- Tests: `tests/test_phase_vii_visualization.py` (10).
- Reports: `JIMINY_VISUALIZATION_MIGRATION_REPORT.md`,
  `JIMINY_VISUALIZATION_GALLERY.md`.

### 5. Phase VI-B outstanding tasks

- VIB-18 (expanded independent validation): seeded generated argumentation
  instances and generated finite causal models differentially validated against
  the independent reference implementations.
- VIB-19 (process isolation): optional worker-process primitive with timeout
  termination (`jiminy.reasoning.run_in_process`), tested.
- VIB-20 (additional Python versions): **not tested**; only Python 3.10.12 was
  available.
- Tests: `tests/test_phase_vii_vib18_vib19.py` (34).

### 6. ROS 2 workspace

- Python workspace `jiminy_ros/python_ws` with `jiminy_interfaces`, `jiminy_ros`,
  `jiminy_bringup`, `jiminy_examples`, `jiminy_ros_tests`.
- Lifecycle node, typed interfaces (13 msgs, 5 services, 4 actions), parameter
  validation, stale-context detection, observation quality handling, reason /
  explain / counterfactual / analyze-event services and actions with cancellation
  and feedback.
- Built with `colcon` on ROS 2 Humble; 10 tests pass.  The same workspace was
  built and tested inside a ROS 2 **Jazzy** container (`ros:jazzy-ros-base`,
  Python 3.12.3): 5 packages, 10 tests, 0 failures.
- Demos A–E executed end-to-end on Humble; Demo A also executed on Jazzy.
- Reports: `JIMINY_ROS2_INTEGRATION_REPORT.md`,
  `JIMINY_RUNTIME_ACCOUNTABILITY_REPORT.md`,
  `JIMINY_ROS2_EXPERIMENTAL_RESULTS.md`.

## Not implemented / not verified

- Gazebo Harmonic.
- rosbag2/MCAP recording and replay.
- ROS 2 diagnostics / Prometheus metrics.
- Nav2, PlanSys2 and BehaviorTree.CPP adapters (design proposals only).
- Full QoS and failure-injection matrix; full latency/p95/p99 experiment matrix.
- Python 3.9/3.11 clean-install tests (Python 3.12 was exercised via the Jazzy
  container for the core install and ROS tests, but the full core suite was not
  run there).
- Process isolation is implemented as a primitive but not wired into the ROS 2
  node.
- No safety certification, no hard real-time guarantees, no scientific-novelty
  claim.

## Negative / neutral results

- The default `argumentation_first` policy still abstains under `off` mode; this
  is intentional historical preservation, not a bug.
- The Phase V scenario set contains mostly conflicting obligations; many policies
  select actions with non-zero violations, and the `conservative`/`norm_first`
  policies abstain frequently.  These results are reported, not tuned away.

## Reproduce

```bash
cd src/jiminy
.venv/bin/python -m pytest -q
.venv/bin/python scripts/regenerate_visualization_acceptance.py
.venv/bin/python -c "from jiminy.evaluation.policy_comparison import run_policy_comparison; run_policy_comparison('scenarios/phase_v','experiments/phase_vii/policy_comparison')"
```

ROS 2: see `docs/JIMINY_ROS2_EXPERIMENTAL_PROTOCOL.md`.
