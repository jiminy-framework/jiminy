# Accountability Model for Autonomous Decisions

> This document defines the accountability mechanisms implemented in
> `jiminy/causal/normative.py` and the assumptions behind them. Causal
> responsibility is explicitly **not** moral, legal or institutional
> responsibility.

## 1. Purpose

The accountability layer records what an autonomous system did, why it did it,
what happened, which norms applied, which stakeholders were involved, and which
factors causally contributed. It combines causal inference with normative
evaluation while keeping the two separate.

## 2. Definitions

### 2.1 Decision provenance

A structured record of a decision: timestamp, causal model hash, action,
predicted world, context facts, institutional facts, permissions, obligations,
norm statuses, violations, activated norms, causal outcomes, argument
identifiers and ASPIC+ acceptance (when supplied).

Source: engineering record; fields are explicit and serializable.

### 2.2 Event reconstruction

A lossless projection of the recorded fields needed to reconstruct the sequence
of decisions. It does not invent information that was not recorded.

### 2.3 Actual cause

A minimal Halpern–Pearl cause set `X = x` of the observed outcome in the actual
world. Source: Halpern & Pearl (2005).

### 2.4 Causal contribution

The per-cause degree of responsibility `1/(k+1)` (Chockler–Halpern), where `k`
is the minimal number of witness changes needed to make the cause critical.

### 2.5 Causal responsibility

The per-variable extension used in reports: the maximum responsibility over the
minimal cause sets containing the variable. Source: Chockler & Halpern (2004);
the per-variable extension is a documented engineering choice.

### 2.6 Blame

The expected responsibility relative to an explicit epistemic state (a finite
probability distribution over exogenous assignments). Source: Chockler &
Halpern (2004); Halpern (2016), §5. Blame is causal blame relative to the
supplied prior, not moral, legal or institutional blame.

### 2.7 Norm compliance and violation

`NormStatus` records, for each JIMINY norm:

- `applicable`: the norm body is satisfied by the active context;
- `activated`: the norm head is selected by the JIMINY semantics;
- `violated`: for a regulative norm, applicable and not activated;
- `reason`: a human-readable explanation.

This is the JIMINY norm semantics; it is not a deontic logic theorem.

### 2.8 Stakeholder involvement

The stakeholders of the norms that apply to the decision, with their authority
when supplied. `rank_actions` is a deterministic engineering heuristic, not a
normative theory.

### 2.9 Audit trail

An append-only sequence of provenance records. Each record stores
`previous_hash` and `record_hash`; `verify_chain` recomputes the chain and
detects modification of recorded entries.

## 3. Separation of responsibilities

| Kind | Implemented? | Meaning |
|---|---|---|
| Causal responsibility | Yes | Structural degree from minimal actual causes |
| Causal blame | Yes | Expected responsibility under an explicit prior |
| Moral responsibility | No | Requires normative/ethical theory |
| Legal responsibility | No | Requires legal rules and institutional facts |
| Institutional responsibility | No | Requires an institutional model |

The accountability report states these assumptions explicitly. Do not equate
causal responsibility with moral, legal or institutional responsibility.

## 4. Data structures and API

### 4.1 `ActionResult`

Fields: `action`, `world`, `context`, `institutional`, `permissions`,
`obligations`, `norm_statuses`, `model_hash`, `semantics`, `causal_outcomes`.
Properties: `violations`, `activated`.

### 4.2 `evaluate_action` / `evaluate_actions`

Apply an action as a causal intervention, map the predicted world to JIMINY
facts, and evaluate the JIMINY engine. The causal and normative steps are
separate calls.

### 4.3 `rank_actions`

Deterministic heuristic: fewer violations, more activated norms, higher
stakeholder authority, lexicographic action. Documented as an engineering
choice.

### 4.4 `decision_provenance`

Builds a provenance record from an `ActionResult`, optionally including
argument identifiers and ASPIC+ acceptance.

### 4.5 `AuditTrail`

- `append(record)` adds a record with `sequence`, `previous_hash`,
  `record_hash`;
- `append_result(result, ...)` records a decision;
- `verify_chain()` returns `{valid, error, length}`;
- `reconstruct()` returns the event sequence;
- `to_dict()` / `to_json()` serialize the trail.

### 4.6 `accountability_report`

Combines causal responsibility, ranked actions, stakeholders and explicit
assumptions. Optionally includes blame when a prior is supplied.

## 5. Worked example

Mobile robot with an obstacle and conflicting stakeholder norms:

- causal model: `detected = obstacle and sensor_ok`, `danger = detected`,
  `collision = (not brake) and danger`;
- norms: Safety requires stopping when danger is present; Navigation prefers
  moving;
- actions: `{brake: 0}` and `{brake: 1}`.

`evaluate_actions` predicts the world for each action, then evaluates the norms.
The braking action prevents collision and avoids the Safety violation, so it
ranks first. The accountability report records the causal responsibility of the
obstacle and the norm statuses, while stating that causal responsibility is not
moral responsibility.

## 6. Hash-chain integrity

`AuditTrail` is tamper-evident: each record includes the previous record's hash
and its own hash. `verify_chain` detects sequence, previous-hash and
record-hash mismatches. This detects modification of recorded entries after the
fact; it does not make the trail immutable against an attacker who rewrites the
whole chain. External anchoring or signing is pending work.

## 7. Assumptions and limitations

- The causal model is finite, deterministic and acyclic.
- Norm evaluation uses the JIMINY semantics, not a deontic logic.
- `rank_actions` is a heuristic, not a normative theory.
- Causal responsibility is structural; blame requires an explicit prior.
- Moral, legal and institutional responsibility are not modelled.
- Audit-trail integrity is hash-chain based; no external anchoring or signing.
- No temporal reasoning; provenance records are point-in-time.

## 8. Verification

- `tests/test_causal_integration.py::test_audit_trail_serialization` checks the
  chain and tamper detection.
- `tests/test_causal_integration.py::test_accountability_report_separates_causal_and_normative`
  checks that causal and normative results remain separated.
- `tests/test_causal_verification.py` checks causal responsibility and blame
  independently.

## 9. Pending work

- External anchoring/signing of audit trails.
- Institutional-responsibility layer with explicit rules.
- Temporal provenance and event ordering.
- Richer epistemic states for blame.
- Empirical HRI validation.
