# JIMINY Phase VI-B Experimental Protocol (Frozen)

> Frozen before the Phase VI-B revised experiments were executed. Not externally
> pre-registered. Phase VI results are preserved unchanged; Phase VI-B artifacts
> are written separately. No additional reasoning paradigm is introduced.

## 1. Research questions

### RQ1 — Correct metric definitions

- **Question:** Do the Phase VI decision figures represent intended policy
  behaviour, implementation defects, metric defects, scenario-design limitations
  or genuine decision-quality limitations?
- **Method:** recompute the reported metrics from the preserved Phase VI raw
  records under corrected definitions with explicit numerators/denominators;
  classify each figure.
- **Dependent variables:** corrected rates, denominators, per-policy rates,
  scenario-level outcomes.
- **Controls:** same raw records; no rerun; no modification of Phase VI results.

### RQ2 — Decision-policy architecture and verification

- **Question:** Can candidate evaluation be separated from selection, and can a
  decision explanation be verified against its declared policy?
- **Method:** implement a common versioned policy interface, explicit candidate
  evaluations and decision verification; add regression tests.
- **Dependent variables:** policy conformance, admissibility, optimality,
  rationale completeness, rejected-alternative explanations.
- **Controls:** historical policy identifiers/versions preserved.

### RQ3 — Incomplete information

- **Question:** Can missing/uncertain/conflicting/stale/unavailable/invalid
  observations be represented explicitly without treating unknown as false?
- **Method:** observation-quality model; finite possible-world enumeration;
  conservative decisions under an explicit external policy; explicit
  inconclusive/resource-limit results.
- **Controls:** same scenario/model; no silent imputation.

### RQ4 — Bounded and interruptible reasoning

- **Question:** Are explicit budgets enforced, and are incomplete searches
  reported as incomplete?
- **Method:** budgeted fast/deep paths; status taxonomy; deadline and resource
  limit tests.
- **Controls:** fixed seeds; explicit limits.

### RQ5 — Runtime behaviour

- **Question:** How do historical full, fast, deep, budget-limited and
  incomplete-observation reasoning compare on latency, deadline misses,
  resource-limit events, decision quality, abstention, completeness and
  certificate availability?
- **Method:** base scenarios; one warm-up run; three measured repetitions;
  median/mean/stdev/p95/max.
- **Controls:** same machine; same scenario set; documented methodology.
- **Non-claim:** no hard real-time guarantee.

### RQ6 — Controlled ablation

- **Question:** Can the contribution of a reasoning paradigm be separated from
  the contribution of additional information, decision policy, verification and
  computational resources?
- **Method:** common decision adapter; shared candidates, observations, criteria,
  policy interface, outcome model, seed and default budget; configurations
  without a normative decision mechanism are `NOT_APPLICABLE`.
- **Controls:** fixed policy; fixed budget; base scenarios.

### RQ7 — Verification and certificate robustness

- **Question:** Does semantic tampering remain detectable when ordinary content
  hashes are recomputed?
- **Method:** expanded certificate/explanation tampering tests.
- **Controls:** same theory/model; valid certificates before tampering.

## 2. Configurations

Historical C0–C5 are preserved:

| ID | Stages |
|---|---|
| C0 | normative |
| C1 | aspic |
| C2 | causal |
| C3 | normative + aspic |
| C4 | normative + causal |
| C5 | normative + aspic + causal + decision |

In the controlled ablation, C1/C2 are `NOT_APPLICABLE` because they lack a
normative decision mechanism. The common adapter is applied to C0/C3
(observation regime) and C4/C5 (causal regime).

## 3. Benchmark

- Base scenarios: ten Phase V families.
- Parameterised scenarios: 150 (Phase VI) preserved.
- Phase VI-B controlled ablation uses the 90 non-perturbation scenarios (base
  plus controlled non-perturbation variants). The 60 perturbation variants are
  excluded because they change the information regime by design.

## 4. Metrics

- Corrected decision metrics: normatively acceptable (selected), causally
  effective (selected), argumentatively justified (selected), abstention (all and
  excluding forced policy), avoidable adverse outcome (selected and separately
  all).
- Decision verification: admissibility, policy conformance, optimality,
  taxonomy.
- Incomplete information: possible-world status, determinacy, inconclusive
  results, conservative decisions.
- Runtime: decision/explanation/retrospective latency; deadline misses;
  resource-limit events; decision quality; abstention; completeness; certificate
  availability.
- Certificate robustness: detection of each tampering category; false
  acceptance/rejection.
- Visualization: graph-data validity; artifact availability.

## 5. Controls

- Same raw Phase VI records for metric recomputation.
- Shared candidate actions, observations, criteria, policy interface, outcome
  model, seed and budget in the controlled ablation.
- Fixed policy (`pareto_unique`) in the controlled ablation.
- Fixed scenario set and repetitions in runtime evaluation.

## 6. Resource limits

- Runtime: 0.5 s deadline and 1000 causal worlds for the budget-limited mode.
- Deep causal searches: explicit `max_worlds` (default 200,000).
- Timing repetitions: three measured runs plus one warm-up.
- Failed/timed-out measurements retained.

## 7. Statistical analysis

- Descriptive proportions only; no population inference.
- Timing: median, mean, sample standard deviation, p95, maximum.
- Deterministic outcomes: no significance test.
- Multiple metrics reported; results exploratory.

## 8. Non-goals

- No human-subject study.
- No real-world robot performance claim.
- No scientific-novelty claim without a systematic literature review.
- No proof-complexity certificates or cryptographic authentication.
- No ROS 2 integration in this phase.
- No fabricated or cherry-picked results.

## 9. Freeze

This protocol was frozen before the Phase VI-B revised experiments. Any later
change must be recorded as a protocol deviation, not silently applied.
