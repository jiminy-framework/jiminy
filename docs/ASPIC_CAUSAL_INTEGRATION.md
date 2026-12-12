# ASPIC+ and Causal Reasoning Integration

> This document describes how the optional causal subsystem
> (`jiminy/causal/`) is connected to the ASPIC+ subsystem
> (`jiminy/aspic/`). The two paradigms remain formally independent. No
> equivalence theorem is claimed, and argument acceptance is not proof of
> causation.

## 1. Purpose and boundaries

The causal subsystem computes structural causal queries over finite
deterministic SCMs. ASPIC+ computes structured argumentation over a knowledge
base with strict and defeasible rules and preferences. The bridge lets causal
**results** be argued about, without turning inference rules into causal
mechanisms.

Preserved distinctions:

| Concept | Paradigm | Not to be confused with |
|---|---|---|
| Structural equation | Causal | Logical inference rule |
| Causal mechanism | Causal | Defeasible rule |
| Causal dependency | Causal | Argumentative attack |
| Causal claim | Argumentative conclusion | Causal mechanism |
| Argument acceptance | Argumentation | Proof of causation |
| Normative rule | JIMINY norms | Causal mechanism |

## 2. Causal claims

`jiminy.causal.aspic_bridge.CausalClaim` represents one query result:

- `observed`: the value of a variable in the actual world;
- `intervention`: the value after `do(interventions)`;
- `counterfactual`: the value(s) under a counterfactual query;
- `cause`: a minimal actual cause set of an outcome.

Each claim has a deterministic `claim_id`, a distinct literal
`causal:<kind>:<variable>=<value>[@context]`, the model hash and the evidence
used (world, observations, intervention, exogenous context).

`claims_from_model` builds claims from a model and a context:

```python
from jiminy.causal.aspic_bridge import claims_from_model, claims_to_aspic_theory
from jiminy.causal.model import CausalModel, StructuralEquation, Variable

model = CausalModel(
    [
        Variable("L", (0, 1), exogenous=True),
        Variable("M", (0, 1), exogenous=True),
        Variable("F", (0, 1)),
    ],
    [StructuralEquation("F", ("L", "M"), expression="L or M")],
)

claims = claims_from_model(
    model,
    {"L": 1, "M": 1},
    variables=["F"],
    interventions={"L": 0},
    observations={"L": 1, "M": 1, "F": 1},
    include_causes_for="F",
)
theory = claims_to_aspic_theory(claims)
```

## 3. Encoding in ASPIC+

Each claim becomes:

1. an evidence axiom `causal_evidence:<claim_id>`;
2. a defeasible rule `causal_rule_<i>: causal_evidence:<claim_id> => <literal>`.

This encodes the claim as a defeasible argumentative conclusion supported by
evidence. It does not assert that the causal model is logically true, nor that
the inference rule is a causal mechanism.

### 3.1 Competing claims and contrariness

Observed/intervention/counterfactual claims about the same variable with
different values are made **contrary** (symmetric). The ASPIC+ attack direction
is `Conc(A) ∈ \overline{phi}`: a pair `(a, b)` in `Contrariness` means `a` is a
contrary of `b`. The bridge adds both directions, so each competing claim can
attack the other.

Cause claims are **complementary**: several causes can coexist. They are not
made contrary to each other.

### 3.2 Cause claims

A cause claim's literal is
`causal:cause:<outcome>=<var=value,...>@<outcome_value>`, with evidence
containing the cause set and per-variable responsibility. It is a defeasible
claim about causation, not a causal mechanism and not a normative conclusion.

### 3.3 Alternative interventions

Intervention claims are indexed by their hypothetical context
(`@do_<assignments>`). Claims about the same variable under *different*
interventions are distinct hypotheticals: they may all hold and are **not**
made contrary. Only claims in the same context with different values compete.
This lets an ASPIC+ theory contain arguments supporting several alternative
interventions (for example braking vs. repairing a sensor) without treating
them as contradictory factual claims.

```python
claims = []
for intervention in ({"brake": 1}, {"sensor_ok": 1}):
    claims += claims_from_model(
        model, exogenous, variables=["collision"], interventions=intervention
    )
theory = claims_to_aspic_theory(claims)
```

## 4. Merging with a JIMINY theory

`merge_theories(first, second)` unions knowledge bases, rules, contrariness and
preferences. Rule-name collisions are resolved by suffixing, and second-theory
rule preferences are remapped to the renamed rules. The merge is an engineering
operation; it does not claim that the merged theory preserves the semantics of
either input.

```python
from jiminy.aspic.integration import from_jiminy
from jiminy.causal.aspic_bridge import merge_theories

normative = from_jiminy(jim, {"danger=1", "moving=1"})
merged = merge_theories(normative, theory)
```

## 5. Worked example

For the forest fire model with `L = M = 1`, `F = 1`:

- observed claim: `causal:observed:F=1`;
- intervention claim: `do(L=0)` gives `F=1`;
- counterfactual claim: under the observations, `do(L=0)` gives `F=1`;
- cause claims: `L=1` and `M=1` are causes, each with responsibility `1/2`.

The ASPIC+ theory contains evidence axioms and defeasible rules for each claim.
Because the observed, intervention and counterfactual values agree (`F=1`), they
are not forced into conflict. If a competing claim had a different value, the
contrariness relation would let the arguments attack each other, and the
selected ASPIC+ semantics would decide acceptance. That decision is
**argumentative**, not causal: it does not change the structural causal result.

## 6. Normative integration

Causal results can inform normative evaluation, but the two steps are separate:

1. `evaluate_action` applies an action as an intervention and computes the
   predicted world;
2. the predicted world is mapped to JIMINY facts and evaluated by the JIMINY
   engine.

`accountability_report` combines causal responsibility, norm statuses,
stakeholders and ranked actions. Causal responsibility is explicitly not moral,
legal or institutional responsibility.

## 7. Assumptions and limitations

- Causal claims are defeasible argumentative conclusions; acceptance is not
  proof of causation.
- The bridge is a pragmatic encoding; no formal correspondence is claimed.
- Cause claims are complementary; competing-value claims are contrary.
- The merge is syntactic and may change the semantics of the inputs.
- The causal model is finite, deterministic and acyclic.
- Responsibility and blame inherit the assumptions of the causal model.
- The integration does not model temporal or probabilistic causation.

## 8. API summary

| Function | Purpose |
|---|---|
| `causal_literal(kind, variable, value, context)` | Build a distinct literal |
| `claims_from_model(...)` | Build claims from observed/interventional/counterfactual/causal queries |
| `claims_to_aspic_theory(claims, ...)` | Encode claims as an ASPIC+ theory |
| `merge_theories(first, second)` | Merge two theories with preference remapping |

## 9. Argumentative vs structural counterfactuals

ASPIC+ premise/rule removal (`aspic.explanations.sensitivity_analysis`) and
structural causal counterfactuals (`CausalModel.counterfactual`) are distinct:
the former removes premises or rules, the latter applies the `do`-operator to
structural equations. They are kept separate and no composition API is provided.
The formal comparison, the conditions under which composition could be
justified (as hypotheses) and the reasons for not implementing it are documented
in [`ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`](ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md).

## 10. Validation

- `tests/test_causal_integration.py::test_causal_claims_to_aspic`
- `tests/test_causal_integration.py::test_causal_theory_merges_with_jiminy_theory`
- `tests/test_causal_integration.py::test_merge_theories_remaps_second_rule_preferences`
- `tests/test_causal_integration.py::test_accountability_report_separates_causal_and_normative`

These tests check that causal claims become arguable ASPIC+ conclusions, that
cause claims are complementary, that merging preserves both sources, and that
causal and normative results remain separated.
