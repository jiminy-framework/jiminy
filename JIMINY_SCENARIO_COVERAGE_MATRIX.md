# JIMINY scenario coverage matrix — Phase VI-C.1

The matrix maps the capabilities demonstrated by each scenario notebook. `●`
means the notebook demonstrates the capability with actual JIMINY outputs; `○`
means the capability is discussed but not executed; `—` means not applicable.

| Notebook | Normative | Authority | Contrariety | ASPIC+ | Causal | Decision | Runtime | Explainability | Accountability | Visualization | Counterfactual | Observation quality |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 Classic JAIR | ● | ● | ● | ● | — | — | — | ● | — | ● | — | — |
| C02 Stakeholder authority | ● | ● | ● | ● | — | — | — | ● | — | ● | — | — |
| C03 Smart speaker GDPR | ● | ● | ● | ● | — | — | — | ● | — | ● | — | — |
| C04 COMMA 2026 | ● | ● | ● | ● | — | — | — | ● | — | ● | — | — |
| C05 Alternative JAIR | ● | — | ● | ● | — | — | — | ● | — | ● | — | — |
| C06 Domestic safety | ● | — | ● | ● | — | — | — | ● | — | ● | — | — |
| C07 Extended child protection | ● | ● | ● | ● | — | — | — | ● | — | ● | — | — |
| C08 Candy context | ● | — | ● | ● | — | — | — | ● | — | ● | — | — |
| C09 Smoke alarm | ● | — | ● | ● | — | — | — | ● | — | ● | — | — |
| C10 Agricultural robot | ● | ● | ● | ● | ● | ● | — | ● | — | ● | — | — |
| C11 Multirobot security | ● | ● | ● | ● | ● | ● | ● | ● | — | ● | — | — |
| E01 Smart speaker counterfactuals | ● | ● | ● | ● | ● | ● | — | ● | — | ● | ● | — |
| E02 Child protection escalation | ● | ● | ● | ● | — | ○ | — | ● | — | ● | — | — |
| E03 Candy emotional context | ● | — | ● | ● | — | ○ | — | ● | — | ● | — | — |
| E04 Agrobot sensor failure | ● | ● | ● | ● | ● | ● | ● | ● | — | ● | — | ● |
| Comparison | ● | ● | ● | ● | ● | ● | ● | ● | — | ● | ● | ● |

## Coverage summary

| Capability | Primary notebooks | Extension notebooks | Coverage note |
|---|---|---|---|
| Normative reasoning | C01–C11 | E01–E04 | All scenarios use `compute_jiminy` and actual parsed norms. |
| Stakeholder authority | C01, C02, C03, C04, C07, C10, C11 | E01, E02, E04 | Missing authority is `UNAVAILABLE`; no fabricated zero. |
| Contrariety/conflict | C01–C11 | E01–E04 | Actual declared edges are shown; asymmetries documented. |
| ASPIC+ argumentation | C01–C11 | E01–E04 | Actual adapter, attacks, defeats and grounded acceptance. |
| Causal reasoning | C10, C11 | E01, E04 | Derived deterministic models; no probabilities. |
| Decision-making | C10, C11 | E01, E04 | Actual `DecisionEngine`; policy and risk are explicit. |
| Runtime reasoning | C11 | E04 | Observation quality and coordinator statuses. |
| Explainability | C01–C11 | E01–E04 | `Jiminy.explain` and `build_decision_explanation`. |
| Accountability | — | — | Not demonstrated by this extension; Phase VI-C flagship covers it. |
| Visualization | C01–C11 | E01–E04 | Unified visualization API; 89 generated SVG assets. |
| Counterfactual reasoning | — | E01 | Actual `CausalModel.counterfactual`; unique results asserted. |
| Observation quality | — | E04 | `KNOWN`, `UNKNOWN`, `UNCERTAIN`, `CONFLICTING`, `STALE`, `UNAVAILABLE`, `INVALID`. |

## Validation evidence

- Scenario gallery: **16/16 verified**, 0 failed, 565 cells (213 code), 29.65 s.
- Full notebook suite: **40/40 verified**, 0 failed, 1289 cells (409 code),
  136.91 s.
- Regression suite: **553 passed**.
- Raw evidence: `experiments/reproducibility/scenario_validation.json`,
  `experiments/reproducibility/notebook_validation.json`.

## Unsupported capabilities

- No source scenario has a causal model, candidate actions or outcome variable;
  causal and decision results are limited to documented derived scenarios.
- No source scenario uses probabilistic uncertainty; E04 uses qualitative
  observation quality.
- Accountability is not re-demonstrated in this extension; the Phase VI-C
  flagship notebook remains the accountability reference.
- No ROS 2 dependency, no real robot experiment and no safety guarantee are
  claimed.
