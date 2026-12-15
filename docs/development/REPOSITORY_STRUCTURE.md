# Repository Structure — JIMINY

This document describes the repository structure after the structural
consolidation (reorganization phase). It records the target layout, the
deviations from the proposed target architecture, and the rationale for each.

## Root directory (kept minimal)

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
.github/       # CI/CD
.opencode/     # OpenCode configuration (if required)
```

## Top-level directories

| Directory | Purpose |
|-----------|---------|
| `jiminy/` | Production Python package. Subpackages: `aspic`, `causal`, `decision`, `evaluation`, `explanation`, `reasoning`, `scenario`, `visualization`. Package layout is unchanged (no `src/` relocation). |
| `cli/` | Command-line interface and entry points (`jiminy`, `jiminy-aspic`, `jiminy-causal`). |
| `tui/` | Textual user interface. |
| `tests/` | Automated test suite by subsystem. Baseline: 622 tests, all passing. |
| `scenarios/` | Scenario YAML sources (original and derived). Normative semantics preserved. |
| `notebooks/` | Executable demonstration notebooks (`00_getting_started` … `12_scenario_gallery`) plus `legacy/`. |
| `experiments/` | Research experiments: protocols, configurations, generators, raw/processed/reference results, figures, tables, reports, reproducibility manifests. |
| `scripts/` | Maintenance, validation, benchmark, visualization, release scripts. Experimental scripts live under `experiments/scripts/`. |
| `docker/` | Container definitions (`Dockerfile.core`, `README.md`). |
| `docs/` | Documentation (see `docs/README.md`). |
| `.github/` | GitHub Actions CI/CD workflows. |

## Documentation structure (`docs/`)

```
docs/
├── README.md
├── project/            # Authoritative project governance
├── architecture/       # System architecture
├── theory/             # Formal and scientific foundations
│   ├── normative/
│   ├── aspic/
│   ├── causal/
│   └── integration/
├── capabilities/       # Capability documentation
│   ├── decision/
│   ├── reasoning/
│   ├── accountability/
│   ├── explainability/
│   ├── verification/
│   └── visualization/
├── ros2/               # ROS 2 integration docs
├── user_guide/         # User guide (notebooks, scenarios)
│   ├── notebooks/
│   └── scenarios/
├── research/           # Research positioning and manuscripts
├── audits/             # Independent audit reports
├── releases/           # Release manifests
├── development/        # Development records (baseline, migration map, reports)
├── reports/            # Implementation and experimental reports
│   └── phase_*/        # Historical phase reports
└── assets/             # Documentation figures and images
```

### Authoritative project governance (`docs/project/`)

- `JIMINY_PROJECT_STATUS.md` — one authoritative current project status.
- `JIMINY_MASTER_ROADMAP.md` — one authoritative master roadmap.
- `JIMINY_REQUIREMENTS_MATRIX.csv`
- `JIMINY_CONTRIBUTION_MATRIX.md`

### Historical phase reports (`docs/reports/phase_*/`)

- `phase_v/`, `phase_vi/`, `phase_vib/`, `phase_vic/`, `phase_vic1/`, `phase_ivb/`
- Created only where supported by actual historical documents.

### Independent audits (`docs/audits/`)

- `ASPIC_PLUS_INDEPENDENT_AUDIT.md`
- `CAUSAL_REASONING_INDEPENDENT_AUDIT.md`
- `JIMINY_DECISION_AUDIT.md`
- `JIMINY_EXPERIMENTAL_METHOD_AUDIT.md`

## Deviations from the target architecture

The target architecture proposed in the reorganization plan is adapted to the
actual repository as follows:

1. **No `src/` layout.** The `jiminy/` package remains at the repository root.
   Relocating it would break public imports and entry points; this phase does
   not change the Python package layout.

2. **`ros2_ws/` not created.** The ROS 2 integration (`jiminy_ros`) and the
   planner solver (`popf`) are separate nested git repositories in the
   workspace with external ownership. They are not part of the JIMINY git
   repository and were not reorganized. No `ros2_ws/` directory was created
   inside the JIMINY repo to avoid moving external repositories without
   understanding their dependency relationships.

3. **`.opencode/` not created.** No OpenCode project configuration exists in
   the repository; none was created.

4. **`docker/` contains only `Dockerfile.core`.** No additional Dockerfiles
   were invented for unsupported environments.

5. **Empty directories avoided.** No empty directories were introduced.

6. **Python modules not renamed.** Modules were not renamed for aesthetic
   reasons; reasoning algorithms are unchanged.

## Preserved items

- Public Python APIs and CLI entry points.
- All 622 tests (no tests deleted, no assertions weakened).
- All scenario YAML sources (normative semantics unchanged).
- All principal notebooks (independently executable).
- Historical reports, dates, versions, test results and limitations.
- User-ignored files (e.g. `scenarios/jair_alt.yaml`, `notebooks/Example.py`,
  `Example.md`) remain untracked and preserved.
- Superpowers development plans moved to `docs/development/superpowers/`.
