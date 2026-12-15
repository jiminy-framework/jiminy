# JIMINY notebook coverage matrix

This matrix maps the Phase VI-C and Phase VI-C.1 capability inventory to the
notebooks that demonstrate each capability and the evidence they produce.  A capability is
covered when a notebook executes the public API, shows intermediate and final
results, validates the result with assertions and states its limitations.

## Capability coverage

| Capability | Primary notebook(s) | Supporting notebook(s) | Evidence | Limitations |
|---|---|---|---|---|
| Norm formulation, activation and violation | 01/01 | 00/02, 04/01, 10/01, 10/03 | Norm tables, activation/violation sets, assertions | JIMINY procedure, not a deontic logic |
| Stakeholder authority and effective priority | 01/02 | 10/02, 10/03, 10/05 | Authority table, stakeholder preference graph, `p=0` regression | Authority is a stakeholder input |
| Priority/contrariness semantics | 01/01, 01/02 | 04/01, 10/02 | Priority labels, defeat relation, assertions | Finite examples |
| ASPIC+ arguments, attacks and defeats | 02/01 | 02/02, 04/01, 05/02, 10/02 | Argument/attack/defeat tables, grounded acceptance | Preferred enumeration is exponential |
| Norm-to-ASPIC+ mapping | 02/02 | 04/01, 05/02 | Merged theory, acceptance conclusions, assertions | Merged theory uses grounded semantics |
| Causal claims as defeasible conclusions | 02/02, 04/01 | 10/05 | Causal-claim arguments, evidence axioms, separation note | Acceptance is not proof of causation |
| SCM representation and prediction | 03/01 | 03/02, 10/01, 10/05 | Causal graph, observational vs interventional values | Finite deterministic acyclic models |
| Intervention (`do`) semantics | 03/01 | 04/01, 05/01, 10/01 | Predicted consequences under interventions | Model-relative |
| Counterfactual abduction | 03/02 | 10/01, 10/05 | Counterfactual values, uniqueness flags, assertions | Model-relative; abduction assumptions explicit |
| Actual causation and responsibility | 03/02 | 10/05 | Cause sets, responsibility report | Bounded search; resource limits reported |
| Cause certificates and verification | 08/02 | 10/05 | Certificate verification, completeness assessment | Bounded exhaustive recomputation |
| Decision criteria and Pareto frontier | 05/01 | 10/01, 10/03, 10/05 | Criteria tables, Pareto frontier, unresolved actions | Criteria are engineering choices |
| Decision policies and abstention | 05/01 | 05/02, 11/01 | Policy comparison, abstention records | Policies are not normative theories |
| Argumentation-informed decisions | 05/02 | 10/02, 10/05 | Acceptance/defeat tables, decision justification | Acceptance is not causation |
| Dynamic context updates | 06/01 | 10/04 | Snapshot timeline, updated decisions | Simulated snapshots |
| Incomplete observations and `INCONCLUSIVE` | 06/01, 10/04 | 10/05 | Observation-quality table, conservative fallback | No claim of epistemic completeness |
| Execution monitoring and recovery | 06/02 | 10/04, 10/05 | Monitoring records, deviation/recovery assertions | Simulated execution |
| Reasoning budgets and degradation | 06/01 | 11/02 | `TIMEOUT`, `RESOURCE_LIMIT`, `INCONCLUSIVE` statuses | Cooperative, not hard real-time |
| Accountability provenance and replay | 07/01 | 10/05 | Accountability record, replay verification | Replay is model-relative |
| Decision episodes and audit trail | 07/01 | 10/05 | Episode record, provenance chain | Recorded inputs only |
| Why/why-not explanations | 08/01 | 10/05 | Explanation records of several kinds | Some kinds are partial |
| Explanation verification | 08/02 | 10/05 | Independent verification report, completeness assessment | Bounded and model-relative |
| Explanation provenance | 08/02 | 07/01, 10/05 | Provenance graph, verification metadata | Not a proof of real-world truth |
| Unified visualization | 09/01 | All notebooks with graphs | Rendered SVG/DOT, graph grammar | Generated assets ignored by Git |
| Causal graph visualization | 03/01, 09/01 | 10/01, 10/05 | `causal_graph` render | DOT fallback |
| Norm/argument/decision visualization | 01/01, 02/01, 05/01, 09/01 | 10/02, 10/05 | View-specific graphs | Visual grammar, not a formal spec |
| Stakeholder preference visualization | 01/02, 09/01 | 10/02, 10/03 | Authority-aware graph, `UNAVAILABLE` labels | Missing authority is not `p=0` |
| Explanation/provenance visualization | 08/02, 09/01 | 07/01, 10/05 | Provenance graph | Model-relative |
| End-to-end integration | 04/01, 10/05 | All case studies | Full record, contribution separation, assertions | Simulated |
| Mobile robot navigation | 10/01 | 11/01 | Scenario record, decision, counterfactual | Simulated |
| Multi-robot security | 10/02 | 06/01, 10/05 | Trust/security scenario, argumentation, decisions | Simulated, not ROS 2 |
| Human–robot handover | 10/03 | 01/02, 05/01 | Stakeholder conflict, decision justification | Simulated |
| Sensor failure and incomplete information | 10/04 | 06/01, 06/02 | `INCONCLUSIVE`, fallback, recovery | Simulated |
| Flagship accountability narrative | 10/05 | 07/01, 08/02 | Decision, override, counterfactual, audit, replay | Simulated; deterministic |
| Ablation evaluation | 11/01 | — | Historical vs new ablation tables | Ten-scenario reproducibility check |
| Policy comparison | 11/01 | 05/01 | Policy table, bar chart | Descriptive, not population estimate |
| Runtime performance measurement | 11/02 | 06/01 | Fast/deep latency table, comparison plot | Single machine; no hard real-time guarantee |
| Original-source scenario reproduction | C01–C09 | C10–C11 | Parsed YAML, actual `E/P/O`, ASPIC+ graphs | Historical sources contain documented defects |
| Stakeholder-authority escalation | C02, C07 | C10, C11, E02 | Authority tables, meta-priority rules, assertions | Authority is a modelling input |
| Context-dependent intervention | C03, C08 | E03 | Context tables, priority comparison chart | Illustrative, not clinical |
| Emergency reasoning | C09 | — | Four contexts, obligations/permissions, assertions | No physical fire model |
| Agricultural safety and decision | C10 | E04 | Empty-body investigation, derived decision, abstention | Deterministic simulation; not a safety guarantee |
| Multirobot trust and coordination | C11 | — | Peer acceptance/rejection, ASPIC+, decision | New simulated scenario |
| Counterfactual privacy/threat analysis | E01 | — | Unique counterfactuals, causal graph | Deterministic model; not legal/empirical |
| Progressive institutional escalation | E02 | C07 | Staged `E/P/O` counts, authority | Simplified institutional model |
| Controlled emotional context | E03 | C08 | One-variable-at-a-time changes, priority chart | Illustrative, not clinical |
| Observation quality and abstention | E04 | C11 | `KNOWN`/`UNKNOWN`/`CONFLICTING`/`STALE`, recovery | Qualitative, not probabilistic |
| Cross-scenario comparison | Comparison | — | Parsed-data table, capability coverage chart | Descriptive, not a quality ranking |

## Coverage by notebook directory

| Directory | Capabilities covered | Coverage depth |
|---|---|---|
| `00_getting_started` | setup, overview, first decision | entry |
| `01_normative_reasoning` | norms, authority, priority | deep |
| `02_structured_argumentation` | ASPIC+, mapping | deep |
| `03_causal_reasoning` | SCM, interventions, counterfactuals, causes | deep |
| `04_integrated_reasoning` | composition, non-substitutability | deep |
| `05_decision_making` | criteria, policies, argumentation-informed decisions | deep |
| `06_runtime_reasoning` | context, monitoring, budgets | deep |
| `07_runtime_accountability` | provenance, audit, replay | deep |
| `08_explainability` | explanations, verification | deep |
| `09_visualization` | unified views | broad |
| `10_case_studies` | applied narratives, flagship | deep |
| `11_scientific_evaluation` | ablation, policies, runtime | deep |
| `12_scenario_gallery` | original-source scenarios, extensions, comparison | deep |

## Gaps and non-goals

- No ROS 2 integration notebook; the multi-robot scenario is simulated.
- No real-world robot dataset or field trial.
- No population-level statistical inference; evaluation notebooks are
  descriptive.
- No hard real-time guarantee; budgets are cooperative.
- No new reasoning paradigm was introduced in Phase VI-C.
- Preferred/complete ASPIC+ enumeration is not demonstrated on the large
  merged theory because it is exponential.
- The legacy notebooks are preserved but not part of the validation tiers.
- Phase VI-C.1 causal and decision demonstrations use documented derived
  scenarios because the original corpus is normative-only.
- No probabilistic uncertainty, legal GDPR determination, clinical assessment
  or safety guarantee is claimed by the scenario gallery.

## Evidence

- Notebook execution: `experiments/reproducibility/notebook_validation.json`.
- Notebook validation summary:
  `JIMINY_NOTEBOOK_VALIDATION_REPORT.md`.
- Phase VI-C report: `JIMINY_PHASE_VIC_REPORT.md`.
- Contribution matrix: `docs/JIMINY_CONTRIBUTION_MATRIX.md`.
