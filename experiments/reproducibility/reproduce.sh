#!/usr/bin/env bash
# Reproduce the JIMINY Phase VI experimental artifacts.
# Run from the repository root: bash experiments/reproducibility/reproduce.sh
set -euo pipefail

PYTHON="${PYTHON:-.venv/bin/python}"
SEED="${SEED:-20261213}"

echo "[1/9] generating benchmark"
"$PYTHON" experiments/generators/scenario_families.py \
    --output-dir experiments/scenarios --seed "$SEED"

echo "[2/9] independent reference validation"
"$PYTHON" experiments/scripts/reference_validation.py

echo "[3/9] full C0-C5 ablation"
"$PYTHON" experiments/scripts/run_ablation.py --repeat 1 --seed "$SEED"

echo "[4/9] timing repetition subset"
"$PYTHON" experiments/scripts/run_ablation.py \
    --scenario-dir experiments/scenarios/base --configs C0 C2 C5 \
    --repeat 3 --seed "$SEED" --output-dir experiments/raw_results/timing

echo "[5/9] robustness"
"$PYTHON" experiments/scripts/run_robustness.py --seed "$SEED"

echo "[6/9] scalability"
"$PYTHON" experiments/scripts/run_scalability.py --timeout 30

echo "[7/9] certificates, explainability, decisions"
"$PYTHON" experiments/scripts/run_certificate_eval.py
"$PYTHON" experiments/scripts/run_explainability.py
"$PYTHON" experiments/scripts/run_decision_eval.py

echo "[8/9] aggregation, figures, tables and failure log"
"$PYTHON" experiments/scripts/aggregate_results.py
"$PYTHON" experiments/scripts/make_figures.py
"$PYTHON" experiments/scripts/make_tables.py
"$PYTHON" experiments/scripts/collect_failures.py

echo "[9/9] environment metadata"
"$PYTHON" experiments/scripts/capture_environment.py

echo "Done. See experiments/README.md for the artifact structure."
