# JIMINY Phase VI Reproducibility Report

> This report records the environment, source/executed-code fingerprints,
> package build and clean-install evidence, experiment commands and the
> reproducibility limits.  It does not claim remote CI success.

## 1. Environment

Recorded in `experiments/reproducibility/environment.json`.

| Field | Value |
|---|---|
| Git revision | `3f6a759ad59c85a7a76e25b08087ec1970bab09e` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Python | 3.10.12 |
| Operating system | Linux 6.8.0-149-generic, Ubuntu 22.04 |
| Machine | x86_64, 12 CPU cores, 31 GiB RAM |
| pytest | 9.0.2 |
| Package | `jiminy-engine` 0.1.0 |
| Runtime dependency | `pyyaml` |
| Optional backends available | `python-sat` 1.9.dev27, `causalgraphicalmodels` 0.0.4 (with Python 3.10 shim), `numpy` 2.2.6, `graphviz` 0.21, `matplotlib` 3.10.8, Graphviz `dot` 2.43.0 |
| Test suite | **508 passed, 0 skipped** |

## 2. Fingerprints

| Fingerprint | Value | Scope |
|---|---|---|
| Executed-code SHA-256 | `ddb3048db2e6202940ad6d3e5da4ddbcea4c61dc206969a671ef25fca9b4a7c8` | 170 files: package, CLI, TUI, tests, scenario inputs, packaging |
| Source-tree SHA-256 | `c4fcf9d61fccab3caa6e20d9291c5edd1a129ae781a87c8ba04e7abcb0b1a9a5` | 176 files: executed code plus repository scripts |
| Artifact-tree SHA-256 | `e211f823e39faa7180fd11d52a9a9756993b6600f6774e681dd4c3676e69a43d` | 925 files under `experiments/` |

The executed-code and source-tree hashes are reproducible with
`scripts/release_code_hash.py`; the Phase VI manifest is
`experiments/reproducibility/final_manifest.json`.  The artifact fingerprint is
`experiments/reproducibility/artifacts_fingerprint.json`.

## 3. Package build and clean install

Build:

```bash
.venv/bin/python -m pip wheel . --no-deps -w experiments/reproducibility/dist
```

Result: `jiminy_engine-0.1.0-py3-none-any.whl` built successfully.

Clean environment (true isolation: `PYTHONPATH` and `PYTHONHOME` unset):

```bash
env -u PYTHONPATH -u PYTHONHOME python3 -m venv /tmp/opencode/jiminy_clean_venv
env -u PYTHONPATH -u PYTHONHOME /tmp/opencode/jiminy_clean_venv/bin/pip install \
    experiments/reproducibility/dist/jiminy_engine-0.1.0-py3-none-any.whl
```

Installed packages in the clean environment: `jiminy-engine`, `pip`, `PyYAML`,
`setuptools` only.

Verified:

- `import jiminy` succeeds;
- `jiminy --help` lists all commands;
- `jiminy validate scenarios/phase_v/obstacle_avoidance.yaml` reports VALID;
- `jiminy run scenarios/phase_v/obstacle_avoidance.yaml` selects `stop`;
- `jiminy explain ...` produces all eight explanation kinds and propagates
  verification statuses.

**Defect found and fixed:** the core engine previously imported `matplotlib`
although the wheel declares only `pyyaml`.  The unused import was removed, so a
minimal install works.  Regression test:
`test_core_engine_does_not_import_optional_matplotlib`.

## 4. Optional-dependency behaviour

- DOT, JSON and Mermaid rendering work with only the core install.
- SVG/PNG require the Graphviz `dot` binary.  With `PATH` excluding `dot`,
  `jiminy visualize --format svg` exits with code 3 and a clear
  `BackendUnavailable` message; `--format json` still works.
- The Python `graphviz` package is not required by the unified engine.
- `python-sat` is optional; native/reference ASPIC+ backends work without it.
- `causalgraphicalmodels` is optional and needs the documented Python 3.10
  `collections` shim.

## 5. Experiment execution

Frozen protocol: `experiments/protocols/phase_vi_protocol.md`.
Configuration: `experiments/configurations/experiment_config.json`.
One-command reproduction: `bash experiments/reproducibility/reproduce.sh`.

| Stage | Command | Observed result |
|---|---|---|
| Scenario generation | `scenario_families.py --seed 20261213` | 150 scenarios |
| Reference validation | `reference_validation.py` | 3584/3584 semantics, 12/12 causation, 10/10 expectations |
| Full ablation | `run_ablation.py --repeat 1` | 540 runs, 0 errors |
| Timing subset | `run_ablation.py --repeat 3 ...` | 90 runs, 0 errors |
| Robustness | `run_robustness.py` | 110 records, failures retained |
| Scalability | `run_scalability.py --timeout 30` | 36 measurements, 34 ok, 2 explicit failures, 0 timeouts |
| Certificates | `run_certificate_eval.py` | 149 certificates, all verified, all tampering detected |
| Explainability | `run_explainability.py` | 10 scenarios, fidelity 1.0, verification 1.0 |
| Decisions | `run_decision_eval.py` | 80 runs |
| Reports | `generate_all_scenario_reports` | 10 scenarios × 12 views |
| Aggregation/figures/tables | `aggregate_results.py`, `make_figures.py`, `make_tables.py` | 10 CSV summaries, 13 figures (SVG/PDF), 7 LaTeX tables |

All raw results are preserved under `experiments/raw_results/`; no result was
removed because it was inconvenient.

## 6. Expected artifact structure

See `experiments/README.md`.  The structure matches the Phase VI requirement:
protocols, configurations, scenarios, generators, reference results, scripts,
raw results, processed results, figures, tables, reports and reproducibility.

## 7. Hardware and resource requirements

- Python 3.10+ (validated 3.10.12).
- At least 4 GiB RAM; the reference run used 12 cores and 31 GiB.
- ~20 minutes for the full ablation on the reference machine; under a minute
  for the timing subset.
- Optional Graphviz for SVG/PNG.

## 8. Known limitations

- The benchmark is simulated; no real-world robot data or human-subject data.
- The protocol was formalized in Phase VI and was not externally pre-registered.
- Deterministic outcomes were run once per scenario; timing repetitions cover a
  base subset only.
- Scalability measurements are single-machine; two explicit failures are
  retained.
- Optional dependencies remain optional; their absence produces explicit errors.
- Remote CI success was not observed and is not claimed.
- No commit, tag, release or push was performed.
