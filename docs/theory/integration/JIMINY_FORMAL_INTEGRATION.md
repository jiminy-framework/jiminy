# JIMINY Formal Integration

> Phase IV formal-integration record. This document specifies the bridges between
> the three reasoning paradigms, the properties each bridge preserves and loses,
> and the status of the restricted JIMINY–ASPIC+ correspondence. It does **not**
> claim general equivalence between any two paradigms.

## 1. The three paradigms

| Paradigm | Object | Semantics | Module |
|---|---|---|---|
| Normative | norms, stakeholders, context | two-phase greedy authority procedure (`compute_jiminy`) | `jiminy/engine.py` |
| ASPIC+ | knowledge base, strict/defeasible rules, contrariness, preferences | structured argumentation + Dung semantics | `jiminy/aspic/` |
| Causal | finite deterministic SCM | structural equations + `do` + abduction | `jiminy/causal/` |

They are different kinds of object. A bridge is a **modelling choice**, not a
definitional identity. Each bridge below states what it preserves, what it loses,
and how it is verified.

---

## 2. Bridge A — Normative → ASPIC+

**Implementation.** `jiminy.aspic.integration.from_jiminy` /
`Jiminy.to_aspic(context)`.

| Aspect | Specification |
|---|---|
| Input | JIMINY engine (norms, contrariness `χ`, priorities, authority, context facts) |
| Output | `ArgumentationTheory` (KB, rules, contrariness, preferences) + diagnostics |
| Formal assumptions | Policies: `context_mode ∈ {axiom, premise}`, `constitutive_mode ∈ {strict, defeasible}`, `regulative_mode`, `permissive_mode`, `preference_mode ∈ {auto, combined, conclusion, stakeholder, none}`, `chaining ∈ {recursive, single_step}`, transposition |
| Transformation | each norm → named rule (body → head); context facts → axioms/premises; JIMINY `χ` edge `α → φ` → contrariness pair `(φ, α)` (direction corrected); authority/conclusion priorities → rule preferences |
| Preserved by construction | rule structure, norm ids (up to collisions), conclusion-level attack relation (under axiom+strict constitutive), institutional closure for constitutive-only bodies, context |
| Lost information | greedy tie-break (not representable in Dung), permissions (no ASPIC+ construct; approximated as defeasible conclusions), meta-priority escalation (frozen for the context), chaining policy, JIMINY narrative/causal explanations |
| Known counterexamples | conclusion-priority vs authority divergence (§4.1 of `JIMINY_ASPIC_RELATIONSHIP.md`); greedy tie-break vs multiple extensions (§4.2); chained regulative norms (§4.3); constitutive norm over a defeasible head (§4.4); asymmetric attacks (see §5 below) |
| Computational complexity | polynomial in the number of norms and attack edges for the conversion; subsequent ASPIC+ semantics is the usual Dung cost (exponential in the worst case) |
| Completeness guarantee | **none** in general; a restricted correspondence holds under stated conditions (§5) |
| Verification | `tests/test_aspic_integration_policies.py` (policies, diagnostics, counterexamples, restricted exhaustive checks) |

**Do not claim equivalence.** The adapter is a policy-driven engineering bridge.

---

## 3. Bridge B — ASPIC+ → Causal

**Implementation.** `jiminy.causal.aspic_bridge` (`claims_from_model`,
`claims_to_aspic_theory`, `merge_theories`).

| Aspect | Specification |
|---|---|
| Input | causal query results (observed / intervention / counterfactual / cause claims) and, optionally, a JIMINY-derived ASPIC+ theory |
| Output | an `ArgumentationTheory` in which each claim is an evidence axiom + a defeasible rule |
| Formal assumptions | claims are ground literals `causal:<kind>:<var>=<value>[@context]` where values and contexts are injectively encoded (type-tagged/percent-encoded); competing claims in the *same hypothetical context* with different values are made contrary; cause claims are complementary |
| Transformation | evidence axiom `causal_evidence:<id>`; defeasible rule `causal_rule_i: evidence => claim`; merge unions KB/rules/contrariness/preferences with rule-name remapping |
| Preserved | the distinction between causal mechanisms and inference rules; causal results become arguable; alternative interventions remain distinct hypotheticals |
| Lost information | argument acceptance is not proof of causation; the merge is syntactic and may change the semantics of its inputs; no correspondence theorem between structural mechanisms and rules |
| Known counterexamples | a naive composition would conflate "remove the evidence for a claim" with "intervene on a mechanism" (see `ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`, H4) |
| Computational complexity | linear in the number of claims for the encoding; merge is linear in rules/edges (plus collision resolution) |
| Completeness guarantee | **none**; pragmatic encoding only |
| Verification | `tests/test_causal_integration.py` (claims→ASPIC+, merge preference remapping, causal/normative separation) |

---

## 4. Bridge C — Normative ↔ Causal

**Implementation.** `jiminy.causal.normative` (`evaluate_action`,
`evaluate_actions`, `rank_actions`, `decision_provenance`, `AuditTrail`,
`accountability_report`).

| Aspect | Specification |
|---|---|
| Input | causal model, exogenous context, candidate action (intervention), JIMINY engine |
| Output | `ActionResult` (predicted world, context facts, E/P/O, norm statuses, violations, causal outcomes) |
| Formal assumptions | the action is a `do`-intervention; the predicted world is mapped to JIMINY facts via `default_fact_mapper` (`variable=value`); only `semantics="jiminy"` is supported |
| Transformation | `world = model.evaluate(exogenous, interventions=action)`; `context = {var=value}`; `E,P,O = compute_jiminy(context)`; norm status computed per norm |
| Preserved | causal prediction and normative evaluation are separate calls; causal responsibility stays separate from moral/legal/institutional responsibility |
| Lost information | the fact mapping is a policy choice; norm violation is "applicable regulative norm not selected" (JIMINY semantics, not deontic logic); `rank_actions` is a heuristic, not a normative theory |
| Known counterexamples | a different fact mapping can change which norms apply; `rank_actions` can disagree with JIMINY's own priority semantics |
| Computational complexity | one causal evaluation + one JIMINY evaluation per action |
| Completeness guarantee | **none**; the mapping is not an equivalence theorem |
| Verification | `tests/test_causal_integration.py`; `docs/capabilities/accountability/ACCOUNTABILITY_MODEL.md` |

---

## 5. Restricted JIMINY–ASPIC+ correspondence

### 5.1 The existing restricted conjecture (symmetric / no attacks)

`JIMINY_ASPIC_CORRESPONDENCE.md` states Conjecture R for the family:
authority-only, no meta-priorities, no permissions, no chaining, a **total**
authority order, and **symmetric or empty** contrariances. Under these
conditions, JIMINY's obligation set equals the set of heads skeptically accepted
under `preferred` semantics. It is sketched and exhaustively checked for three
heads (`test_restricted_correspondence_without_attacks`,
`test_restricted_correspondence_with_symmetric_attacks`).

This is a restricted conjecture, not a theorem, and not a general equivalence.

### 5.2 Reproduction of the asymmetric counterexamples

The audit re-ran an exhaustive enumeration over **all directed attack relations**
on three heads (each of the six ordered head pairs may or may not be an attack)
for **all total authority orders**. Counting convention used here:
`6 orders × 2^6 directed-attack subsets = 384` cases.

Result: **222 / 384 agreement (57.8%)**. Every preferred extension in these
three-head theories was unique, so the "unique preferred extension" condition
does **not** rescue the correspondence.

Minimal counterexample (order `d0 ≻ d1 ≻ d2`, i.e. authority `d0 > d1 > d2`):

- `χ(d1) = {d0}` (a one-way contrary: `d1` attacks `d0`, `d0` does not attack
  `d1`); no other attacks.
- JIMINY greedy: selects `d0` (highest authority, not attacked by an active
  element), then `d1` (`χ(d0)=∅`), then `d2` ⇒ `O = {d0,d1,d2}`.
- ASPIC+: `d1`'s one-way contrary attack on `d0` is a **preference-independent
  defeat**, so `d0` is not in the (unique) preferred extension ⇒ skeptical
  acceptance `{d1,d2}`.

The divergence is genuine: JIMINY's greedy procedure only filters a candidate
against *already-active* elements, whereas ASPIC+ resolves one-way contrary
attacks independently of authority. This reproduces the "asymmetric attacks break
the correspondence" claim in `JIMINY_ASPIC_CORRESPONDENCE.md`. (The document's
"630 / 3072" figure uses a different counting convention; the qualitative
conclusion is the same.)

### 5.3 New restricted result: attacks that respect authority

The audit tested a narrower condition that rules out the counterexample above:

> **C7 (authority-respecting attacks).** Every asymmetric attack is directed from
> a head with strictly higher authority to a head with strictly lower authority.

Under C1–C7 (authority-only, total order, no permissions/chaining/constitutive
norms/meta-priorities, and attacks respecting authority), the audit found:

| Heads | Exhaustive cases | Agreement |
|---|---|---|
| 3 | 48 | **48 / 48** |
| 4 | 1536 | **1536 / 1536** |

The symmetric/empty family R was also extended to four heads:

| Heads | Exhaustive cases | Agreement |
|---|---|---|
| 3 | 48 | **48 / 48** |
| 4 | 1536 | **1536 / 1536** |

Reproduce with
`tests/test_aspic_correspondence_exhaustive.py` and
`.venv/bin/python scripts/verify_aspic_correspondence.py --max-heads 4`.

**Sketch.** Under C7, each attack goes from a higher-authority head to a
lower-authority head. In ASPIC+ the attacker's rule is strictly stronger, so the
attack is a defeat and the target head is excluded; the attacker's head is never
attacked by a lower-authority head, so it survives. JIMINY visits norms in
descending authority: it selects the attacker's head first, and later skips the
target head because it is contrary to an already-active element. The two
procedures therefore select the same heads. This is a restricted conjecture
(sketch + exhaustive small-instance checks), **not** a general theorem.

### 5.4 Status

- General equivalence: **refuted** by the counterexample in §5.2 (and in
  `JIMINY_ASPIC_RELATIONSHIP.md` §4); it is not merely unproved.
- Symmetric/empty-attack family: restricted conjecture R, exhaustively verified
  for 3 and 4 heads.
- Authority-respecting asymmetric family: restricted conjecture R′, exhaustively
  verified for 3 and 4 heads.
- Open: a proof for arbitrary head counts under C1–C7; a faithful encoding of
  permissions; representing the greedy tie-break; dynamic meta-priorities.

### 5.5 Semantic representation of causal claims

The causal→ASPIC+ bridge (`jiminy/causal/aspic_bridge.py`) must preserve the
distinctions that make the two paradigms non-interchangeable:

| Requirement | Mechanism | Evidence |
|---|---|---|
| Different intervention contexts remain distinguishable | context tokens built from a canonical, percent-encoded representation of the intervention mapping (`_context_token`) | `test_alternative_intervention_literals_are_distinct`, `test_causal_literal_distinguishes_contexts` |
| Distinct causal values cannot produce identical identifiers | type-tagged, percent-encoded value encoding (`_encode_value`); bare integers keep the historical form | `test_causal_literal_distinguishes_sanitised_collisions`, `test_causal_literal_distinguishes_value_types` |
| Observations are distinguishable from predictions | distinct literal kinds `observed`, `intervention`, `counterfactual`, `cause` | `claims_from_model`, `test_causal_integration.py` |
| Causal mechanisms are distinguishable from argumentative inference rules | a causal claim is a defeasible rule `evidence => claim`, not a structural mechanism; theory metadata records `source="causal"` | `claims_to_aspic_theory` |
| Argument acceptance is not proof of causation | documented in every record; the bridge only makes claims arguable | `aspic_bridge` docstring, end-to-end `aspic.note` |
| Evidence provenance is preserved | `CausalClaim` carries `model_hash`, `exogenous`, `intervention`, `observations`, `evidence`; the theory metadata stores every claim | `claims_to_aspic_theory` |

**Limitation.** The merge is syntactic. It can change the semantics of its
inputs; no correspondence theorem between structural mechanisms and rules is
claimed. The literal encoding is injective for the supported finite value types
but is not a cryptographic commitment.

---

## 6. Counterfactual composition (C32)

The three counterfactual notions are kept separate:

| Notion | Object changed | Implementation |
|---|---|---|
| Structural (causal) | structural equations (`do`) | `CausalModel.counterfactual` |
| Argumentative | premises/rules removed | `aspic.explanations.sensitivity_analysis` |
| Normative | norms/context/preferences | JIMINY re-evaluation under a modified scenario |

`docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md` records why a composition API
is not justified: it would require a correspondence theorem between mechanisms
and rules, and a naive API would conflate "remove evidence" with "intervene on a
mechanism".

**Restricted composition (this phase).** Instead of a semantic composition, the
repository provides **coordinated queries**: compute each counterfactual with its
own semantics, encode causal results as causal claims, and run argumentative
sensitivity on the resulting theory as a *two-step workflow* (H1). The steps are
inspectable and preserve the independent meaning of each counterfactual. No
equivalence is claimed.

### 6.1 Separated counterfactual query interface

`jiminy/causal/coordination.py` exposes one query per object changed:

| Kind | Object changed | Engine | Semantics |
|---|---|---|---|
| `argumentative_premise_removal` | knowledge base premise | ASPIC+ | Dung extensions |
| `argumentative_rule_modification` | rule (removed/replaced) | ASPIC+ | Dung extensions |
| `normative_policy_modification` | norms/context/authority | JIMINY | two-phase greedy |
| `preference_modification` | rule preference relation | ASPIC+ | defeat resolution |
| `structural_intervention` | structural equation via `do` | causal | deterministic SCM |
| `structural_mechanism_modification` | structural equation (perturbation) | causal | deterministic SCM |
| `exogenous_context_modification` | exogenous assignment | causal | deterministic SCM |

Every result carries `composition_claimed=False` and
`equivalence_claimed=False`, states the engine and the question, and records
`before`/`after`/`changed`. `run_counterfactual_query(kind, **kwargs)` dispatches
by kind.

**Do not claim that premise removal is equivalent to a structural
intervention.** They change different objects: a premise is support in an
argumentation theory; an intervention is a mechanism in an SCM. A premise can be
removed without changing any physical mechanism, and a mechanism can be changed
without touching any premise. The numerical answers may coincide; that is not
evidence of equivalence.

---

## 7. Verification requirements

| Bridge | Required verification |
|---|---|
| Normative → ASPIC+ | policy tests, diagnostics, counterexamples, restricted exhaustive checks |
| ASPIC+ → Causal | claim encoding round-trip, contrariness/complementarity, merge remapping |
| Normative ↔ Causal | causal prediction, norm status, separation of causal and normative results |
| Counterfactual coordination | each step verified independently; no claim of equivalence |

## 8. Open questions

- A correspondence theorem for arbitrary head counts under authority-respecting
  attacks.
- A faithful ASPIC+ encoding of permissions and obligation filtering.
- Representing JIMINY's greedy tie-break inside Dung semantics.
- Dynamic meta-priority escalation as an argument ordering.
- A provably faithful semantics for intervention-context literals.
