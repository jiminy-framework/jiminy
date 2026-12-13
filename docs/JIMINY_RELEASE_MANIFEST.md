# JIMINY Release Manifest

- Release: `v0.3.1-rc.1`
- Base commit: `3608d992921d4575cbe049c514afafdecba63237`
- Release commit: `3608d992921d4575cbe049c514afafdecba63237`
- Hash algorithm: sha256-tree (sorted relative path + NUL + file sha256 digest)

## Executed code hash

`5cfe2c44602755a82dba7acd12fec8153f6897ed4a7f452a1ea0aa32b32a3d4c`

This hash covers the package, CLI, TUI, tests, scenario inputs and packaging files that were exercised by the test suite. It is the hash of the code actually executed, not merely the base commit.

## Source tree hash

`99edf6946547bdff007184d36111416de53c544ad5eddc227f2214a8b40bca82`

This hash additionally covers the repository scripts.

## Verification

- Command: `.venv/bin/python -m pytest -q`
- Result: 551 passed, 0 skipped
- Executed files: 185
- Source files: 191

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
- git_revision: `3608d992921d4575cbe049c514afafdecba63237`
- packages:
  - causalgraphicalmodels: `0.0.4`
  - graphviz: `0.21`
  - jiminy-engine: `0.3.0`
  - matplotlib: `3.10.8`
  - numpy: `2.2.6`
  - pytest: `9.0.2`
  - python-sat: `1.9.dev27`
  - pyyaml: `6.0.3`

Per-file SHA-256 digests are recorded in `docs/JIMINY_RELEASE_MANIFEST.json`.
