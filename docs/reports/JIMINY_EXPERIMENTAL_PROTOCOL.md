# JIMINY Experimental Protocol

> Phase VI update. This document specifies the frozen protocol used for the
> Phase VI evaluation. It does **not** report fabricated results, human-subject
> data or scientific-novelty claims. The full protocol and task matrix are in
> `experiments/protocols/phase_vi_protocol.md` and
> `experiments/protocols/experimental_task_matrix.csv`.

## 1. Objective

Compare the reasoning configurations on a reproducible scenario set and record
raw results in machine-readable form, with all assumptions, configurations,
seeds and resource limits logged. Distinguish unavailable functionality from
incorrect functionality; do not assign arbitrary zero scores to capabilities a
configuration does not enable.

## 2. Configurations (ablation)

| ID | Configuration | Stages |
|---|---|---|
| C0 | Original JIMINY only | normative |
| C1 | ASPIC+ only | aspic |
| C2 | Causal reasoning only | causal |
| C3 | Normative + argumentative integration | normative + aspic |
| C4 | Normative + causal integration | normative + causal |
| C5 | Full integrated framework | normative + aspic + causal + decision |

**Documented information difference.** C0 evaluates norms over raw exogenous
observations; C4/C5 evaluate norms over the causal world, which includes derived
variables. This is an intentional information-regime difference, not leakage
from the decision stage. Capabilities absent from a configuration are recorded
as `not_applicable`.

## 3. Metrics

| Metric | Definition |
|---|---|
| Norm compliance | fraction of applicable regulative norms satisfied |
| Decision correctness | agreement with manually justified base expectations (decision-stage configurations only) |
| Decision consistency / stability | agreement of selected action across policies, risk values and preference variants |
| Norm violations | number of violated norms for the selected action |
| Normatively acceptable | selected action with zero violations |
| Causally effective | selected outcome improves over the no-action outcome |
| Argumentatively justified | selected action fact is skeptically accepted in the merged theory |
| Abstention | decision engine abstained |
| Avoidable adverse outcome | selected outcome is adverse while some candidate is not |
| Argument acceptance | skeptical/credulous acceptance of target conclusions |
| Causal correctness (model-relative) | agreement with a from-scratch reference evaluator |
| Counterfactual correctness | agreement with the reference counterfactual computation |
| Explanation availability/coverage | kinds generated / 8; count generated |
| Explanation fidelity | scenario-relative checks against reasoning results |
| Explanation completeness | explicit `COMPLETE`/`PARTIAL`/`UNKNOWN` indicator |
| Explanation verification success | fraction of explanations whose independent verifier passes |
| Certificate generation/verification time and size | measured per certificate kind |
| Tampering detection | fraction of tampered certificates rejected |
| False acceptance / false rejection | tampered certificate accepted / valid certificate rejected |
| Decision replay success | fraction of recorded decisions that replay and match |
| Computational cost | wall-clock time per query |
| Memory consumption | peak traced memory per run |
| Timeout/failure frequency | fraction of queries exceeding a limit or failing explicitly |
| Scalability | cost as a function of norms/rules/arguments/variables/actions |

## 4. Scenario benchmark

The benchmark uses ten parameterised families (obstacle avoidance, human–robot
handover, sensor failure, conflicting stakeholders, emergency stop, conflicting
objectives, multiple causes, norm violation without harm, harm without norm
violation, preventive intervention) and controlled variations over norms,
stakeholders, arguments/density, chain depth, causal variables, actions, missing
observations, contradictory observations, uncertain observations, incorrect
mechanisms, preferences and policy.

Generators are independent of the implementation under evaluation and record
seeds. The benchmark is defined in `experiments/generators/scenario_families.py`
and materialised under `experiments/scenarios/`.

## 5. Ground truth and reference results

- Dung semantics: from-scratch reference evaluator, exhaustive over all directed
  graphs on three nodes for all supported semantics.
- Halpern–Pearl causation: from-scratch reference implementation, original and
  updated definitions.
- Scenario expectations: manually justified decision expectations for the ten
  base families.
- Where independent ground truth is unavailable, results are classified as
  consistency-based or exploratory.

## 6. Procedure

1. Fix the git revision, Python/pytest versions and installed extras.
2. Generate the benchmark with a recorded seed.
3. Run smoke and reference validation.
4. Run pilot experiments; fix resource limits only.
5. Freeze the protocol.
6. Run the full C0–C5 ablation (deterministic outputs, one run per scenario).
7. Run the timing subset (three repetitions on base scenarios).
8. Run robustness, scalability, certificate, explainability and decision
   experiments.
9. Record raw results as JSON/CSV (one row per run); retain failures/timeouts.
10. Aggregate, render figures/tables and validate.

## 7. Reproducibility

- Scenario generators record seeds and parameters.
- `experiments/reproducibility/reproduce.sh` runs the pipeline.
- `experiments/reproducibility/environment.json` records environment and
  optional backends.
- `experiments/reproducibility/final_manifest.json` records executed-code and
  source-tree hashes.
- Record `model.hash()`, theory hash and policy choices with every result where
  applicable.
- Reference implementations: `tests/reference_semantics.py`,
  `tests/reference_causation.py`.

## 8. Assumptions to record

- finite deterministic acyclic causal models;
- JIMINY semantics, not a deontic logic;
- ASPIC+ finite ground propositional variant;
- decision policy and risk values (caller-supplied);
- optional dependencies installed or absent;
- explicit resource limits for causal search and semantics enumeration.

## 9. Non-goals

- No human-subject results (C33 blocked).
- No real-world robot performance claim.
- No scientific-novelty claim without a systematic literature review.
- No fabricated, cherry-picked or silently dropped data.

## 10. Status

Executed in Phase VI. Results are reported in `JIMINY_EXPERIMENTAL_RESULTS.md`.
The protocol was formalized in Phase VI and was not externally pre-registered;
this is recorded as a threat to validity. Remote CI success was not observed.
