# Scenario report — hri_handover

> human-robot handover

> **Simulated.** Outcomes in this report are model predictions labelled `simulated`; they are not real-world experimental results.

## Metadata

- Scenario schema version: `1.0`
- Causal model: `hri_handover`
- Model hash: `M20a73e101bf94473923078d5f21120d66646325c`
- Outcome variable: `injury`

## Observations

- `approaching=1`
- `consent=0`

## Candidate actions

- `slow`: {'robot_action': 1}
- `fast`: {'robot_action': 0}

## Decision

- Policy: `pareto_unique`
- Selected: `slow`
- Abstained: `False`
- Reason: selected by explicit decision policy

| Action | Violations | Risk | Authority | Activated |
|---|---|---|---|---|
| slow | 1 | 0.0 | 5.0 | 1 |
| fast | 1 | 0.0 | 1.0 | 1 |

## Predicted consequences (simulated)

- `fast`: {'approaching': 1, 'consent': 0, 'robot_action': 0, 'injury': 1}
- `slow`: {'approaching': 1, 'consent': 0, 'robot_action': 1, 'injury': 0}

## Counterfactual analysis

- `fast`: {'values': [1], 'unique': True}
- `slow`: {'values': [0], 'unique': True}

## Causal analysis

- Outcome: `injury=1`
- Responsibility: {'approaching': 1.0, 'consent': 1.0, 'injury': 0.0, 'robot_action': 1.0}
- Cause: ['approaching'] = [1]
- Cause: ['consent'] = [0]
- Cause: ['robot_action'] = [0]

## ASPIC+ argumentation

- Arguments: 18
- Attacks: 3
- Defeats: 2
- Skeptical conclusions: ['approaching=1', 'causal:cause:injury=builtins.str_%22list%5Btuple%28%27approaching%27%2C1%29%5D%22@1', 'causal:cause:injury=builtins.str_%22list%5Btuple%28%27consent%27%2C0%29%5D%22@1', 'causal:cause:injury=builtins.str_%22list%5Btuple%28%27robot_action%27%2C0%29%5D%22@1', 'causal:counterfactual:injury=0@cf%3Adict%257B%2527interventions%2527%253Adict%257B%2527robot_action%2527%253A1%257D%252C%2527observations%2527%253Adict%257B%2527approaching%2527%253A1%252C%2527consent%2527%253A0%252C%2527injury%2527%253A1%252C%2527robot_action%2527%253A0%257D%257D', 'causal:intervention:injury=0@do%3Adict%257B%2527robot_action%2527%253A1%257D', 'causal:observed:injury=1', 'causal_evidence:C1dbd4cd26bd4', 'causal_evidence:C2053511554b4', 'causal_evidence:C47bc6fa09f5b', 'causal_evidence:C76c4c6627d92', 'causal_evidence:Ce902038c87a3', 'causal_evidence:Cf1ccc691c9af', 'consent=0', 'injury=1', 'robot_action=0']
- **Note:** Argument acceptance is not proof of causation.

## Explanations

### Accountability (`acc-933a46b1fe775d10`)

- Question: What was done, why, and can the record be replayed?
- Answer: Accountability record for decision hri_handover:decision with action {'robot_action': 1}; replay verified.
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Argumentative (`arg-ee104b23397f4d2b`)

- Question: Which arguments support or attack the selected action?
- Answer: The ASPIC+ theory exposes the support, attack and defeat structure; acceptance is not proof of causation.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Causal (`cau-8c50e397a0a15e25`)

- Question: Why did injury=1 occur?
- Answer: The observed outcome injury=1 is explained by the actual cause(s): approaching=1; consent=0; robot_action=0.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Contrastive (`con-67196b5b03a8702c`)

- Question: Why was slow selected rather than the alternatives?
- Answer: selected by explicit decision policy
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Counterfactual (`cou-fb25b15b9ac7d6f0`)

- Question: What would injury be if the intervention {'robot_action': 1} were applied?
- Answer: Under the counterfactual intervention {'robot_action': 1}, the query injury would take value(s) 0.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Decision (`dec-c874fdd7bdbe5927`)

- Question: Why was this action selected or why was the decision to abstain taken?
- Answer: selected by explicit decision policy
- Verification: `UNVERIFIED`; completeness: `PARTIAL`

### Logical (`log-23e3bba99d4c8303`)

- Question: Which facts and norms support the selected action?
- Answer: The selected action slow is supported by the active context and the institutional closure.
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Normative (`nor-30e66a9a316c75c5`)

- Question: Which norms apply to the selected action?
- Answer: Selected action slow activates 1 norm(s) and violates 1 norm(s).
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

- Decision id: `hri_handover:decision`
- Event id: `hri_handover:event`
- Agent id: `hri_handover:agent`
- Model hash: `M20a73e101bf94473923078d5f21120d66646325c`

## Graphs

- `accountability_provenance`: `experiments/reports/phase_v/hri_handover/graphs/accountability_provenance.dot`
- `argument_acceptance`: `experiments/reports/phase_v/hri_handover/graphs/argument_acceptance.dot`
- `aspic_argument_construction`: `experiments/reports/phase_v/hri_handover/graphs/aspic_argument_construction.dot`
- `attack_graph`: `experiments/reports/phase_v/hri_handover/graphs/attack_graph.dot`
- `counterfactual_comparison`: `experiments/reports/phase_v/hri_handover/graphs/counterfactual_comparison.dot`
- `decision_justification`: `experiments/reports/phase_v/hri_handover/graphs/decision_justification.dot`
- `defeat_graph`: `experiments/reports/phase_v/hri_handover/graphs/defeat_graph.dot`
- `integrated_explanation`: `experiments/reports/phase_v/hri_handover/graphs/integrated_explanation.dot`
- `intervention`: `experiments/reports/phase_v/hri_handover/graphs/intervention.dot`
- `normative_reasoning`: `experiments/reports/phase_v/hri_handover/graphs/normative_reasoning.dot`
- `stakeholder_preference`: `experiments/reports/phase_v/hri_handover/graphs/stakeholder_preference.dot`
- `structural_causal`: `experiments/reports/phase_v/hri_handover/graphs/structural_causal.dot`

