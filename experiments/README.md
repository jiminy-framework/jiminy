# JIMINY Phase VI Experiments

This directory contains the reproducible experimental pipeline for the Phase VI
scientific evaluation.  It is independent of the production reasoning engines
where ground truth is required: scenario generators emit plain YAML, and
reference results come from from-scratch reference implementations in
`tests/reference_semantics.py` and `tests/reference_causation.py`.

## Layout

```text
experiments/
├── protocols/          frozen protocol and experimental task matrix
├── configurations/     experiment configuration files
├── scenarios/          generated benchmark scenarios and manifest
├── generators/         independent scenario generators
├── reference_results/  independent reference validation
├── scripts/            execution, aggregation, figure and table scripts
├── raw_results/        raw JSON and CSV, one row per run
├── processed_results/  aggregated CSV summaries
├── figures/            SVG and PDF figures
├── tables/             publication-ready LaTeX tables
├── reports/            scenario reports for the persisted Phase V scenarios
└── reproducibility/    environment, fingerprints, build and install notes
```

## Reproduction commands

Run from the repository root with the project virtual environment:

```bash
# 1. Generate the parameterised benchmark (seed is recorded)
.venv/bin/python experiments/generators/scenario_families.py \
    --output-dir experiments/scenarios --seed 20261213

# 2. Independent reference validation
.venv/bin/python experiments/scripts/reference_validation.py

# 3. Full C0-C5 ablation (deterministic outputs; one run per scenario)
.venv/bin/python experiments/scripts/run_ablation.py --repeat 1

# 4. Timing repetition subset (three repetitions on the ten base scenarios)
.venv/bin/python experiments/scripts/run_ablation.py \
    --scenario-dir experiments/scenarios/base --configs C0 C2 C5 \
    --repeat 3 --output-dir experiments/raw_results/timing

# 5. Robustness, scalability, certificates, explainability and decisions
.venv/bin/python experiments/scripts/run_robustness.py
.venv/bin/python experiments/scripts/run_scalability.py --timeout 30
.venv/bin/python experiments/scripts/run_certificate_eval.py
.venv/bin/python experiments/scripts/run_explainability.py
.venv/bin/python experiments/scripts/run_decision_eval.py

# 6. Aggregate and render artifacts
.venv/bin/python experiments/scripts/aggregate_results.py
.venv/bin/python experiments/scripts/make_figures.py
.venv/bin/python experiments/scripts/make_tables.py
.venv/bin/python experiments/scripts/collect_failures.py

# 7. Environment metadata
.venv/bin/python experiments/scripts/capture_environment.py
```

The full ablation takes roughly 18-20 minutes on the reference machine
(12 CPU cores, 31 GiB RAM).  The timing subset takes under a minute.  All
resource limits are explicit; timeouts and failures are retained in the raw
results.

## Package build and clean install

```bash
.venv/bin/python -m pip wheel . --no-deps -w experiments/reproducibility/dist
python3 -m venv /tmp/opencode/jiminy_clean_venv
/tmp/opencode/jiminy_clean_venv/bin/pip install \
    experiments/reproducibility/dist/jiminy_engine-0.1.0-py3-none-any.whl
/tmp/opencode/jiminy_clean_venv/bin/jiminy --help
/tmp/opencode/jiminy_clean_venv/bin/jiminy validate scenarios/phase_v/obstacle_avoidance.yaml
```

The wheel declares `pyyaml` as its only runtime dependency.  Visualization
backends and solvers remain optional and degrade with explicit errors.

## Expected artifact structure

- `raw_results/ablation_*.json`, `ablation_raw.csv`, `ablation_summary.json`
- `raw_results/timing/` (three-repeat timing subset)
- `raw_results/robustness.json`, `robustness_raw.csv`
- `raw_results/scalability.json`, `scalability_raw.csv`
- `raw_results/certificate_eval.json`, `certificate_eval_raw.csv`
- `raw_results/explainability.json`, `explainability_raw.csv`
- `raw_results/decision_eval.json`, `decision_eval_raw.csv`
- `processed_results/*.csv`
- `figures/fig01..fig13` in SVG and PDF
- `tables/*.tex`
- `reports/phase_v/<scenario_id>/` with result, report, explanations,
  certificates, verification, accountability, counterfactual and twelve graph
  views (DOT, JSON, Mermaid, and SVG/PNG when Graphviz is available)
- `reproducibility/environment.json`, `baseline_manifest.json`,
  `final_manifest.json`

## Hardware and resource requirements

- Python 3.10 or newer (validated on 3.10.12).
- At least 4 GiB of RAM; the reference run used 12 CPU cores and 31 GiB RAM.
- Optional: Graphviz `dot` for SVG/PNG rendering.
- Optional: `python-sat`, `causalgraphicalmodels`, `numpy`, `matplotlib`,
  `graphviz` Python package.

## Known limitations

- The benchmark scenarios are simulated; no real-world robot data is used.
- Explanations are evaluated against scenario-relative criteria, not human
  subjects.  No comprehensibility, trust or usability claim is made.
- Causal results are relative to the structural causal model.
- Completeness is bounded by explicit search limits; some scalability
  measurements fail by design and are recorded as failures.
- The protocol was formalized in Phase VI; it was not externally pre-registered.
  Results are reported as exploratory/confirmatory within this limitation.

See `../JIMINY_EXPERIMENTAL_RESULTS.md`, `../JIMINY_REPRODUCIBILITY_REPORT.md`
and `protocols/experimental_task_matrix.csv` for the result classification and
task status.
