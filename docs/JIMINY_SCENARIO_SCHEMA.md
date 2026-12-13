# JIMINY Scenario Schema (v1.0)

> Phase V §8. Scenario files are versioned, machine-readable and independent of
> the test suite. The implementation lives in `jiminy/scenario/`.

## 1. Versioning

- `SCENARIO_SCHEMA_VERSION = "1.0"`.
- `SUPPORTED_SCENARIO_SCHEMA_VERSIONS = {"1.0"}`.
- Unknown versions are rejected by `validate_scenario` and
  `scenario_from_dict`.
- `scenario_json_schema()` returns a JSON-schema-like description of the
  format.

## 2. File format

Scenario files are YAML (or JSON) mappings with the following required keys:

| Key | Meaning |
|---|---|
| `schema_version` | `"1.0"` |
| `scenario_id` | stable identifier |
| `description` | human-readable description |
| `causal_model` | causal model mapping (see §3) |
| `norms` | list of norms (see §4) |
| `candidate_actions` | non-empty list of candidate actions |
| `outcome_variable` | must exist in the causal model |

Optional keys:

| Key | Meaning |
|---|---|
| `metadata` | `{simulated, author, tags}` |
| `context` | `{observations | exogenous}` mapping |
| `stakeholders` | `{name: {authority: number}}` |
| `preferences` | `{contrariness, base_priorities}` |
| `risk` | `{action_id: number}` (non-negative) |
| `policy` | `pareto_unique`, `lexicographic`, `abstain` |
| `expected` | expected decision/explanation/verification properties |

## 3. Causal model

The causal model uses the same mapping as `CausalModel.to_dict()`:

```yaml
causal_model:
  name: obstacle
  description: ''
  variables:
    - {name: obstacle, domain: [0, 1], exogenous: true}
    - {name: brake, domain: [0, 1], exogenous: false}
    - {name: collision, domain: [0, 1], exogenous: false}
  equations:
    - {target: brake, parents: [], expression: '0'}
    - {target: collision, parents: [brake, obstacle], expression: '(1 - brake) * obstacle'}
```

## 4. Norms

```yaml
norms:
  - id: n_stop
    body: ["danger=1"]
    head: "brake=1"
    tau: r          # c (constitutive), r (regulative), p (permissive)
    stakeholder: Safety
```

## 5. Candidate actions

```yaml
candidate_actions:
  - id: stop
    interventions: {brake: 1}
    description: apply the brake
```

## 6. Expected properties

```yaml
expected:
  decision: {selected: stop, abstained: false}
  verification: {all_verified: true}
  explanation: {verification_status: VERIFIED}
  reasoning: {simulated: true}
```

`compare_to_expected(record, expected)` checks these against the execution
record and reports the mismatches.

## 7. Persisted scenarios

The ten end-to-end scenarios are stored in `scenarios/phase_v/`:

1. `obstacle_avoidance`
2. `hri_handover`
3. `sensor_failure`
4. `conflicting_stakeholders`
5. `emergency_stop`
6. `conflicting_objectives`
7. `multiple_causes`
8. `preventive_intervention`
9. `norm_violation_without_harm`
10. `harm_without_norm_violation`

The files were exported once from the canonical scenario definitions and are now
independent of `tests/test_end_to_end_scenarios.py`.

## 8. API

```python
from jiminy.scenario import (
    load_scenario_file,
    run_scenario_file,
    generate_scenario_report,
    generate_all_scenario_reports,
    scenario_to_dict,
    scenario_from_dict,
    validate_scenario,
)

scenario = load_scenario_file("scenarios/phase_v/obstacle_avoidance.yaml")
record = run_scenario_file("scenarios/phase_v/obstacle_avoidance.yaml")
report = generate_scenario_report(scenario, "reports")
```

## 9. Reports

`generate_scenario_report` writes, under `<output_dir>/<scenario_id>/`:

- `result.json` (machine-readable execution record, labelled `simulated`);
- `report.md` (human-readable Markdown);
- `explanations.json` (versioned explanation records);
- `certificates.json`;
- `verification.json`;
- `accountability.json`;
- `counterfactual.json`;
- `graphs/` with DOT, JSON and Mermaid for all twelve views, plus SVG/PNG when
  Graphviz is available.

## 10. Validation rules

- Required keys and supported schema version.
- Causal model is valid (variables, equations, acyclicity).
- Norm `tau` is one of `c`, `r`, `p`; body is a list; head/stakeholder present.
- Candidate actions are non-empty, have non-empty unique ids and mapping
  interventions.
- Outcome variable exists in the model.
- Stakeholders/preferences/risk/policy have the expected types.
- Unknown versions, unknown outcome variables and duplicate action ids are
  rejected.

## 11. Non-claims

- Scenario outcomes are simulated; they are not empirical results.
- Expected properties describe the intended deterministic behaviour of the
  model, not a scientific claim.
- Scenario files do not encode a general semantics for the three paradigms.
