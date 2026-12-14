# JIMINY notebook catalog

This catalog lists the Phase VI-C notebooks, their intended audience, the
capabilities they demonstrate and their validation status.  All 24 notebooks
are executable, use the public Python API and were verified with a fresh kernel
on 2026-12-14.  The detailed evidence is in
[`JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](JIMINY_NOTEBOOK_VALIDATION_REPORT.md).

## Catalog

| ID | Notebook | Directory | Difficulty | Est. time | Prerequisites | Capabilities | Scenario | Main visualizations | Status | Limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| 00/01 | Hello JIMINY | `00_getting_started` | beginner | 10 min | none | setup, decision, visualization | deterministic toy | decision justification | VERIFIED | simulated |
| 00/02 | Framework overview | `00_getting_started` | beginner | 15 min | 00/01 | capability map, separation of concerns | toy | causal graph | VERIFIED | overview only |
| 01/01 | JAIR normative reasoning | `01_normative_reasoning` | intermediate | 25 min | 00/02 | norms, activation, violation, priorities | JAIR example | norm graph | VERIFIED | JIMINY semantics, not deontic logic |
| 01/02 | Stakeholder priority and authority | `01_normative_reasoning` | intermediate | 25 min | 01/01 | authority, effective priority, `p=0` pitfall | JAIR authority | stakeholder preference graph | VERIFIED | authority is input, not moral truth |
| 02/01 | ASPIC+ fundamentals | `02_structured_argumentation` | intermediate | 25 min | 00/02 | arguments, attacks, defeats, grounded/preferred | abstract theory | argument graph | VERIFIED | preferred enumeration can be exponential |
| 02/02 | JIMINY–ASPIC+ mapping | `02_structured_argumentation` | intermediate | 30 min | 02/01, 01/01 | norm-to-ASPIC mapping, causal claims, grounded acceptance | JAIR + causal | argument graph | VERIFIED | merged theory uses grounded semantics |
| 03/01 | Observation and intervention | `03_causal_reasoning` | intermediate | 25 min | 00/02 | SCM, observation vs `do`, prediction | deterministic SCM | causal graph | VERIFIED | finite deterministic acyclic model |
| 03/02 | Counterfactuals and actual causation | `03_causal_reasoning` | advanced | 30 min | 03/01 | abduction, counterfactual, actual causes, responsibility | deterministic SCM | counterfactual comparison, cause graph | VERIFIED | model-relative, bounded search |
| 04/01 | Integrated reasoning | `04_integrated_reasoning` | advanced | 35 min | 01/02, 02/02, 03/02 | end-to-end composition, non-substitutability | multirobot | integrated graph | VERIFIED | grounded acceptance for merged theory |
| 05/01 | Decision policies | `05_decision_making` | intermediate | 25 min | 04/01 | criteria, Pareto, abstention, policy comparison | phase-v scenarios | decision justification | VERIFIED | policies are engineering orderings |
| 05/02 | Argumentation and decisions | `05_decision_making` | advanced | 30 min | 05/01, 02/02 | acceptance/defeat vs decision criteria | multirobot | argument and decision graphs | VERIFIED | acceptance is not causation |
| 06/01 | Dynamic context updates | `06_runtime_reasoning` | advanced | 30 min | 04/01 | snapshots, incomplete observations, budgets, fallback | multirobot variants | decision justification | VERIFIED | cooperative budgets, no hard real-time |
| 06/02 | Execution monitoring | `06_runtime_reasoning` | advanced | 30 min | 06/01 | deviation detection, recovery, bounded reasoning | multirobot | monitoring graph | VERIFIED | simulated execution |
| 07/01 | Decision episode accountability | `07_runtime_accountability` | advanced | 30 min | 06/02 | provenance, audit trail, replay | multirobot | provenance graph | VERIFIED | replay is model-relative |
| 08/01 | Explanations: why and why-not | `08_explainability` | intermediate | 25 min | 04/01 | causal, counterfactual, argumentative, normative, decision explanations | multirobot | explanation provenance | VERIFIED | some explanation kinds are partial |
| 08/02 | Explanation verification | `08_explainability` | advanced | 30 min | 08/01 | independent verification, completeness, provenance | multirobot | provenance graph | VERIFIED | bounded completeness |
| 09/01 | Unified visualization gallery | `09_visualization` | beginner | 15 min | 00/02 | unified graph grammar, export | mixed | all major views | VERIFIED | generated assets ignored by Git |
| 10/01 | Mobile robot navigation | `10_case_studies` | intermediate | 25 min | 01/01, 03/02, 05/01 | obstacle avoidance, norms, counterfactuals, decision | phase-v obstacle | causal and decision graphs | VERIFIED | simulated |
| 10/02 | Multi-robot coordination and security | `10_case_studies` | advanced | 35 min | 01/02, 02/02, 05/02 | trust, safety/security/manufacturer constraints, argumentation | multirobot | argument, stakeholder, decision graphs | VERIFIED | simulated, not ROS 2 |
| 10/03 | Human–robot handover | `10_case_studies` | intermediate | 25 min | 01/02, 05/01 | conflicting stakeholder preferences, justification | phase-v handover | stakeholder and decision graphs | VERIFIED | simulated |
| 10/04 | Sensor failure and incomplete information | `10_case_studies` | advanced | 30 min | 03/02, 05/01, 06/02 | `INCONCLUSIVE`, conservative fallback, recovery | multirobot sensor failure | decision and monitoring graphs | VERIFIED | simulated |
| 10/05 | Autonomous robot accountability (flagship) | `10_case_studies` | advanced | 40 min | 04/01, 06/02, 07/01, 08/02 | full pipeline, override, counterfactual, audit, verification, replay | multirobot | causal, argument, decision, provenance graphs | VERIFIED | simulated; deterministic |
| 11/01 | Ablation and policy comparison | `11_scientific_evaluation` | advanced | 35 min | 05/01, 10/01 | C0/C3/C4/C5 ablation, policy comparison, historical preservation | phase-v + historical artifacts | policy comparison bar chart | VERIFIED | ten-scenario reproducibility check, not population estimate |
| 11/02 | Runtime performance | `11_scientific_evaluation` | advanced | 35 min | 06/01, 06/02 | fast/deep latency, historical comparison, non-guarantees | phase-v scenarios | runtime comparison bar chart | VERIFIED | single machine, descriptive, not hard real-time |

## Learning paths

### 15-minute guided tour

1. `00_getting_started/01_hello_jiminy.ipynb` — first executable result.
2. `09_visualization/01_unified_visualization_gallery.ipynb` — visual grammar.
3. `10_case_studies/05_autonomous_robot_accountability.ipynb`, sections 7–10 —
   flagship decision/override/accountability narrative.

### Full path

`00` → `01` → `02` → `03` → `04` → `05` → `06` → `07` → `08` → `09` → `10` →
`11`.

### Role-oriented paths

- **Researcher / evaluator:** `00`, `01`, `02`, `03`, `11`.
- **Robot integrator:** `00`, `04`, `05`, `06`, `07`, `10`.
- **Auditor / explainability engineer:** `03`, `07`, `08`, `10/05`.
- **Visualization user:** `00/02`, `09`, then the relevant case study.

## Validation categories

- **Smoke:** `00`, `01`, `02`, `03`, `05`, `09`.
- **Standard:** `00`–`10`.
- **Long:** `11`.

The categories are execution tiers, not difficulty levels.  Run:

```bash
python scripts/validate_notebooks.py --category smoke
python scripts/validate_notebooks.py --category standard
python scripts/validate_notebooks.py --category long
python scripts/validate_notebooks.py --category all
```

## Notes

- Every notebook follows the 20-heading template described in
  `notebooks/README.md`.
- Notebook metadata records category, difficulty, estimated minutes,
  prerequisites, phase and seed.
- Generated assets are reproducible and ignored by Git by default.
- Historical notebooks are preserved under `notebooks/legacy/`.
