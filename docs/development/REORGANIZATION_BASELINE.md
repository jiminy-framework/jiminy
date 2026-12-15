# Repository Reorganization Baseline

Recorded before any structural changes. This document captures the state of the
JIMINY repository so that post-migration validation can demonstrate equivalence
or improvement with no loss of tests, notebooks, scenarios, or reasoning
behaviour.

## Repository identification

- Repository root: `/home/odiseo/Projects/jiminyFramework/src/jiminy`
- Git root: `$(git rev-parse --show-toplevel)` = same path
- Current branch: `feature/causal-reasoning-phase-iii`
- Upstream: `origin git@github.com:jiminy-framework/jiminy.git`
- HEAD commit: `efed9fa` (Make scenario gallery notebooks self-contained and skip stale checkpoints)
- Tags: `v0.2.0-phase-v`, `v0.3.1-rc.1`
- Package version (pyproject.toml): `0.3.1` (`jiminy-engine`)
- Working tree has uncommitted modifications (see below) and untracked user files (preserved).

## Git state

- Tracked files: **1799**
- Tracked Python package files (`jiminy/**/*.py`): **55**
- Tracked CLI files (`cli/*.py`): **5**
- Tracked TUI files (`tui/**/*.py`): **11**
- Tracked documentation Markdown files (`docs/*.md`): **36**
- Tracked Markdown files at root: **108**
- Tracked tests (`tests/*.py`): **70** test modules
- Tracked scenario YAML sources (`scenarios/*.yaml`): **25**

### Uncommitted modifications (tracked, working tree)

Modified tracked files include: `JIMINY_MASTER_ROADMAP.md`,
`JIMINY_PROJECT_STATUS.md`, `JIMINY_RELEASE_CANDIDATE_CHECKLIST.md`,
`JIMINY_VISUALIZATION_GALLERY.md`, `cli/main.py`,
`docs/JIMINY_REQUIREMENTS_MATRIX.csv`, `docs/JIMINY_VISUAL_GRAMMAR.md`,
`jiminy/evaluation/__init__.py`, `jiminy/reasoning/__init__.py`,
`jiminy/reasoning/coordinator.py`, `jiminy/visualization/__init__.py`,
`jiminy/visualization/graph.py`, `jiminy/visualization/views.py`, several
scenario gallery notebooks and scenarios, and scenario files
`scenarios/demo_COMMA2026_jair.yaml`, `jiminy.yaml`, `jiminy_extended.yaml`,
`smoke_alarm.yaml`.

These user modifications are preserved and must not be lost or reverted.

### Untracked user files (preserved, not added to Git without authorization)

Root-level untracked (user-owned): `Dockerfile.core`,
`JIMINY_ASPIC_CONTRIBUTION_REPORT.md`, `JIMINY_DECISION_POLICY_COMPARISON.md`,
`JIMINY_PHASE_VII_REPORT.md`, `JIMINY_ROS2_EXPERIMENTAL_RESULTS.md`,
`JIMINY_ROS2_INTEGRATION_REPORT.md`, `JIMINY_RUNTIME_ACCOUNTABILITY_REPORT.md`,
`JIMINY_VISUALIZATION_MIGRATION_REPORT.md`, `ordenacion.tree`.

Untracked under `docs/`: `JIMINY_ARGUMENTATIVE_DECISION_MODES.md`,
`JIMINY_DECISION_POLICY_EVALUATION.md`, `JIMINY_PHASE_VII_TASK_MATRIX.csv`,
`JIMINY_ROS2_ARCHITECTURE.md`, `JIMINY_ROS2_EXPERIMENTAL_PROTOCOL.md`,
`JIMINY_ROS2_FAILURE_MODES.md`, `JIMINY_ROS2_INTERFACES.md`,
`JIMINY_ROS2_QOS.md`, `JIMINY_RUNTIME_ACCOUNTABILITY.md`,
`JIMINY_RUNTIME_CONTEXT.md`, `JIMINY_VISUALIZATION_MIGRATION.md`.

Untracked user/test/source files: `scripts/regenerate_visualization_acceptance.py`,
`jiminy/evaluation/policy_comparison.py`,
`jiminy/evaluation/visualization_acceptance.py`,
`jiminy/normative_taxonomy.py`, `jiminy/reasoning/argumentation.py`,
`jiminy/reasoning/process_isolation.py`, and several `tests/test_phase_vii*.py`.

Ignored per `.gitignore`: `.pytest_cache/`, `pytest-of-odiseo/`, `.venv/`,
`build/`, `jiminy_engine.egg-info/`, `__pycache__/`, `.superpowers/`,
`notebooks/.ipynb_checkpoints/`, `*.backup`, `*.backp`, and others.

## Baseline validation results

### Python test suite

- Command: `.venv/bin/python -m pytest tests/ -q`
- Tests collected: **622**
- Tests passed: **622**
- Tests failed: **0**
- Duration: ~60 s

### Notebooks

- Real (non-checkpoint) `.ipynb` files under `notebooks/`: **49**
  - Principal (00–12): **24**
  - Scenario gallery (`12_scenario_gallery`): **16**
  - Legacy (`legacy/`): **9**
- Checkpoint `.ipynb` files present (ignored by `.gitignore`).
- Principal notebooks must remain independently executable post-migration.

### CLI smoke test

- `python -m cli.main --help` succeeds and exposes subcommands:
  `validate, run, reason, decide, explain, verify, visualize,
  counterfactual, accountability, replay, scenario, benchmark`.

### Package build / install

- `pyproject.toml` uses setuptools, packages declared explicitly (no `src/` layout).
- Entry points: `jiminy = cli.main:main`, `jiminy-aspic`, `jiminy-causal`.
- `.venv` present; `jiminy` importable.

### Nested / external repositories (not part of this repo, not touched)

- `src/popf` (external planner solver, separate git history) — sibling of this repo in the workspace.
- `src/jiminy_ros` (ROS 2 integration, separate git history) — sibling of this repo in the workspace.
- Workspace root `/home/odiseo/Projects/jiminyFramework` contains colcon artifacts
  `build/`, `install/`, `log/` — not part of the JIMINY git repository.

## OpenCode / Superpowers artifacts

- `.superpowers/` present (ignored by `.gitignore`): agent caches, session
  plans under `docs/superpowers/plans/` (tracked):
  - `docs/superpowers/plans/2026-12-11-aspic-plus.md`
  - `docs/superpowers/plans/2026-12-12-causal-reasoning-phase-iii.md`
- No `AGENTS.md` exists at root (to be created).
- No `.opencode/` directory present.

## Notable duplicate / overlapping documentation candidates (to classify)

- `docs/ACCOUNTABILITY_MODEL.md` (tracked)
- root untracked `JIMINY_RUNTIME_ACCOUNTABILITY_REPORT.md` and
  `docs/JIMINY_RUNTIME_ACCOUNTABILITY.md`
- root untracked `JIMINY_SCENARIO_SOURCE_AUDIT.md` and
  `docs/JIMINY_SCENARIO_SOURCE_AUDIT.md` (tracked)
- Phase reports at root: `JIMINY_PHASE_V_REPORT.md` … `JIMINY_PHASE_VII_REPORT.md`

## Target structure (per reorganization plan)

```text
README.md
LICENSE
CHANGELOG.md
CITATION.cff
CONTRIBUTING.md
AGENTS.md
pyproject.toml
requirements.txt
jiminy/
cli/
tui/
ros2_ws/
docs/
notebooks/
scenarios/
experiments/
tests/
scripts/
docker/
.github/
.opencode/
```

## Acceptance criteria (to be verified post-migration)

1. Repository root is clean.
2. Authoritative documentation clearly identifiable under `docs/project/`.
3. Historical reports preserved under `docs/reports/`.
4. Scientific evidence preserved.
5. Public Python APIs remain compatible; no `src/` layout relocation.
6. Existing scenarios remain executable.
7. Existing notebooks remain executable.
8. No tests lost: collected count equivalent to 622.
9. Test results equivalent to baseline (622 passed, 0 failed).
10. Documentation links resolve.
11. ROS 2 paths consistent.
12. Docker and CI paths updated.
13. Generated artifacts correctly classified.
14. User files preserved.
15. Agent instructions reference the new structure.
16. Migration manifest complete.
