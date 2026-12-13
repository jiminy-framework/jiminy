# JIMINY Phase VI Experimental Protocol (Frozen)

> This protocol was formalized during Phase VI before the full experimental
> suite was executed.  It was **not externally pre-registered**.  Hypotheses
> were specified before the full runs; the pilot/reference runs informed
> resource limits and failure handling, not the direction of the hypotheses.
> Results are classified as exploratory/confirmatory within that limitation.

## 1. Research questions and hypotheses

### RQ1 — Contribution of argumentative reasoning to normative reasoning

- **Hypothesis H1:** Enabling ASPIC+ argument construction on top of JIMINY
  exposes attack/defeat structure and skeptical conclusions that the normative
  engine alone does not expose, without changing the normative obligations
  (the layers answer different questions).
- **Independent variable:** configuration (C0 vs C3).
- **Dependent variables:** explanation kinds available; argument/attack/defeat
  counts; skeptical conclusions; normative obligations and compliance.
- **Controls:** identical scenarios, observations, seeds and candidate actions.
- **Baseline:** C0 (normative only).
- **Metrics:** argument counts, attack/defeat counts, explanation coverage,
  normative compliance, run time.
- **Expected limitations:** ASPIC+ acceptance is not proof of causation; no
  equivalence between JIMINY and ASPIC+ is claimed.
- **Threats:** scenario construction may favour one paradigm.

### RQ2 — Contribution of causal reasoning to action selection

- **Hypothesis H2:** Adding causal prediction to normative reasoning changes
  which actions are selected or abstained on when candidate interventions alter
  the normative context.
- **Independent variable:** configuration (C0 vs C4).
- **Dependent variables:** selected action, abstention, norm violations,
  predicted outcome, causal causes/responsibility.
- **Controls:** identical scenarios and candidate actions.
- **Baseline:** C0.
- **Metrics:** selection changes, abstention rate, violations, outcome.
- **Expected limitations:** causal prediction is model-relative.
- **Threats:** the causal model is hand-specified.

### RQ3 — Contribution of integrated reasoning to explanation coverage

- **Hypothesis H3:** The full configuration (C5) yields strictly more
  explanation kinds than any ablation and can answer normative, argumentative,
  causal, counterfactual, decision, contrastive and accountability questions.
- **Independent variable:** configuration C0-C5.
- **Dependent variables:** explanation kinds available, coverage, completeness.
- **Controls:** identical scenario set.
- **Baseline:** each lower configuration.
- **Metrics:** coverage count, availability, verification success.
- **Expected limitations:** coverage is not a measure of explanation quality.

### RQ4 — Independent verifiability of explanations

- **Hypothesis H4:** Independently checkable certificates detect tampering with
  arguments, attacks, defeats, extensions, acceptance, interventions,
  counterfactuals, causes, responsibility and blame.
- **Independent variable:** certificate kind and tampering perturbation.
- **Dependent variables:** verification success, tampering detection, false
  acceptance, false rejection, certificate size, generation/verification time.
- **Controls:** same theory/model and certificate content before tampering.
- **Baseline:** recomputation-based verification.
- **Metrics:** detection rate, false acceptance/rejection, latency, size.
- **Expected limitations:** positive witnesses do not prove completeness;
  completeness requires bounded exhaustive recomputation.

### RQ5 — Computational cost and scalability

- **Hypothesis H5:** Runtime and memory grow with problem size; explicit limits
  cause recorded failures rather than silent incomplete results.
- **Independent variables:** number of norms, rules, arguments, causal
  variables, actions, certificate size.
- **Dependent variables:** wall-clock time, peak traced memory, produced
  objects, timeouts/failures.
- **Controls:** fixed seed, fixed semantics, fixed backend.
- **Baseline:** smallest size.
- **Metrics:** duration, memory, arguments/attacks/defeats, evaluations.
- **Expected limitations:** single-machine measurements; no statistical
  significance claim beyond repetitions on the base subset.

### RQ6 — Accountability and decision reconstruction

- **Hypothesis H6:** Hash-chain provenance detects tampering and replay
  reconstructs recorded decisions.
- **Independent variables:** provenance tampering.
- **Dependent variables:** chain validity, replay success, tampering detection.
- **Controls:** same recorded decision.
- **Baseline:** untampered record.
- **Metrics:** detection rate, replay verification.
- **Expected limitations:** a hash chain is tamper-evident, not authenticating.

### RQ7 — Robustness under incomplete, inconsistent or perturbed information

- **Hypothesis H7:** Controlled perturbations change decisions, abstention or
  explanations, and missing observations produce explicit failures rather than
  silent defaults.
- **Independent variables:** perturbation type.
- **Dependent variables:** selected action, abstention, violations, causes,
  predicted outcome, explanation verification, errors.
- **Controls:** same base scenario.
- **Baseline:** unperturbed scenario.
- **Metrics:** selection/abstention change rate, error count, detection.
- **Expected limitations:** perturbations are synthetic and model-level.

## 2. Configurations

| ID | Stages |
|---|---|
| C0 | normative |
| C1 | aspic |
| C2 | causal |
| C3 | normative + aspic |
| C4 | normative + causal |
| C5 | normative + aspic + causal + decision |

Capabilities not enabled by a configuration are recorded as
`not_applicable`, never as an arbitrary zero.

## 3. Scenario benchmark

Ten base families (obstacle avoidance, human-robot handover, sensor failure,
conflicting stakeholders, emergency stop, conflicting objectives, multiple
causes, norm violation without harm, harm without norm violation, preventive
intervention) and controlled variations over norms, stakeholders, arguments,
argument density, chain depth, causal variables, candidate actions, missing
observations, contradictory observations, uncertain observations, incorrect
mechanisms, preferences and policy.  Generators are independent of the
implementation under evaluation and record seeds.

## 4. Reference ground truth

- Dung semantics: from-scratch reference evaluator, exhaustive over all directed
  graphs on three nodes for all supported semantics.
- Halpern–Pearl causation: from-scratch reference implementation, original and
  updated definitions.
- Scenario expectations: manually justified decision expectations for the ten
  base families.

Where independent ground truth is unavailable, results are classified as
consistency-based or exploratory.

## 5. Execution order

1. Smoke and reference validation.
2. Pilot runs (base scenarios) to fix resource limits.
3. Freeze protocol.
4. Full ablation (C0-C5).
5. Robustness, scalability, certificate, explainability and decision
   experiments.
6. Aggregation, figures and tables.
7. Validation and documentation.

## 6. Resource limits

- Ablation: deterministic outputs, one run per scenario; timing subset three
  repetitions.
- Scalability: 30 s per measurement; causal actual-cause searches bounded by
  `max_worlds=20000` in the scalability script.
- Certificate verification: default bounded exhaustive limits.
- Failed/timed-out measurements are retained in raw output.

## 7. Statistical analysis

Most reasoning is deterministic, so repeated runs measure timing variability
rather than outcome variability.  No significance test is claimed for
deterministic outcomes.  Rates are descriptive proportions over the declared
scenario set; no population-level inference is made.

## 8. Non-goals

- No human-subject study.
- No real-world robot performance claim.
- No scientific-novelty claim without a systematic literature review.
- No fabricated or cherry-picked results.
