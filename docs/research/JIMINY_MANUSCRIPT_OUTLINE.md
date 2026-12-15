# JIMINY Framework Paper — Preliminary Manuscript Outline

> Preliminary structure only.  No novelty claim is made; a systematic
> literature review is required before submission.  Every proposed contribution
> is mapped to implementation and experimental evidence, and missing evidence is
> identified explicitly.

## 1. Introduction

- Problem: normative, argumentative and causal reasoning for accountable
  autonomous robots.
- Gap: integrated, verifiable and reproducible reasoning with explicit
  separation of paradigms.
- Contributions (engineering and verification, not new formal semantics).
- Evidence: Phase VI audit and experiments.

**Missing evidence:** systematic literature review; real-world deployment.

## 2. Background

- Normative reasoning and the Jiminy/JAIR model.
- ASPIC+ structured argumentation and Dung semantics.
- Structural causal models, Halpern–Pearl actual causation, responsibility and
  blame.
- Verification and explainability concepts.

**Missing evidence:** full literature review with traceable references.

## 3. Related work

- Normative multi-agent systems and norm-aware robotics.
- Argumentation reasoners and explanation in argumentation.
- Causal inference libraries and actual causation.
- XAI/HRI trust and explanation.
- Runtime assurance and accountability.

**Missing evidence:** controlled comparisons with comparable frameworks.

## 4. Research questions

- RQ1: contribution of argumentative reasoning to normative reasoning.
- RQ2: contribution of causal reasoning to action selection.
- RQ3: contribution of integrated reasoning to explanation coverage.
- RQ4: independent verifiability of explanations.
- RQ5: computational cost and scalability.
- RQ6: accountability and decision reconstruction.
- RQ7: robustness under incomplete, inconsistent or perturbed information.

Evidence: `experiments/protocols/phase_vi_protocol.md`,
`JIMINY_EXPERIMENTAL_RESULTS.md`.

## 5. JIMINY architecture

- Three separated engines and explicit bridges.
- Decision coordination.
- Unified explanation schema and visualization.
- Verification and accountability layers.

Evidence: `docs/JIMINY_ARCHITECTURE.md`,
`docs/JIMINY_FORMAL_INTEGRATION.md`, `JIMINY_PHASE_VI_REPORT.md`.

**Missing evidence:** independent architectural audit beyond Phase IV/VI.

## 6. Normative reasoning

- Jiminy two-phase greedy authority procedure.
- Constitutive closure, regulative/permissive norms, contrariety.
- Restricted correspondence with ASPIC+ (R/R′), general case refuted.

Evidence: `jiminy/engine.py`, `tests/test_aspic_correspondence_exhaustive.py`,
`docs/JIMINY_FORMAL_INTEGRATION.md`.

**Missing evidence:** arbitrary-size proof for R′; faithful permission encoding.

## 7. Structured argumentation

- ASPIC+ theory construction, attacks, defeats, Dung semantics.
- Independent Dung reference evaluator.
- Certificates for arguments, attacks, defeats, extensions and acceptance.

Evidence: `jiminy/aspic/`, `tests/test_aspic_*`,
`experiments/raw_results/certificate_eval.json`.

**Missing evidence:** proof-complexity certificates; general correspondence.

## 8. Structural causal reasoning

- Finite deterministic SCM, do-operator, abduction, counterfactuals.
- Original and updated Halpern–Pearl causation.
- Responsibility, blame, sensitivity.
- Certificates and independent verification.

Evidence: `jiminy/causal/`, `tests/reference_causation.py`,
`experiments/reference_results/reference_validation.json`,
`experiments/raw_results/certificate_eval.json`.

**Missing evidence:** real-world causal validation; statistical/continuous SCMs.

## 9. Reasoning coordination and decision-making

- Causal prediction + normative evaluation + explicit decision policy.
- Pareto partial order and abstention.
- Separation of normative, causal and argumentative categories.

Evidence: `jiminy/decision/`, `tests/test_decision.py`,
`experiments/raw_results/decision_eval.json`.

**Missing evidence:** multi-step planning; calibrated risk models.

## 10. Verifiable explanations

- Versioned explanation schema with eight kinds.
- Structural/integrity verification; semantic verification; completeness
  indicators.
- Positive-witness certificates and bounded completeness.
- Scenario-relative fidelity evaluation.

Evidence: `jiminy/explanation/`, `tests/test_explanation_schema.py`,
`tests/test_phase_vi.py`, `experiments/raw_results/explainability.json`.

**Missing evidence:** human-subject comprehension/trust study.

## 11. Accountability

- Hash-chain provenance, replay and tamper detection.
- Limits: tamper-evident, not authenticating.

Evidence: `jiminy/causal/normative.py`, `tests/test_decision_replay.py`,
`experiments/raw_results/robustness.json`.

**Missing evidence:** external anchoring/signing; real deployment auditing.

## 12. Experimental methodology

- Frozen protocol, independent generators, reference ground truth, C0–C5
  ablation, robustness, scalability, certificate, explainability and decision
  experiments.
- Resource limits and failure retention.

Evidence: `experiments/protocols/phase_vi_protocol.md`,
`experiments/protocols/experimental_task_matrix.csv`.

**Missing evidence:** external pre-registration; real-world scenarios.

## 13. Results

- Reference validation: 3584/3584 semantics, 12/12 causation, 10/10
  expectations.
- Ablation: 540 runs, 0 errors; explanation coverage 2→8 kinds.
- Certificates: 149 verified, all tampering detected, zero false accept/reject.
- Explainability: fidelity 1.0, verification 1.0, availability 0.9.
- Decision: separate category rates; 0.188 abstention.
- Robustness: missing observations fail explicitly; perturbations change
  decisions.
- Scalability: 34/36 ok, 2 explicit failures, 0 timeouts.

Evidence: `JIMINY_EXPERIMENTAL_RESULTS.md`,
`experiments/figures/`, `experiments/tables/`.

**Missing evidence:** real-world results; human-subject results.

## 14. Discussion

- Engineering integration and verification contributions.
- Information-regime differences between ablations.
- Positive-witness vs completeness distinction.
- Practical cost of causal reasoning.

**Missing evidence:** comparison with external frameworks.

## 15. Threats to validity

- Construct, internal, external and statistical conclusion validity.
- Simulated scenarios, single machine, no human subjects, protocol not
  pre-registered.

Evidence: `docs/JIMINY_THREATS_TO_VALIDITY.md`.

## 16. Limitations

- No general equivalence theorem; general ASPIC+ correspondence refuted.
- No composed C32 semantics.
- No proof-complexity certificates or cryptographic authentication.
- No packaged ROS 2 node.
- No systematic literature review.
- No human-subject or real-world validation.

## 17. Conclusions

- JIMINY is an engineering and verification framework for integrated normative,
  argumentative and causal reasoning.
- Phase VI adds reproducible evaluation, audit corrections, unified
  verification, certificates and a reproducibility package.
- Scientific novelty and real-world effectiveness remain to be established.

## Contribution-to-evidence map

| Proposed contribution | Implementation evidence | Experimental evidence | Missing evidence |
|---|---|---|---|
| Separated normative/argumentative/causal engines with bridges | `jiminy/engine.py`, `jiminy/aspic/`, `jiminy/causal/`, `docs/JIMINY_FORMAL_INTEGRATION.md` | reference validation, ablation | external comparison |
| Independently audited ASPIC+ and causal cores | Phase II/III audits, certificate tests | reference validation, certificate evaluation | proof-complexity certificates |
| Unified explanation schema and verification | `jiminy/explanation/` | explainability experiment | human-subject study |
| Twelve-view unified visualization | `jiminy/visualization/`, scenario reports | graph-data tests, reports | image-snapshot parity |
| Accountability and replay | `jiminy/causal/normative.py` | robustness tampering | external anchoring |
| Reproducible evaluation | `experiments/` | all Phase VI experiments | real-world traces |
| Restricted JIMINY–ASPIC+ correspondence | `docs/JIMINY_FORMAL_INTEGRATION.md`, exhaustive tests | reference validation | arbitrary-size proof |
