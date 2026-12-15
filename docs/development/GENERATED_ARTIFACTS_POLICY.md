# Generated Artifacts Policy — JIMINY

Policy for identifying, classifying, tracking, and cleaning generated files and
build artifacts in the JIMINY repository.

## Classification

Generated artifacts are classified as follows:

| Class | Examples | Disposition |
|-------|----------|-------------|
| Build artifacts | `build/`, `dist/`, `*.egg-info/`, `*.whl`, `*.tar.gz`, `*.zip` | Ignored; regenerable; never tracked |
| Python caches | `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/` | Ignored; never tracked |
| Notebook checkpoints | `notebooks/.ipynb_checkpoints/`, `*.ipynb-checkpoint.ipynb` | Ignored; never tracked |
| Virtual environments | `.venv/`, `venv/` | Ignored; never tracked |
| ROS 2 build artifacts | `build/`, `install/`, `log/` (colcon workspaces) | Ignored; outside JIMINY repo |
| Agent caches | `.superpowers/`, `.opencode/cache/`, `.opencode/logs/`, `.opencode/sessions/` | Ignored; never tracked |
| OS/IDE state | `.DS_Store`, `Thumbs.db`, `.idea/`, `.vscode/` | Ignored; never tracked |
| Graphviz outputs | `*.png`, `*.svg`, `*.dot` | Ignored by default, but **documentation assets under `docs/assets/` and scientific figures under `experiments/**` are preserved and may be tracked** |
| Notebook generated assets | `notebooks/assets/generated/` | Ignored; selected showcase assets may be exempted explicitly |

## Do not indiscriminately ignore

Do not add blanket ignores for all PNG, SVG, PDF, JSON, or CSV files. Scientific
figures, reference outputs, and experimental evidence may be intentionally
tracked under `docs/assets/` and `experiments/`.

## Destructive cleanup

No destructive cleanup is performed during this reorganization. A proposed
cleanup inventory is produced for user review before any generated artifact is
removed.

## .gitignore

Generated-artifact rules live in the root `.gitignore`, which is kept up to date
with the repository structure. Exceptions (`!docs/**/*.png`, `!experiments/**/*`)
ensure scientific and documentation figures are not hidden.
