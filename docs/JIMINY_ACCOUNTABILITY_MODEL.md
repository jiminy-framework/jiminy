# JIMINY Accountability Model

> Phase IV §10. This document extends `docs/ACCOUNTABILITY_MODEL.md` with the
> decision/event/agent identifiers, model/norm/preference versions, replay and
> the integrity limits. It does **not** claim that a hash chain provides
> authenticity or non-repudiation.

## 1. Purpose

Record what an autonomous system did, why, what was predicted, what was observed,
which norms applied, which stakeholders were involved and which factors causally
contributed — and make the record replayable.

## 2. Record fields

`decision_provenance` now records (existing fields plus Phase IV additions):

| Field | Meaning |
|---|---|
| `timestamp_utc` | when the record was produced |
| `decision_id` | stable decision identifier (optional) |
| `event_id` | stable event identifier (optional) |
| `agent_id` | acting agent (optional) |
| `model_hash` | causal model content hash |
| `model_version` / `norm_version` / `preference_version` | versions (optional) |
| `action` | the intervention that was applied |
| `world` | predicted world |
| `context` | JIMINY facts derived from the predicted world |
| `institutional` / `permissions` / `obligations` | `E` / `P` / `O` |
| `norm_statuses` | per-norm applicable/activated/violated + reason |
| `violations` / `activated` | derived subsets |
| `causal_outcomes` | predicted outcome variables |
| `arguments` / `acceptance` | ASPIC+ argument ids and acceptance (when supplied) |
| `candidate_actions` | candidates considered (optional) |
| `observed_outcomes` | observed outcomes, kept separate from predictions (optional) |
| `explanations` | explanation records (optional) |
| `verification` | verification results (optional) |

## 3. Integrity: hash chain

`AuditTrail` stores `sequence`, `previous_hash` and `record_hash` (SHA-256 over a
canonical JSON encoding of the record). `verify_chain` recomputes the chain and
reports the first inconsistency.

**Limits.** A hash chain detects modification of recorded entries after the fact.
It does **not** make the trail immutable against an attacker who rewrites the
whole chain, and it provides neither authenticity nor non-repudiation. External
anchoring or digital signatures are pending work and are not claimed.

## 4. Replay

`replay_decision(record, jim, model, exogenous, ...)`:

1. checks the recorded `model_hash` against the supplied model;
2. recomputes the action's predicted world, context, `E/P/O` and norm statuses;
3. compares them with the record.

`AuditTrail.replay(jim, model, exogenous, ...)` replays every record; `exogenous`
may be a mapping or a callable `record -> mapping`.

Replay establishes that the recorded decision is **reproducible from the recorded
model version and action**. It does not establish that the recorded *observed*
outcome occurred in the real world.

## 5. Separation of responsibilities

| Kind | Implemented? | Meaning |
|---|---|---|
| Causal responsibility | Yes | structural degree from minimal actual causes |
| Causal blame | Yes | expected responsibility under an explicit prior |
| Norm compliance/violation | Yes | JIMINY norm status |
| Moral responsibility | No | requires normative/ethical theory |
| Legal responsibility | No | requires legal rules and institutional facts |
| Institutional responsibility | No | requires an institutional model |

The accountability report states these assumptions explicitly.

## 6. Canonical serialization

Records are serialized with sorted keys and compact separators; non-JSON values
are rendered with `repr`. This is deterministic for the supported value types.

## 7. Limitations and pending work

- No digital signatures or external anchoring.
- No authenticity/non-repudiation claim.
- Observed outcomes are recorded, not verified against the physical world.
- Replay requires the original model and exogenous context.
- Temporal ordering and event causality are not modelled.
- Richer epistemic states for blame.

## 8. Verification

- `tests/test_causal_integration.py::test_audit_trail_serialization` (chain,
  tamper detection, reconstruction).
- `tests/test_decision_replay.py` (replay, manipulated world, model mismatch,
  full-trail replay).
- `tests/test_causal_verification.py` (responsibility/blame).
