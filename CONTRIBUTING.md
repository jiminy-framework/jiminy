# Contributing to JIMINY

JIMINY is a normative reasoning and argumentation framework for autonomous,
multi-stakeholder decision making. It combines normative systems, formal
argumentation (ASPIC+), stakeholder preferences, and causal reasoning.

## Repository organization

The root is kept minimal. Source, documentation, tests, scenarios, notebooks,
experiments, scripts, and container definitions live in dedicated directories:

```
jiminy/        # Python production package
cli/           # command-line interface
tui/           # textual user interface
tests/         # automated test suite
scenarios/     # scenario YAML definitions
notebooks/     # executable demonstration notebooks
experiments/   # research experiments and evidence
scripts/       # maintenance and validation scripts
docker/        # container definitions
docs/          # documentation
ros2_ws/       # ROS 2 integration
```

Authoritative project governance lives in `docs/project/`. Historical phase
reports live in `docs/reports/phase_*/`.

## Getting started

1. Create a virtual environment and install the package in editable mode:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

2. Install optional dependencies:

   ```bash
   pip install -e ".[all]"
   ```

3. Run the test suite:

   ```bash
   pytest tests/
   ```

   Baseline: **622 tests collected, 622 passed, 0 failed**.

4. Run the CLI smoke test:

   ```bash
   jiminy --help
   ```

## Pull requests

- Keep the root directory minimal; do not add loose files at the top level.
- Do not relocate the `jiminy/` package to a `src/` layout.
- Preserve public APIs and entry points.
- Do not modify reasoning algorithms or change expected test outcomes.
- Update documentation links when moving files; keep the migration manifest
  `docs/development/REPOSITORY_MIGRATION_MAP.csv` current.
- Preserve user-ignored files (e.g. `scenarios/jair_alt.yaml`) — do not add
  them to Git.
- Do not commit generated artifacts (`build/`, `*.egg-info/`,
  `__pycache__/`, `.pytest_cache/`, notebook checkpoints).

## Documentation

- Documentation hierarchy: `docs/` (see `docs/README.md`).
- Update `AGENTS.md` when the structure changes.
- Scientific figures under `docs/assets/` and `experiments/figures/` may be
  tracked; do not indiscriminately ignore image/result files.

## ROS 2

ROS 2 integration is maintained separately under `ros2_ws/`. Do not claim ROS
2 validation unless the required environment is available.
