# JIMINY Phase VI-C and Phase VI-C.1 notebooks

This directory is the executable documentation and demonstration layer for
JIMINY.  The notebooks use the public Python API, execute from a fresh kernel,
and show normative reasoning, structured argumentation, causal reasoning,
decision-making, runtime accountability, explainability, verification and
visualization as separate but composable capabilities.

The scientific contribution map is in
[`../docs/JIMINY_CONTRIBUTION_MATRIX.md`](../docs/JIMINY_CONTRIBUTION_MATRIX.md).
The Phase VI-C report is in
[`../JIMINY_PHASE_VIC_REPORT.md`](../JIMINY_PHASE_VIC_REPORT.md).  The Phase
VI-C.1 scenario gallery is documented in
[`../JIMINY_PHASE_VIC1_REPORT.md`](../JIMINY_PHASE_VIC1_REPORT.md) and
[`12_scenario_gallery/README.md`](12_scenario_gallery/README.md).

## Layout

| Directory | Purpose | Notebooks |
|---|---|---|
| `00_getting_started` | Installation, first run, framework overview | 2 |
| `01_normative_reasoning` | JIMINY semantics, stakeholder authority and priorities | 2 |
| `02_structured_argumentation` | ASPIC+ fundamentals and JIMINY mapping | 2 |
| `03_causal_reasoning` | SCM prediction, interventions, counterfactuals, actual causes | 2 |
| `04_integrated_reasoning` | Integration, separation of concerns, non-substitutability | 1 |
| `05_decision_making` | Criteria, Pareto, policies, argumentation-informed decisions | 2 |
| `06_runtime_reasoning` | Dynamic context, monitoring, budgets and degradation | 2 |
| `07_runtime_accountability` | Decision episodes, provenance, audit, replay | 1 |
| `08_explainability` | Why/why-not explanations and independent verification | 2 |
| `09_visualization` | Unified visualization gallery | 1 |
| `10_case_studies` | Mobile robot, multi-robot security, handover, sensor failure, flagship | 5 |
| `11_scientific_evaluation` | Ablation/policy comparison, runtime measurements and integrated engineering evaluation | 3 |
| `12_scenario_gallery` | Original-source scenario demonstrations, extensions and comparison | 16 |
| `13_authority_exercises` | Authority, meta-priority, context and decision variations | 19 |
| `common` | Shared presentation and reproducibility helpers | — |
| `scenarios` | Reusable notebook scenarios | — |
| `assets` | Generated and selected visualization assets | — |
| `legacy` | Preserved pre-Phase VI-C notebooks | 9 |

Every Phase VI-C notebook has the same 20-heading structure: title,
motivation and problem definition, learning objectives, prerequisites,
scenario and assumptions, knowledge representation, step-by-step reasoning,
intermediate results, final results, visualization, validation through
assertions, limitations, negative results, reproduction instructions, relation
to the framework, exercises, expected outputs, further reading, references and
summary.

Every Phase VI-C.1 notebook follows the mandatory 22-section structure: title
and scenario description, motivation, problem definition, learning objectives,
original YAML source, assumptions, stakeholder identification, facts/context,
normative knowledge, contrariness/priorities, initial execution, intermediate
results, final conclusions, decision evaluation (where supported),
explainability, visualization, context variation, comparison, validation
assertions, discussion, limitations and conclusions.

## Quick start

From the repository root:

```bash
source .venv/bin/activate
pip install -e ".[test,notebooks]"
jupyter lab
```

Open a notebook and run all cells.  Notebooks find the repository root from
`pyproject.toml`, so they can be launched from JupyterLab, VS Code or the
command line.

To validate notebooks without saving outputs:

```bash
python scripts/validate_notebooks.py --category smoke
python scripts/validate_notebooks.py --category standard
python scripts/validate_notebooks.py --category long
python scripts/validate_notebooks.py --category scenario_gallery
python scripts/validate_notebooks.py --category authority_exercises
python scripts/validate_notebooks.py --category all
```

The categories are execution tiers, not difficulty levels.  The smoke tier is
a fast subset; the standard tier covers the main learning path; the long tier
contains the scientific-evaluation notebooks; the scenario-gallery tier covers
the sixteen Phase VI-C.1 notebooks; the authority-exercises tier covers the
nineteen Phase VI-C.1 authority exercise notebooks.

## Learning paths

### 15-minute guided tour

1. `00_getting_started/01_hello_jiminy.ipynb` — install check and first result.
2. `09_visualization/01_unified_visualization_gallery.ipynb` — visual grammar.
3. `10_case_studies/05_autonomous_robot_accountability.ipynb`, sections 7–10 —
   the flagship accountability narrative.

### Full framework path

`00` → `01` → `02` → `03` → `04` → `05` → `06` → `07` → `08` → `09` → `10` →
`11` → `12_scenario_gallery` (comparison, primary scenarios, extensions).

### Role-oriented paths

- **Researcher / evaluator:** `00`, `01`, `02`, `03`, `11`.
- **Robot integrator:** `00`, `04`, `05`, `06`, `07`, `10`.
- **Auditor / explainability engineer:** `03`, `07`, `08`, `10/05`.
- **Visualization user:** `00/02`, `09`, then the relevant case study.
- **Scenario reader:** `12_scenario_gallery/15_scenario_comparison.ipynb`, then
  C01–C11 and the relevant extension.

## Reproducibility

- All notebooks use seed `0` unless stated otherwise.
- Scenario files and notebook metadata are versioned with the repository.
- Generated figures are written under `notebooks/assets/generated/` and are
  ignored by Git by default.
- The validation harness executes each notebook in its own directory with a new
  kernel and reports duration, errors and asset counts.
- Historical evaluation artifacts are preserved under `experiments/` and are
  not overwritten by notebooks.

See [`../JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](../JIMINY_NOTEBOOK_VALIDATION_REPORT.md)
and [`../JIMINY_SCENARIO_VALIDATION_REPORT.md`](../JIMINY_SCENARIO_VALIDATION_REPORT.md)
for the current validation evidence and environment.

## Shared utilities and scenarios

`common/jiminy_notebook.py` contains presentation and reproducibility helpers
only; it does not implement reasoning.  `common/build_notebooks.py` is the
source generator for the Phase VI-C notebooks.
`12_scenario_gallery/gallery_common.py` and
`12_scenario_gallery/build_gallery.py` are the loading/presentation helpers and
generator for the Phase VI-C.1 gallery; they contain no reasoning algorithm.
`scenarios/multirobot_security.py` is a deterministic simulated scenario used by
the integrated, runtime, accountability, case-study and flagship notebooks.
`12_scenario_gallery/scenarios/` contains the three documented derived
schema-v1 scenarios used by C10, C11, E01 and E04.

The multi-robot scenario is simulated and is **not** a ROS 2 node.  It reuses
the vocabulary of the original TurtleBot3 examples without requiring ROS 2.

## Legacy notebooks

The nine pre-Phase VI-C notebooks are preserved under `legacy/` for historical
reproduction.  They were moved from the flat `notebooks/` layout and their
relative paths were updated.  They are not maintained as the primary learning
path; use the new notebooks instead.  See `legacy/README.md`.

## Limitations

The notebooks demonstrate framework behaviour on deterministic simulated
scenarios.  They do not claim real-world robot validation, population-level
statistical significance, hard real-time guarantees, legal/clinical/safety
validity, probabilistic uncertainty handling, or a complete implementation of
every theoretical feature.  Limitations are stated in each notebook and in the
Phase VI-C and Phase VI-C.1 reports.
