# JIMINY Explanation Schema (v1.0)

> Phase V §4. This document specifies the versioned, machine-readable
> explanation schema implemented in `jiminy/explanation/`. It separates
> generation, representation, verification and rendering, and uses typed,
> explanation-specific payloads instead of forcing every explanation to
> populate every field.

## 1. Module layout

| Concern | Module |
|---|---|
| Representation (envelope, payloads, validation, JSON) | `jiminy/explanation/schema.py` |
| Generation (adapters from each engine) | `jiminy/explanation/builders.py` |
| Verification | `jiminy/explanation/verification.py` |
| Rendering | `jiminy/explanation/rendering.py` |
| Migration from legacy dictionaries | `jiminy/explanation/migration.py` |
| Public API | `jiminy/explanation/__init__.py` |

## 2. Versioning

- `SCHEMA_VERSION = "1.0"`.
- `SUPPORTED_SCHEMA_VERSIONS = {"1.0"}`.
- `Explanation.from_dict` and `Explanation.from_json` reject unsupported
  versions with `ExplanationSchemaError`.
- The version is carried in every serialized record as `schema_version`.

## 3. Explanation kinds

| Kind | Question answered | Reasoning engine |
|---|---|---|
| `logical` | Which facts/rules derive the conclusion? | JIMINY |
| `normative` | Which norms apply, are activated or violated? | JIMINY |
| `argumentative` | Which arguments support/attack/defeat the conclusion? | ASPIC+ |
| `causal` | What caused the observed outcome? | causal SCM |
| `counterfactual` | What would have happened under another intervention? | causal SCM |
| `contrastive` | Why A rather than B? | decision engine |
| `decision` | Why was this action selected or why abstain? | decision engine |
| `accountability` | What was done, why, and can it be replayed? | accountability layer |

## 4. Envelope fields

Every record carries the following fields. Fields not relevant to a kind remain
empty; they are never fabricated.

| Field | Meaning |
|---|---|
| `explanation_id` | deterministic content-addressed identifier (`<kind>-<16 hex>`) |
| `schema_version` | `"1.0"` |
| `explanation_type` | one of the eight kinds |
| `question` | the question answered |
| `answer` | the answer (human-readable, integrity-hashed) |
| `reasoning_engine` | `normative`, `aspic+`, `causal`, `decision`, `accountability` |
| `formal_semantics` | the formal semantics used |
| `context` | facts/observations/interventions relevant to the answer |
| `assumptions` | explicit assumptions and model-relative caveats |
| `evidence` | evidence records |
| `conclusions` | derived conclusions / cause assignments |
| `supporting_arguments` | supporting ASPIC+ arguments |
| `attacking_arguments` | attacking arguments (attacks, not defeats) |
| `defeats` | effective defeats |
| `applicable_norms` | norms applicable to the decision |
| `stakeholders` | stakeholders involved |
| `preferences` | preference/criteria information |
| `causal_mechanisms` | structural edges (`{source, target}`) |
| `interventions` | `do`-interventions |
| `counterfactual_outcomes` | counterfactual query and values |
| `provenance` | model hash, generator, answer hash, identifier seed |
| `certificates` | independently checkable certificates |
| `verification_status` | `VERIFIED`, `FAILED`, `UNVERIFIED`, `PARTIAL` |
| `completeness_status` | `COMPLETE`, `PARTIAL`, `UNKNOWN` |
| `limitations` | explicit limitations |
| `payload` | typed, kind-specific payload |

## 5. Typed payloads

| Kind | Payload class | Main fields |
|---|---|---|
| logical | `LogicalPayload` | `derivation_steps`, `rules`, `premises`, `conclusion` |
| normative | `NormativePayload` | `norm_statuses`, `obligations`, `permissions`, `prohibitions`, `violations`, `activated` |
| argumentative | `ArgumentativePayload` | `conclusion`, `argument_ids`, `attacks`, `defeats`, `acceptance`, `extensions` |
| causal | `CausalPayload` | `outcome_variable`, `outcome_value`, `causes`, `responsibility`, `minimal_explanations`, `model_hash`, `actual_world` |
| counterfactual | `CounterfactualPayload` | `query`, `observations`, `interventions`, `values`, `unique`, `comparison` |
| contrastive | `ContrastivePayload` | `chosen`, `alternatives`, `criteria`, `pareto_frontier`, `unresolved`, `reason` |
| decision | `DecisionPayload` | `policy`, `selected`, `selected_criteria`, `ranked`, `pareto_frontier`, `unresolved`, `abstained`, `reason`, `evidence` |
| accountability | `AccountabilityPayload` | `record`, `verification`, `replay` |

## 6. JSON example

```json
{
  "explanation_id": "cau-1f3c0b2a9d4e5f60",
  "schema_version": "1.0",
  "explanation_type": "causal",
  "question": "Why did collision=1 occur?",
  "answer": "The observed outcome collision=1 is explained by the actual cause(s): brake=0, danger=1.",
  "reasoning_engine": "causal",
  "formal_semantics": "finite deterministic structural causal model; Halpern–Pearl actual causation",
  "context": {"obstacle": 1, "sensor_ok": 1},
  "assumptions": ["finite deterministic acyclic causal model"],
  "evidence": [{"kind": "observation", "variable": "obstacle", "value": 1}],
  "conclusions": ["brake=0", "danger=1"],
  "causal_mechanisms": [{"source": "brake", "target": "collision"}],
  "provenance": {"model_hash": "M84a8...", "generator": "jiminy.causal.causes.causal_explanation"},
  "certificates": [],
  "verification_status": "VERIFIED",
  "completeness_status": "PARTIAL",
  "limitations": ["model-relative: correctness is relative to the causal model and observations"],
  "payload": {
    "outcome_variable": "collision",
    "outcome_value": 1,
    "causes": [],
    "responsibility": {"brake": 0.0, "danger": 1.0},
    "minimal_explanations": [],
    "model_hash": "M84a8...",
    "actual_world": {"obstacle": 1, "sensor_ok": 1, "brake": 0, "danger": 1, "collision": 1}
  }
}
```

## 7. Serialization and validation

```python
from jiminy.explanation import Explanation, verify_explanation_record

text = explanation.to_json()
restored = Explanation.from_json(text)          # validates schema version
data = explanation.to_dict()                    # plain JSON-safe mapping
assert Explanation.from_dict(data) == explanation
report = verify_explanation_record(restored, model=model)
```

`Explanation.validate()` checks identifier, schema version, type, question,
answer, statuses and payload shape. `to_dict()` recursively converts enums,
mappings, sequences and unsupported values (via `repr`) into JSON-safe data.

## 8. Generation

Builders adapt existing results without changing the engines:

- `build_logical_explanation`
- `build_normative_explanation`
- `build_argumentative_explanation`
- `build_causal_explanation`
- `build_counterfactual_explanation`
- `build_contrastive_explanation`
- `build_decision_explanation`
- `build_accountability_explanation`

Attacks and defeats remain separate fields; a causal claim is never treated as
proof of causation.

## 9. Verification

`verify_explanation_record(explanation, model=None, theory=None,
semantic_verifier=None)` performs:

1. structural validation;
2. identifier integrity (recomputes the deterministic id from content);
3. answer-hash integrity;
4. kind-specific checks (causal semantics via the independent causal verifier;
   decision policy presence; attack/defeat separation; accountability record);
5. optional semantic verifier callbacks.

It never trusts the record's own `verification_status`.

## 10. Rendering

`render_markdown` and `render_text` are presentation-only. Rendering does not
modify the record and is not an independently verified artefact.

## 11. Migration strategy

`migrate_legacy_explanation(legacy, kind=None)`:

- detects the legacy shape (causal, counterfactual, contrastive, decision,
  argumentative, normative, accountability) or accepts an explicit `kind`;
- wraps the legacy dictionary in the v1.0 envelope;
- preserves the original object under `payload["legacy"]`;
- records `provenance["migrated"] = True`;
- sets `verification_status = "UNVERIFIED"` (migration is not verification);
- is non-destructive (the original object is never rewritten).

Records that already carry `schema_version` are passed through
`Explanation.from_dict`.

## 12. Limitations

- The schema is a common envelope plus typed payloads; it does **not** force a
  common formal semantics across paradigms.
- Causal explanations remain model-relative.
- Completeness/minimality indicators are bounded by the underlying search.
- No cryptographic authentication; hashes are content hashes, not signatures.
- Rendering is not independently verified.
- No natural-language generation beyond templates.
