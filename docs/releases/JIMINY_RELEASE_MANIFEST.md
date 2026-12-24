# JIMINY Release Manifest

- Release: `v0.4.0`
- Base commit: `f20296b1b68968150d3ddd443ddc4a404aaa99ba`
- Release commit: `f20296b1b68968150d3ddd443ddc4a404aaa99ba`
- Hash algorithm: sha256-tree (sorted relative path + NUL + file sha256 digest)

## Executed code hash

`3876a5ec4e20704e6bb6f754f434b6a23094e57dd486bb73bd251761a13203b6`

This hash covers the package, CLI, TUI, tests, scenario inputs and packaging files that were exercised by the test suite. It is the hash of the code actually executed, not merely the base commit.

## Source tree hash

`b0e682a1feeea5f1e3808fedd29afe31b6df38a9a2f3ab624e0d42013cd90489`

This hash additionally covers the repository scripts.

## Verification

- Command: `.venv/bin/python -m pytest -q`
- Result: 673 passed, 0 skipped
- Executed files: 216
- Source files: 224

## Scope

- included: `jiminy/**/*.py`
- included: `cli/**/*.py`
- included: `tui/**/*.py`
- included: `tests/**/*.py`
- included: `scenarios/**/*.yaml`
- included: `scenarios/**/*.json`
- included: `pyproject.toml`
- included: `requirements.txt`
- source-only: `scripts/**/*.py`
- excluded user file: `Example.md`
- excluded user file: `notebooks/Example.py`
- excluded user file: `scenarios/jair_alt.yaml`
- excluded generated: `.venv/`
- excluded generated: `__pycache__/`
- excluded generated: `*.png`
- excluded generated: `*.svg`
- excluded generated: `*.dot`
- excluded generated: `*.egg-info/`
- excluded generated: `reports/`
- excluded generated: `experiments/`

## Environment

- python: `3.10.12 (main, Dec  2 2026, 15:13:05) [GCC 11.4.0]`
- platform: `Linux-6.8.0-149-generic-x86_64-with-glibc2.35`
- machine: `x86_64`
- git_revision: `f20296b1b68968150d3ddd443ddc4a404aaa99ba`
- packages:
  - causalgraphicalmodels: `0.0.4`
  - graphviz: `0.21`
  - jiminy-engine: `0.4.0`
  - matplotlib: `3.10.8`
  - numpy: `2.2.6`
  - pytest: `9.0.2`
  - python-sat: `1.9.dev27`
  - pyyaml: `6.0.3`

Per-file SHA-256 digests are recorded in `docs/releases/JIMINY_RELEASE_MANIFEST.json`.
