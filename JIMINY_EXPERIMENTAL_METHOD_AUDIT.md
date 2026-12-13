# JIMINY Phase VI-B — Experimental Methodology Audit

> Independent audit of the Phase VI experimental methodology. Phase VI raw
> results are preserved unchanged. This audit recomputes the reported decision
> metrics from the raw records under corrected definitions and distinguishes
> implementation defects, metric defects, scenario-design limitations and genuine
> decision-quality limitations. It does not modify Phase VI results
> retrospectively.

## 1. Baseline verification

| Field | Value |
|---|---|
| Baseline suite | **508 passed, 0 skipped** (confirmed by execution) |
| Phase VI-B suite | **551 passed, 0 skipped** |
| Command | `.venv/bin/python -m pytest -q` |
| Python / pytest | 3.10.12 / 9.0.2 |
| Git revision | `3f6a759ad59c85a7a76e25b08087ec1970bab09e` (working tree dirty) |
| Branch | `feature/causal-reasoning-phase-iii` |

Phase VI raw results under `experiments/raw_results/` were treated as immutable
historical evidence. Phase VI-B artifacts are written under
`experiments/raw_results/phase_vib/` and
`experiments/processed_results/phase_vib/`.

## 2. Metric-by-metric audit

Legend: **MD** metric defect, **ID** implementation defect, **SDL** scenario-design
limitation, **GDL** genuine decision-quality limitation.

| Metric | Phase VI definition | Audit finding | Class |
|---|---|---|---|
| Normatively acceptable | selected action with zero violations | Abstentions have no selected action but an empty violation list, so Phase VI counted them as acceptable. Corrected selected-only rate is **0.215** (14/65), not **0.363** (29/80). | MD |
| Causally effective | selected outcome improves over no-action | Definition is valid for the benchmark outcome `harm` (lower is better), but the orientation was not recorded. Abstention is correctly not effective. Selected-only rate is **0.569** (37/65). | MD (documentation) |
| Argumentatively justified | selected action fact skeptically accepted | Denominator excluded abstentions (65) but Phase VI did not state it. The check uses the production ASPIC+ bridge and is scenario-relative, not independent ground truth. | MD + circularity caveat |
| Abstention | decision engine abstained | 15/80 = 0.188. Ten of these are forced by the `abstain` policy variant (12.5% of the design). Excluding the forced policy, abstention is 5/70 = 0.071. | SDL + MD |
| Avoidable adverse outcome | selected outcome adverse while some candidate is not | Phase VI compared the no-action baseline against candidates for abstentions, counting abstention as an avoidable adverse outcome. Selected-only rate is **0.215** (14/65), not **0.338** (27/80). | MD |

Corrected comparison (same 80 raw records, no rerun):

| Metric | Phase VI reported | Phase VI-B corrected | Denominator |
|---|---:|---:|---|
| Normatively acceptable | 0.3625 | **0.2154** | selected actions (65) |
| Causally effective | 0.4625 | **0.5692** | selected actions (65) |
| Argumentatively justified | 0.3385 | **0.3385** | selected actions with a defined status (65) |
| Abstention | 0.1875 | **0.1875** | all records (80) |
| Avoidable adverse outcome | 0.3375 | **0.2154** | selected actions (65) |

Policy-conditional rates (corrected):

| Policy | Records | Abstention | Norm. acceptable (selected) | Causally effective (selected) | Argumentatively justified (selected) | Avoidable adverse (selected) |
|---|---:|---:|---:|---:|---:|---:|
| `pareto_unique` | 20 | 0.25 | 0.267 | 0.467 | 0.467 | 0.267 |
| `lexicographic` | 50 | 0.00 | 0.200 | 0.600 | 0.300 | 0.200 |
| `abstain` | 10 | 1.00 | n/a | n/a | n/a | n/a |

## 3. Numerators, denominators and abstentions

- Every corrected rate now states its numerator and denominator.
- Abstention is a distinct category: it is not a selected action and it is not an
  adverse outcome of a selected action.
- The `abstain` policy is a design variant that guarantees abstention; including
  it in overall rates conflates a policy choice with decision quality. Rates are
  reported both overall and excluding that forced variant.
- `argumentatively_justified` is undefined for abstentions; it is excluded from
  the denominator and the number of undefined records is reported.

## 4. Unavailable capabilities and failed executions

- Phase VI recorded capabilities absent from an ablation configuration as
  `not_applicable`, not zero. This is correct and is preserved.
- Ten `missing_observation` variants fail explicitly with
  `CausalModelError: missing exogenous values`. This is an **implementation
  limitation**, not silent imputation. Phase VI-B adds an explicit
  observation-quality model (`KNOWN/UNKNOWN/UNCERTAIN/CONFLICTING/STALE/
  UNAVAILABLE/INVALID`) and finite possible-world evaluation, returning explicit
  `INCONCLUSIVE`/`RESOURCE_LIMIT` results instead of failing the whole pipeline.
- Failed and timed-out measurements remain in raw output; none were dropped.

## 5. Ground-truth independence

| Ground truth | Independence | Scope |
|---|---|---|
| Dung semantics (`tests/reference_semantics.py`) | independent from-scratch implementation | all directed graphs on 3 nodes, 7 semantics (3584 cases) |
| Halpern–Pearl causation (`tests/reference_causation.py`) | independent from-scratch implementation | 12 small SCM cases |
| Base-scenario decision expectations | manually justified expectations | 10 base scenarios only |
| Argumentative justification in `run_decision_eval.py` | **not independent**: uses production `from_jiminy`, `claims_to_aspic_theory`, `merge_theories` and acceptance | scenario-relative |
| Causal/decision metrics | model-relative, recomputation-based | scenario-relative |

The finite agreement results are evidence for the tested instances, not a
general theorem. The argumentative-justification metric is circular in the sense
that it uses the same framework under evaluation; it must not be presented as
independent validation.

## 6. Information availability and leakage

- C0 evaluates norms over raw exogenous observations; C4/C5 evaluate norms over
  the causal world, including derived variables (`danger`, `harm`). This is a
  documented information-regime difference, not leakage from the decision stage.
- The Phase VI-B controlled ablation makes the difference explicit: C0/C3
  (observation regime) and C4/C5 (causal regime) are compared with a shared
  candidate set, criteria, policy interface, outcome model, seed and budget.
  C1/C2 are `NOT_APPLICABLE` because they lack a normative decision mechanism;
  no decisions are invented for them.
- The observation regime in the common adapter adds intervention facts to the
  observations (documented adapter assumption). It is not causal prediction.
  Norms whose bodies reference derived variables are not applicable in this
  regime, which inflates observation-regime normative acceptability. Comparisons
  are therefore information-regime comparisons, not paradigm-quality rankings.

## 7. Scenario-generator independence and reproducibility

- `experiments/generators/scenario_families.py` does not import `jiminy`; it
  emits plain YAML conforming to schema 1.0. This is genuine generator
  independence from the implementation under evaluation.
- Seeds and parameters are recorded in every scenario.
- The protocol was frozen before the full Phase VI runs but was **not externally
  pre-registered**. Phase VI-B freezes a revised protocol
  (`experiments/protocols/phase_vib_protocol.md`) before its revised experiments.
- Timing repetitions are limited to the base subset; deterministic outcomes are
  single-run in Phase VI.

## 8. Circular validation and leakage

- The ASPIC+ explanation verifier and the causal verifier reuse generator code
  for recomputation; this is internal-consistency verification, not independent
  verification. Independent evidence comes from the from-scratch reference
  implementations and the positive-witness certificate verifiers.
- Certificates establish a positive witness, not completeness or AC3 minimality.
  Completeness is bounded exhaustive recomputation over the finite model.
- Content hashes detect content changes but do not authenticate a record. A
  semantic tamper can be hidden behind a recomputed hash; Phase VI-B demonstrates
  that semantic verification still rejects it.

## 9. Statistical interpretation

- All rates are descriptive proportions over the declared scenario set; no
  population-level inference, confidence interval or significance test is
  claimed.
- Outcomes are deterministic; timing repetitions measure variability, not
  outcome variance.
- Multiple metrics are reported; results remain exploratory.

## 10. Scenario-level evidence (Pareto-unique base decisions)

| Scenario | Selected | Abstained | Violations | Predicted harm | Baseline harm | Avoidable adverse | Argumentatively justified |
|---|---|---:|---|---:|---:|---|---|
| conflicting_objectives | — | yes | [] | 1 | 1 | yes (baseline) | undefined |
| conflicting_stakeholders | — | yes | [] | 1 | 1 | yes (baseline) | undefined |
| emergency_stop | stop | no | n_go | 0 | 1 | no | no |
| harm_without_norm_violation | go | no | [] | 1 | 1 | no | yes |
| hri_handover | handover | no | n_continue | 0 | 1 | no | no |
| multiple_causes | stop | no | n_go | 0 | 1 | no | no |
| norm_violation_without_harm | stop | no | n_go | 0 | 0 | no | no |
| obstacle_avoidance | stop | no | n_go | 0 | 1 | no | no |
| preventive_intervention | stop | no | [] | 0 | 1 | no | no |
| sensor_failure | stop | no | n_go | 0 | 1 | no | no |

The two abstentions are policy-intended (`pareto_unique` does not resolve
incomparable candidates). The violations are genuine decision-quality findings
under the declared policy: `pareto_unique` selects the unique Pareto-dominant
action even when it violates a norm, because violations are only one criterion.
This is not a defect of the policy; it is a consequence of the declared partial
order and is now explained explicitly in each decision record.

## 11. Classification of the reported figures

| Figure | Classification | Explanation |
|---|---|---|
| 36.3% normatively acceptable | **metric defect** | Abstentions counted as acceptable; corrected selected-only rate 21.5% |
| 46.3% causally effective | **valid but under-documented** | Outcome orientation not recorded; selected-only rate 56.9% |
| 33.8% argumentatively justified | **valid but circular** | Denominator undocumented; uses production framework |
| 18.8% abstention | **scenario-design artifact + valid** | 12.5% forced by the `abstain` policy variant; policy-conditional rate 7.1% excluding it |
| 33.8% avoidable adverse outcome | **metric defect** | Abstentions counted as adverse; corrected selected-only rate 21.5% |

No Phase VI result was modified. The corrected figures are Phase VI-B
recomputations and are labelled as such.

## 12. Corrections implemented in Phase VI-B

1. `experiments/scripts/run_decision_eval_vib.py` recomputes corrected metrics
   with explicit denominators and per-policy breakdowns, without overwriting
   Phase VI.
2. The decision engine now records policy identifier/version, candidate
   evaluations, rationale, rejected alternatives and explicit unavailable
   information.
3. Decision verification checks policy conformance, admissibility and optimality
   separately.
4. The observation-quality model handles partial, uncertain, conflicting, stale,
   unavailable and invalid observations explicitly.
5. The controlled ablation uses a common decision adapter and marks
   configurations without a normative decision mechanism `NOT_APPLICABLE`.

## 13. Remaining limitations

- The benchmark is simulated; no real-world robot or human-subject evidence.
- The protocol was not externally pre-registered.
- Argumentative justification remains scenario-relative and framework-internal.
- The observation-regime adapter inflates normative acceptability by missing
  derived variables; this is documented and not presented as a paradigm win.
- Descriptive proportions only; no population inference.
