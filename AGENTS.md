# Agent instructions — JIMINY repository

This file tells OpenCode / Superpowers agents how to work in this repository
after the structural consolidation. It replaces any per-agent instruction that
references the pre-reorganization layout.

## Repository root

Keep the root minimal. Authoritative tracked root files:

```
README.md
LICENSE
CHANGELOG.md
CITATION.cff
CONTRIBUTING.md
AGENTS.md
pyproject.toml
requirements.txt
.gitignore
jiminy/        # Python production package (do not relocate to src/)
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
.github/       # CI/CD
.opencode/     # OpenCode configuration
```

## Python package

- Package: `jiminy/` at repository root (NOT a `src/` layout).
- Subpackages preserved: `jiminy.aspic`, `jiminy.causal`, `jiminy.decision`,
  `jiminy.evaluation`, `jiminy.explanation`, `jiminy.reasoning`,
  `jiminy.scenario`, `jiminy.visualization`.
- Terminal-facing code lives in `jiminy/interfaces/cli/` and
  `jiminy/interfaces/tui/`. Root `cli/` and `tui/` are compatibility shims
  that re-export the public names; do not move the real code back.
- Public APIs and entry points must remain compatible:
  - `jiminy = cli.main:main`
  - `jiminy-aspic = cli.aspic_cli:main`
  - `jiminy-causal = cli.causal_cli:main`
- Do not rename modules for aesthetic reasons. Do not modify reasoning
  algorithms or change expected test outcomes.

## Documentation locations

- Governance (authoritative): `docs/project/`
  - `JIMINY_PROJECT_STATUS.md`, `JIMINY_MASTER_ROADMAP.md`,
    `JIMINY_REQUIREMENTS_MATRIX.csv`, `JIMINY_CONTRIBUTION_MATRIX.md`
- Historical phase reports: `docs/reports/phase_*/`
- Independent audits: `docs/audits/`
- Theory / scientific foundations: `docs/theory/{normative,aspic,causal,integration}/`
- Capabilities: `docs/capabilities/{decision,reasoning,accountability,explainability,verification,visualization}/`
- Architecture: `docs/architecture/`
- ROS 2: `docs/ros2/`
- User guide: `docs/user_guide/{notebooks,scenarios}/`
- Research: `docs/research/`
- Releases: `docs/releases/`
- Development: `docs/development/`
  - `REORGANIZATION_BASELINE.md`
  - `REPOSITORY_MIGRATION_MAP.csv`
  - `REPOSITORY_REORGANIZATION_REPORT.md`
  - `REPOSITORY_STRUCTURE.md`
  - `GENERATED_ARTIFACTS_POLICY.md`
  - `DOCUMENTATION_POLICY.md`
  - `REPOSITORY_VALIDATION_REPORT.md`
  - `superpowers/` (Superpowers development plans)

## Tests

- `pytest` discovery: `testpaths = ["tests"]` in `pyproject.toml`.
- Baseline: **622 tests collected, 622 passed, 0 failed**.
- Do not delete tests, weaken assertions, or change expected outcomes.

## Notebooks

- Principal notebooks under `notebooks/00_getting_started` … `notebooks/12_scenario_gallery`.
- Historical notebooks under `notebooks/legacy/`.
- Every principal notebook must remain independently executable.
- Update imports, scenario paths, and doc links when moving notebooks.

## Scenarios

- `scenarios/*.yaml` preserve normative semantics.
- `scenarios/jair_alt.yaml` is a locally preserved user file deliberately
  ignored by `.gitignore` — do not add it to Git.

## Generated artifacts

- `build/`, `dist/`, `*.egg-info/`, `__pycache__/`, `.pytest_cache/`,
  `notebooks/.ipynb_checkpoints/`, `.venv/` are ignored by `.gitignore`.
- Scientific figures under `docs/assets/` and `experiments/figures/` may be
  tracked. Do not indiscriminately ignore all PNG/SVG/PDF/JSON/CSV.

## ROS 2

- ROS 2 integration lives in `ros2_ws/` (separate nested repository
  `src/jiminy_ros` in the workspace; external ownership — do not reorganize
  without understanding dependency relationships).
- `popf` (`src/popf`) is an external planner solver — do not touch.

## What not to do

- Do not `git commit`, `git tag`, `git push`, `git reset --hard`, `git clean`,
  or rewrite Git history without explicit user authorization.
- Do not start Phase VII-B.
- Do not bump the package version solely because files moved.
- Do not change reasoning behaviour.
- Do not vendor external plugins; do not track credentials, conversation
  histories, session caches, or downloaded plugin installations.

## Validation command

```
.venv/bin/python -m pytest tests/ -q
```
