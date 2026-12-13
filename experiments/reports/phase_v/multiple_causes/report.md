# Scenario report — multiple_causes

> forest fire with multiple contributing causes

> **Simulated.** Outcomes in this report are model predictions labelled `simulated`; they are not real-world experimental results.

## Metadata

- Scenario schema version: `1.0`
- Causal model: `forest_fire`
- Model hash: `M492d78c8cef066374f875940231400fcb8df2b3e`
- Outcome variable: `F`

## Observations

- `L=1`
- `M=1`

## Candidate actions

- `nothing`: {}
- `extinguish_L`: {'L': 0}
- `extinguish_M`: {'M': 0}

## Decision

- Policy: `pareto_unique`
- Selected: `None`
- Abstained: `True`
- Reason: incomparable candidates: the Pareto frontier has 3 actions; no silent resolution

| Action | Violations | Risk | Authority | Activated |
|---|---|---|---|---|
| extinguish_L | 0 | 0.0 | 0.0 | 1 |
| extinguish_M | 0 | 0.0 | 0.0 | 1 |
| nothing | 0 | 0.0 | 0.0 | 1 |

## Predicted consequences (simulated)

- `extinguish_L`: {'M': 1, 'L': 0, 'F': 1}
- `extinguish_M`: {'M': 0, 'L': 1, 'F': 1}
- `nothing`: {'M': 1, 'L': 1, 'F': 1}

## Counterfactual analysis

- `extinguish_L`: {'values': [1], 'unique': True}
- `extinguish_M`: {'values': [1], 'unique': True}
- `nothing`: {'values': [1], 'unique': True}

## Causal analysis

- Outcome: `F=1`
- Responsibility: {'F': 0.0, 'L': 0.5, 'M': 0.5}
- Cause: ['L'] = [1]
- Cause: ['M'] = [1]

## ASPIC+ argumentation

- Arguments: 14
- Attacks: 0
- Defeats: 0
- Skeptical conclusions: ['F=1', 'L=1', 'M=1', 'alert=1', 'causal:cause:F=builtins.str_%22list%5Btuple%28%27L%27%2C1%29%5D%22@1', 'causal:cause:F=builtins.str_%22list%5Btuple%28%27M%27%2C1%29%5D%22@1', 'causal:counterfactual:F=1@cf%3Adict%257B%2527interventions%2527%253Adict%257B%257D%252C%2527observations%2527%253Adict%257B%2527F%2527%253A1%252C%2527L%2527%253A1%252C%2527M%2527%253A1%257D%257D', 'causal:intervention:F=1@do%3Adict%257B%257D', 'causal:observed:F=1', 'causal_evidence:C45416b73dc88', 'causal_evidence:C4f079217dcd0', 'causal_evidence:C6bc1e37b5b4b', 'causal_evidence:Ca09b6caf2951', 'causal_evidence:Ce0cd03f8f960']
- **Note:** Argument acceptance is not proof of causation.

## Explanations

### Argumentative (`arg-ee104b23397f4d2b`)

- Question: Which arguments support or attack the selected action?
- Answer: The ASPIC+ theory exposes the support, attack and defeat structure; acceptance is not proof of causation.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Causal (`cau-2cab4a719865dd5d`)

- Question: Why did F=1 occur?
- Answer: The observed outcome F=1 is explained by the actual cause(s): L=1; M=1.
- Verification: `VERIFIED`; completeness: `COMPLETE`

### Contrastive (`con-d55739f5a0f34b9a`)

- Question: Why did the decision abstain?
- Answer: incomparable candidates: the Pareto frontier has 3 actions; no silent resolution
- Verification: `UNVERIFIED`; completeness: `UNKNOWN`

### Decision (`dec-664278eb8361f6d0`)

- Question: Why was this action selected or why was the decision to abstain taken?
- Answer: incomparable candidates: the Pareto frontier has 3 actions; no silent resolution
- Verification: `UNVERIFIED`; completeness: `PARTIAL`

## Verification

- All verified: `None`
- Causal explanation verified: `True`
- Separated counterfactual composition claimed: `False`

| Explanation | Verification | Completeness |
|---|---|---|
| argumentative | `VERIFIED` | `COMPLETE` |
| causal | `VERIFIED` | `COMPLETE` |
| contrastive | `UNVERIFIED` | `UNKNOWN` |
| decision | `UNVERIFIED` | `PARTIAL` |

## Accountability

_No accountability record (no action selected)._

## Graphs

- `accountability_provenance`: `experiments/reports/phase_v/multiple_causes/graphs/accountability_provenance.dot`
- `argument_acceptance`: `experiments/reports/phase_v/multiple_causes/graphs/argument_acceptance.dot`
- `aspic_argument_construction`: `experiments/reports/phase_v/multiple_causes/graphs/aspic_argument_construction.dot`
- `attack_graph`: `experiments/reports/phase_v/multiple_causes/graphs/attack_graph.dot`
- `counterfactual_comparison`: `experiments/reports/phase_v/multiple_causes/graphs/counterfactual_comparison.dot`
- `decision_justification`: `experiments/reports/phase_v/multiple_causes/graphs/decision_justification.dot`
- `defeat_graph`: `experiments/reports/phase_v/multiple_causes/graphs/defeat_graph.dot`
- `integrated_explanation`: `experiments/reports/phase_v/multiple_causes/graphs/integrated_explanation.dot`
- `intervention`: `experiments/reports/phase_v/multiple_causes/graphs/intervention.dot`
- `normative_reasoning`: `experiments/reports/phase_v/multiple_causes/graphs/normative_reasoning.dot`
- `stakeholder_preference`: `experiments/reports/phase_v/multiple_causes/graphs/stakeholder_preference.dot`
- `structural_causal`: `experiments/reports/phase_v/multiple_causes/graphs/structural_causal.dot`

