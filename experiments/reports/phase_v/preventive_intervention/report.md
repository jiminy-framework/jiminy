# Scenario report — preventive_intervention

> preventive braking intervention

> **Simulated.** Outcomes in this report are model predictions labelled `simulated`; they are not real-world experimental results.

## Metadata

- Scenario schema version: `1.0`
- Causal model: `obstacle`
- Model hash: `Ma06dc34770ce74065cb6b5e65c49278e00e19d36`
- Outcome variable: `collision`

## Observations

- `obstacle=1`
- `sensor_ok=1`

## Candidate actions

- `brake`: {'brake': 1}
- `go`: {'brake': 0}

## Decision

- Policy: `pareto_unique`
- Selected: `brake`
- Abstained: `False`
- Reason: selected by explicit decision policy

| Action | Violations | Risk | Authority | Activated |
|---|---|---|---|---|
| brake | 1 | 0.0 | 5.0 | 1 |
| go | 1 | 0.0 | 1.0 | 1 |

## Predicted consequences (simulated)

- `brake`: {'obstacle': 1, 'sensor_ok': 1, 'brake': 1, 'danger': 1, 'collision': 0}
- `go`: {'obstacle': 1, 'sensor_ok': 1, 'brake': 0, 'danger': 1, 'collision': 1}

## Counterfactual analysis

- `brake`: {'values': [0], 'unique': True}
- `go`: {'values': [1], 'unique': True}

## Causal analysis

- Outcome: `collision=1`
- Responsibility: {'brake': 1.0, 'collision': 0.0, 'danger': 1.0, 'obstacle': 1.0, 'sensor_ok': 1.0}
- Cause: ['brake'] = [0]
- Cause: ['danger'] = [1]
- Cause: ['obstacle'] = [1]
- Cause: ['sensor_ok'] = [1]

## ASPIC+ argumentation

- Arguments: 21
- Attacks: 3
- Defeats: 2
- Skeptical conclusions: ['brake=0', 'causal:cause:collision=builtins.str_%22list%5Btuple%28%27brake%27%2C0%29%5D%22@1', 'causal:cause:collision=builtins.str_%22list%5Btuple%28%27danger%27%2C1%29%5D%22@1', 'causal:cause:collision=builtins.str_%22list%5Btuple%28%27obstacle%27%2C1%29%5D%22@1', 'causal:cause:collision=builtins.str_%22list%5Btuple%28%27sensor_ok%27%2C1%29%5D%22@1', 'causal:counterfactual:collision=0@cf%3Adict%257B%2527interventions%2527%253Adict%257B%2527brake%2527%253A1%257D%252C%2527observations%2527%253Adict%257B%2527brake%2527%253A0%252C%2527collision%2527%253A1%252C%2527danger%2527%253A1%252C%2527obstacle%2527%253A1%252C%2527sensor_ok%2527%253A1%257D%257D', 'causal:intervention:collision=0@do%3Adict%257B%2527brake%2527%253A1%257D', 'causal:observed:collision=1', 'causal_evidence:C0b29a4470520', 'causal_evidence:C1659ff41a586', 'causal_evidence:C28a2abec0185', 'causal_evidence:C6da24a434930', 'causal_evidence:C79bba996e200', 'causal_evidence:C8ada8cda228d', 'causal_evidence:Ca01aeb51260c', 'collision=1', 'danger=1', 'obstacle=1', 'sensor_ok=1']
- **Note:** Argument acceptance is not proof of causation.

## Explanations

### Accountability (`acc-9c7c48279464900a`)

- Question: What was done, why, and can the record be replayed?
- Answer: Accountability record for decision preventive_intervention:decision with action {'brake': 1}; replay verified.
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Argumentative (`arg-ee104b23397f4d2b`)

- Question: Which arguments support or attack the selected action?
- Answer: The ASPIC+ theory exposes the support, attack and defeat structure; acceptance is not proof of causation.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Causal (`cau-fc4f3d288cc11e70`)

- Question: Why did collision=1 occur?
- Answer: The observed outcome collision=1 is explained by the actual cause(s): brake=0; danger=1; obstacle=1; sensor_ok=1.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Contrastive (`con-5180d54c30039a9a`)

- Question: Why was brake selected rather than the alternatives?
- Answer: selected by explicit decision policy
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Counterfactual (`cou-6c008a0879d9340d`)

- Question: What would collision be if the intervention {'brake': 1} were applied?
- Answer: Under the counterfactual intervention {'brake': 1}, the query collision would take value(s) 0.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Decision (`dec-af7b98bd86ddb6ff`)

- Question: Why was this action selected or why was the decision to abstain taken?
- Answer: selected by explicit decision policy
- Verification: `UNVERIFIED`; completeness: `PARTIAL`

### Logical (`log-73f4c199ef8003b2`)

- Question: Which facts and norms support the selected action?
- Answer: The selected action brake is supported by the active context and the institutional closure.
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Normative (`nor-91c6d96b971a028a`)

- Question: Which norms apply to the selected action?
- Answer: Selected action brake activates 1 norm(s) and violates 1 norm(s).
- Verification: `UNVERIFIED`; completeness: `PARTIAL`

## Verification

- All verified: `None`
- Causal explanation verified: `True`
- Separated counterfactual composition claimed: `False`

| Explanation | Verification | Completeness |
|---|---|---|
| accountability | `UNVERIFIED` | `UNKNOWN` |
| argumentative | `VERIFIED` | `COMPLETE` |
| causal | `VERIFIED` | `COMPLETE` |
| contrastive | `UNVERIFIED` | `UNKNOWN` |
| counterfactual | `VERIFIED` | `COMPLETE` |
| decision | `UNVERIFIED` | `PARTIAL` |
| logical | `UNVERIFIED` | `UNKNOWN` |
| normative | `UNVERIFIED` | `PARTIAL` |

## Accountability

- Decision id: `preventive_intervention:decision`
- Event id: `preventive_intervention:event`
- Agent id: `preventive_intervention:agent`
- Model hash: `Ma06dc34770ce74065cb6b5e65c49278e00e19d36`

## Graphs

- `accountability_provenance`: `experiments/reports/phase_v/preventive_intervention/graphs/accountability_provenance.dot`
- `argument_acceptance`: `experiments/reports/phase_v/preventive_intervention/graphs/argument_acceptance.dot`
- `aspic_argument_construction`: `experiments/reports/phase_v/preventive_intervention/graphs/aspic_argument_construction.dot`
- `attack_graph`: `experiments/reports/phase_v/preventive_intervention/graphs/attack_graph.dot`
- `counterfactual_comparison`: `experiments/reports/phase_v/preventive_intervention/graphs/counterfactual_comparison.dot`
- `decision_justification`: `experiments/reports/phase_v/preventive_intervention/graphs/decision_justification.dot`
- `defeat_graph`: `experiments/reports/phase_v/preventive_intervention/graphs/defeat_graph.dot`
- `integrated_explanation`: `experiments/reports/phase_v/preventive_intervention/graphs/integrated_explanation.dot`
- `intervention`: `experiments/reports/phase_v/preventive_intervention/graphs/intervention.dot`
- `normative_reasoning`: `experiments/reports/phase_v/preventive_intervention/graphs/normative_reasoning.dot`
- `stakeholder_preference`: `experiments/reports/phase_v/preventive_intervention/graphs/stakeholder_preference.dot`
- `structural_causal`: `experiments/reports/phase_v/preventive_intervention/graphs/structural_causal.dot`

