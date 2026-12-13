# JIMINY Release Manifest

- Release: `v0.2.0-phase-v`
- Base commit: `c746c76a6d7e06850789e692f174588ee3dc2dc4`
- Release commit: `recorded in annotated tag v0.2.0-phase-v`
- Hash algorithm: sha256-tree (sorted relative path + NUL + file sha256 digest)

## Executed code hash

`8f137a8dc1d8513f89d0e36612aa65e71ac5c2ba52155c547034077f9d058585`

This hash covers the package, CLI, TUI, tests, scenario inputs and packaging files that were exercised by the test suite. It is the hash of the code actually executed, not merely the base commit.

## Source tree hash

`35b19428fbcb68a1d56e595608605f618e363b784b52ac9e719291148ad5416d`

This hash additionally covers the repository scripts.

## Verification

- Command: `.venv/bin/python -m pytest -q`
- Result: 496 passed, 0 skipped
- Executed files: 169
- Source files: 175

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
- git_revision: `c746c76a6d7e06850789e692f174588ee3dc2dc4`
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
