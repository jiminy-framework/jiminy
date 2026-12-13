# Reproducibility Package

## Installation

The package declares `pyyaml` as its only runtime dependency.  Optional extras:

```bash
pip install jiminy-engine            # core
pip install "jiminy-engine[visualization]"  # graphviz, matplotlib
pip install "jiminy-engine[solvers]"        # python-sat
pip install "jiminy-engine[external]"       # causalgraphicalmodels, numpy
pip install "jiminy-engine[all]"            # everything
```

## Build

```bash
.venv/bin/python -m pip wheel . --no-deps -w experiments/reproducibility/dist
```

The built wheel in this directory is `jiminy_engine-0.1.0-py3-none-any.whl`.

## Clean install and CLI smoke test

```bash
python3 -m venv /tmp/opencode/jiminy_clean_venv
/tmp/opencode/jiminy_clean_venv/bin/pip install \
    experiments/reproducibility/dist/jiminy_engine-0.1.0-py3-none-any.whl
/tmp/opencode/jiminy_clean_venv/bin/jiminy --help
/tmp/opencode/jiminy_clean_venv/bin/jiminy validate scenarios/phase_v/obstacle_avoidance.yaml
/tmp/opencode/jiminy_clean_venv/bin/jiminy run scenarios/phase_v/obstacle_avoidance.yaml
```

Observed result: import and CLI work with only `pyyaml`; the core engine no
longer imports `matplotlib` (a packaging defect found and fixed in Phase VI).

## Experiment execution

```bash
bash experiments/reproducibility/reproduce.sh
```

The script regenerates the benchmark, reference validation, ablation, timing
subset, robustness, scalability, certificate, explainability, decision,
aggregation, figure and table artifacts.  The full ablation takes roughly
18-20 minutes on the reference machine.

## Environment capture

`environment.json` records Python version, platform, hardware, Git revision,
working-tree status, package versions, optional backend availability and the
Graphviz version.  `baseline_manifest.json` and `final_manifest.json` record
executed-code and source-tree SHA-256 hashes.

## Expected artifact structure

See `../README.md`.  All figures and tables are generated from raw JSON/CSV by
the aggregation scripts; they are not manually edited.

## Hardware and resource requirements

- Python 3.10+ (validated 3.10.12).
- 4 GiB RAM minimum; reference run used 12 cores / 31 GiB.
- Optional Graphviz `dot` for SVG/PNG.

## Known limitations

- Simulated scenarios only; no real robot data.
- No human-subject evaluation.
- Deterministic outcomes; timing repetitions only on a base subset.
- Optional dependencies remain optional; absence produces explicit errors.
- The protocol was formalized in Phase VI and was not externally pre-registered.
