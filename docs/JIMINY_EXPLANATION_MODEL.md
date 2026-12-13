# JIMINY Explanation Model

> Phase IV §9. This document specifies the structured explanation format and the
> separation between explanation generation and verification. It does not claim
> real-world causal validity; explanations are model-relative.

## 1. Explanation kinds

| Kind | Question answered | Implementation |
|---|---|---|
| Logical | Which facts/rules derive the conclusion? | JIMINY derivation trace (`engine.explain`, `engine.explain_causal`) |
| Argumentative | Which arguments support/attack the conclusion? | `aspic.explanations.explain_conclusion` |
| Normative | Which norms apply, are activated or violated? | `causal.normative.NormStatus` |
| Causal | What caused the observed outcome? | `causal.causes.causal_explanation` |
| Counterfactual | What would have happened under another action? | `CausalModel.counterfactual`; coordinated query |
| Contrastive | Why A rather than B? | decision engine ranked candidates + criteria |

## 2. Structured format

A unified explanation record has these fields (only the relevant ones are
populated per kind):

```json
{
  "kind": "causal|argumentative|normative|logical|counterfactual|contrastive",
  "subject": {"decision_id": "...", "action": {...}},
  "answer": {...},
  "evidence": {...},
  "assumptions": ["..."],
  "model_hash": "...",
  "predicted_vs_observed": {"predicted": {...}, "observed": {...}},
  "verification": {"status": "VERIFIED|FAILED|UNVERIFIED", "checks": {...}}
}
```

## 3. Required questions

| Question | Where answered |
|---|---|
| Why was action A selected? | `Decision.reason`, `Decision.provenance` |
| Why was action B rejected? | `Decision.ranked`, criteria comparison |
| Which norms influenced the decision? | `ActionResult.norm_statuses` |
| Which arguments supported/attacked the decision? | ASPIC+ explanation |
| What consequences were predicted? | `ActionResult.causal_outcomes` |
| What caused the observed outcome? | `causal_explanation` |
| What would have happened under another action? | counterfactual query |
| Which changes could have altered the decision? | argumentative sensitivity; causal sensitivity |
| Which assumptions limit the explanation? | `assumptions` list |

## 4. Generation versus verification

- **Generation** produces an explanation from a model/theory.
- **Verification** recomputes the claimed values from the model/theory; it does
  **not** trust a claimed `verified` flag.

| Layer | Generator | Verifier |
|---|---|---|
| ASPIC+ | `explain_conclusion` | `verify_explanation` |
| Causal | `causal_explanation` | `verify_causal_explanation` |
| Decision | `Decision.provenance` | `replay_decision` |
| Accountability | `decision_provenance` | `AuditTrail.verify_chain` + replay |

**Independence caveat.** Verification is recomputation-based: it calls the same
implementation it checks. External agreement comes from differential tests
(`tests/reference_semantics.py`, `tests/reference_causation.py`).

## 5. Predicted versus observed

Predicted consequences come from the causal model under an intervention.
Observed consequences are recorded separately in provenance
(`observed_outcomes`) and are **not** produced by the model. The replay checks
the predicted world; it does not assert that the observed outcome occurred.

## 6. Model-relative correctness versus real-world validity

An explanation is correct **relative to the model and observations**. It is not
a claim about the real world. This distinction is explicit in every causal
explanation (`assumptions`) and in the HRI protocol.

## 7. Contrastive explanations

The decision engine supplies the material for contrastive explanations: the
ranked candidates, their criteria and the Pareto frontier. A contrastive
explanation answers "why A rather than B?" by comparing criteria, not by
inventing a causal claim.

## 8. Limitations

- The unified schema is an envelope plus typed payloads; it does not translate
  argumentative explanations into causal ones (or vice versa).
- Narrative rendering is human-readable but not independently verified.
- No natural-language generation beyond templates.
- Completeness/minimality indicators are bounded by the underlying search.

## 9. Verification checklist

- ASPIC+ explanation verification: `tests/test_aspic_explanation_verification.py`.
- Causal explanation verification: `tests/test_causal_verification.py`.
- Decision replay: `tests/test_decision_replay.py`.
- Audit chain: `tests/test_causal_integration.py::test_audit_trail_serialization`.
- Unified schema round-trip, validation, migration and verification:
  `tests/test_explanation_schema.py`.

## 10. Phase V unified explanation layer

Phase V implements the previously pending unified serializer in
`jiminy/explanation/`:

- **Representation** (`schema.py`): a versioned envelope (`schema_version
  "1.0"`) with the eight explanation kinds and typed payloads
  (`LogicalPayload`, `NormativePayload`, `ArgumentativePayload`,
  `CausalPayload`, `CounterfactualPayload`, `ContrastivePayload`,
  `DecisionPayload`, `AccountabilityPayload`).
- **Generation** (`builders.py`): adapters from the existing engines.
- **Verification** (`verification.py`): structural checks, identifier and
  answer-hash integrity, and delegation to the independent causal verifier.
- **Rendering** (`rendering.py`): Markdown and plain text.
- **Migration** (`migration.py`): wraps legacy dictionaries non-destructively.

Attacks and defeats remain separate fields; causal claims are not treated as
proof of causation. The full specification is in
`JIMINY_EXPLANATION_SCHEMA.md`.
