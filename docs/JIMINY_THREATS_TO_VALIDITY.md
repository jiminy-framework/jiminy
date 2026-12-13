# JIMINY Phase VI Threats to Validity

> This document records the threats to validity of the Phase VI evaluation.
> It distinguishes formal verification, independently verified finite-instance
> results, bounded exhaustive results, simulated experiments and exploratory
> findings.  No human-subject or real-world robotic claim is made.

## 1. Construct validity

| Threat | Description | Mitigation | Residual risk |
|---|---|---|---|
| Simulated scenarios | All benchmark scenarios are hand-generated and simulated; they are not real robot traces. | Generators are independent of the reasoning engines; seeds and parameters are recorded. | Constructs may not match real HRI or safety cases. |
| Explanation criteria | Explanations are evaluated by scenario-relative fidelity and verification, not by human comprehension. | Criteria are explicit and reproducible; no human-effectiveness claim is made. | Human comprehensibility/trust/usability remain untested. |
| Category conflation | Normatively acceptable, causally effective, argumentatively justified and selected actions are different categories. | Measured separately in `run_decision_eval.py`. | Overlap/divergence is reported but not theoretically characterised. |
| Ground-truth scope | Reference ground truth is limited to small finite models and manually justified base expectations. | From-scratch reference implementations; classifications recorded. | Larger-instance correctness is not independently established. |
| Novelty | No systematic literature review was conducted. | No novelty claim is made. | Positioning may change after a review. |

## 2. Internal validity

| Threat | Description | Mitigation | Residual risk |
|---|---|---|---|
| Information leakage between ablations | A configuration could use information from a stage it does not enable. | Stage sets are explicit; absent capabilities are `not_applicable`, not zero; the C0 vs C4 information difference is documented. | C0 and C4 use different fact sets by design; comparisons must be read as information-regime comparisons. |
| Protocol timing | The protocol was formalized in Phase VI and was not externally pre-registered. | Hypotheses and metrics are documented; no hypothesis was changed after the full runs. | Exploratory bias cannot be fully excluded. |
| Resource limits | Causal searches and semantics enumeration have explicit limits. | Limits are recorded; failures/timeouts are retained. | Some large instances are incomplete by design. |
| Implementation coupling | Production verifiers reuse some generators for recomputation. | Positive-witness certificate checks and independent reference implementations are used where possible. | Completeness still relies on bounded exhaustive recomputation. |
| Determinism | Most reasoning is deterministic; single runs cannot estimate outcome variance. | Timing subset uses three repetitions; outcomes are reported as deterministic. | No outcome-variance estimate. |

## 3. External validity

| Threat | Description | Mitigation | Residual risk |
|---|---|---|---|
| Single machine | Scalability results come from one machine (12 cores, 31 GiB). | Environment and limits recorded. | Results may not transfer to other hardware. |
| Synthetic perturbations | Robustness perturbations are model-level and controlled, not field failures. | Perturbation types and seeds recorded. | Real-world failure modes may differ. |
| Optional dependencies | Results depend on installed optional backends. | Minimal-install behaviour tested; optional absence handled explicitly. | Backend-specific performance may vary. |
| Scenario families | Ten families may not cover all robotic normative/causal cases. | Parameterised variations broaden coverage. | Coverage is not exhaustive. |

## 4. Statistical conclusion validity

| Threat | Description | Mitigation | Residual risk |
|---|---|---|---|
| Descriptive proportions | Rates are over the declared scenario set, not a random population. | No population-level inference is claimed. | Rates should not be generalised. |
| Repeated measurements | Timing repetitions are limited to ten base scenarios. | Median/mean/max reported for the timing subset. | No confidence intervals or significance tests are claimed. |
| Multiple comparisons | Several metrics are reported. | Results are exploratory; no family-wise claim is made. | Chance patterns may appear. |
| Deterministic outcomes | Ablation outcomes are deterministic. | Reported as deterministic; no statistical test applied. | Not applicable. |

## 5. Verification-specific threats

| Threat | Description | Mitigation | Residual risk |
|---|---|---|---|
| Positive witness ≠ completeness | A certificate proves one witness, not AC3 minimality or cause-set completeness. | `proves` flags and bounded exhaustive completeness checks. | Completeness is not a general proof. |
| Content hash ≠ semantic verification | Hashes detect tampering of content, not semantic correctness. | Semantic verifiers run separately; status propagation is explicit. | A consistent hash does not prove a correct explanation. |
| Model relativity | Causal results are relative to the supplied SCM. | Assumptions and limitations recorded in every explanation. | Real-world causal validity is not established. |
| Theory relativity | ASPIC+ acceptance is relative to the supplied theory and semantics. | Theory hash and recomputation recorded. | General equivalence is not claimed (and is refuted for the general case). |
| Hash chain ≠ authenticity | Provenance is tamper-evident, not authenticating. | Documented limitation; no signature claim. | An attacker who rewrites the whole chain is not prevented. |

## 6. Unsupported or unverified claims

The following are explicitly **not** claimed:

- real-world robot safety or performance;
- human trust calibration, comprehensibility, usability or cognitive benefit;
- scientific novelty without a systematic literature review;
- general equivalence between JIMINY and ASPIC+;
- a composed C32 counterfactual semantics;
- proof-complexity certificates or cryptographic authentication;
- remote CI success (not observed).

## 7. Mitigation summary

- Independent reference implementations for small finite instances.
- Independent positive-witness certificate verification.
- Bounded exhaustive completeness checks with explicit limits.
- Scenario-relative fidelity checks for explanations.
- Separate measurement of normative, causal, argumentative and selected
  categories.
- Raw results, failures and timeouts preserved; no cherry-picking.
- Reproducible seeds, environment metadata and fingerprints.
