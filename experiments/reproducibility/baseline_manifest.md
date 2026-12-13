# JIMINY Release Manifest

- Release: `v0.3.0-phase-vi`
- Base commit: `3f6a759ad59c85a7a76e25b08087ec1970bab09e`
- Release commit: `recorded in the annotated release tag`
- Hash algorithm: sha256-tree (sorted relative path + NUL + file sha256 digest)

## Executed code hash

`975c85a60b7ab6b0afc1a401e8f5626fa9677720191c9cc87b319a35d593a6dd`

This hash covers the package, CLI, TUI, tests, scenario inputs and packaging files that were exercised by the test suite. It is the hash of the code actually executed, not merely the base commit.

## Source tree hash

`45923a2308bc6a8a627ab78ea9951dbe71f27e6f6bf38c73db40118360f94c77`

This hash additionally covers the repository scripts.

## Verification

- Command: `.venv/bin/python -m pytest -q`
- Result: 504 passed, 0 skipped
- Executed files: 170
- Source files: 176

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
- git_revision: `3f6a759ad59c85a7a76e25b08087ec1970bab09e`
- packages:
  - causalgraphicalmodels: `0.0.4`
  - graphviz: `0.21`
  - jiminy-engine: `0.1.0`
  - matplotlib: `3.10.8`
  - numpy: `2.2.6`
  - pytest: `9.0.2`
  - python-sat: `1.9.dev27`
  - pyyaml: `6.0.3`

Per-file SHA-256 digests are recorded in `docs/JIMINY_RELEASE_MANIFEST.json`.
