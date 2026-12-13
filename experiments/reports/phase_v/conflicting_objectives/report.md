# Scenario report — conflicting_objectives

> autonomous navigation under conflicting objectives

> **Simulated.** Outcomes in this report are model predictions labelled `simulated`; they are not real-world experimental results.

## Metadata

- Scenario schema version: `1.0`
- Causal model: `conflicting_objectives`
- Model hash: `M76947fc5aeb810625113f17d2c915f1d65aa6149`
- Outcome variable: `collision`

## Observations

- `obstacle=1`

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

- `brake`: {'obstacle': 1, 'brake': 1, 'collision': 0, 'delay': 1}
- `go`: {'obstacle': 1, 'brake': 0, 'collision': 1, 'delay': 0}

## Counterfactual analysis

- `brake`: {'values': [0], 'unique': True}
- `go`: {'values': [1], 'unique': True}

## Causal analysis

- Outcome: `collision=1`
- Responsibility: {'brake': 1.0, 'collision': 0.0, 'delay': 0.0, 'obstacle': 1.0}
- Cause: ['brake'] = [0]
- Cause: ['obstacle'] = [1]

## ASPIC+ argumentation

- Arguments: 16
- Attacks: 3
- Defeats: 2
- Skeptical conclusions: ['brake=0', 'causal:cause:collision=builtins.str_%22list%5Btuple%28%27brake%27%2C0%29%5D%22@1', 'causal:cause:collision=builtins.str_%22list%5Btuple%28%27obstacle%27%2C1%29%5D%22@1', 'causal:counterfactual:collision=0@cf%3Adict%257B%2527interventions%2527%253Adict%257B%2527brake%2527%253A1%257D%252C%2527observations%2527%253Adict%257B%2527brake%2527%253A0%252C%2527collision%2527%253A1%252C%2527delay%2527%253A0%252C%2527obstacle%2527%253A1%257D%257D', 'causal:intervention:collision=0@do%3Adict%257B%2527brake%2527%253A1%257D', 'causal:observed:collision=1', 'causal_evidence:C11f8fb6d0fae', 'causal_evidence:C3cc018e0a59f', 'causal_evidence:Cbc3b48dea570', 'causal_evidence:Cd0af577fba18', 'causal_evidence:Ce1d172b47c45', 'collision=1', 'delay=0', 'obstacle=1']
- **Note:** Argument acceptance is not proof of causation.

## Explanations

### Accountability (`acc-ce11bcc591ed8567`)

- Question: What was done, why, and can the record be replayed?
- Answer: Accountability record for decision conflicting_objectives:decision with action {'brake': 1}; replay verified.
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Argumentative (`arg-ee104b23397f4d2b`)

- Question: Which arguments support or attack the selected action?
- Answer: The ASPIC+ theory exposes the support, attack and defeat structure; acceptance is not proof of causation.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Causal (`cau-8f8f01e5bc5d763f`)

- Question: Why did collision=1 occur?
- Answer: The observed outcome collision=1 is explained by the actual cause(s): brake=0; obstacle=1.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Contrastive (`con-5180d54c30039a9a`)

- Question: Why was brake selected rather than the alternatives?
- Answer: selected by explicit decision policy
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Counterfactual (`cou-60217e41be79e5e6`)

- Question: What would collision be if the intervention {'brake': 1} were applied?
- Answer: Under the counterfactual intervention {'brake': 1}, the query collision would take value(s) 0.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Decision (`dec-c5d10db4654520b6`)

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

- Decision id: `conflicting_objectives:decision`
- Event id: `conflicting_objectives:event`
- Agent id: `conflicting_objectives:agent`
- Model hash: `M76947fc5aeb810625113f17d2c915f1d65aa6149`

## Graphs

- `accountability_provenance`: `experiments/reports/phase_v/conflicting_objectives/graphs/accountability_provenance.dot`
- `argument_acceptance`: `experiments/reports/phase_v/conflicting_objectives/graphs/argument_acceptance.dot`
- `aspic_argument_construction`: `experiments/reports/phase_v/conflicting_objectives/graphs/aspic_argument_construction.dot`
- `attack_graph`: `experiments/reports/phase_v/conflicting_objectives/graphs/attack_graph.dot`
- `counterfactual_comparison`: `experiments/reports/phase_v/conflicting_objectives/graphs/counterfactual_comparison.dot`
- `decision_justification`: `experiments/reports/phase_v/conflicting_objectives/graphs/decision_justification.dot`
- `defeat_graph`: `experiments/reports/phase_v/conflicting_objectives/graphs/defeat_graph.dot`
- `integrated_explanation`: `experiments/reports/phase_v/conflicting_objectives/graphs/integrated_explanation.dot`
- `intervention`: `experiments/reports/phase_v/conflicting_objectives/graphs/intervention.dot`
- `normative_reasoning`: `experiments/reports/phase_v/conflicting_objectives/graphs/normative_reasoning.dot`
- `stakeholder_preference`: `experiments/reports/phase_v/conflicting_objectives/graphs/stakeholder_preference.dot`
- `structural_causal`: `experiments/reports/phase_v/conflicting_objectives/graphs/structural_causal.dot`

