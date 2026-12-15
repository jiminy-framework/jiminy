# JIMINY Phase IV-B Report — Hardening and Formal Integration

> Phase IV-B execution record. It follows the protocol
> AUDIT → REPRODUCE → FORMALIZE → TEST → IMPLEMENT → VERIFY → DOCUMENT and
> distinguishes **proven**, **verified by exhaustive bounded testing**,
> **empirically tested**, **conjectured**, **refuted**, **experimental** and
> **blocked** results. No commit or push was performed.

## 1. Baseline

| Field | Value |
|---|---|
| Git revision | `c746c76a6d7e06850789e692f174588ee3dc2dc4` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Working tree | Dirty (Phase IV/IV-B deliverables and pre-existing user files); no commits |
| Python / pytest | 3.10.12 / 9.0.2 |
| Initial suite | 338 passed, 4 skipped |
| Final suite | **407 passed, 0 skipped** |

The mission's "301 passing, 4 skipped" is the figure recorded at the start of
the earlier causal audit. The repository at Phase IV-B start had 338 passing
and 4 skipped; this was verified by running the suite, not assumed. Installing
the optional dependencies (`python-sat`, `causalgraphicalmodels`) made the four
skipped tests run and pass.

## 2. Engineering defects H01–H08

| ID | Reproduction | Correction | Verification |
|---|---|---|---|
| H01 | `abduct({"Z": 1})` returned "no consistent assignment" | Unknown observation names and out-of-domain values raise `CausalModelError` | regression tests |
| H02 | `"a b"` and `"a_b"`, or `1` and `"1"`, collapsed to one literal; intervention contexts could collide | Type-tagged, percent-encoded injective encoding; bare integers keep the historical form; contexts use canonical nested representation | regression + collision tests |
| H03 | merging an axiom and a premise with the same literal raised in `KnowledgeBase` | Axiom wins, literal removed from premises, conflict recorded in metadata; premise descriptions preserved | regression tests |
| H04 | a function equation could read any environment variable | Function equations receive a dependency-checked mapping containing only declared parents; undeclared access raises | regression tests |
| H05 | explanation verification reused the generator; causes were recomputation-based | Independent positive-witness checks (AC1/AC2(a)/AC2(b), attacks, defeats, extensions) and a certificate layer; completeness/minimality remain bounded exhaustive recomputation | certificate tests + negative manipulations |
| H06 | reports/roadmaps contained stale counts and claims | Consolidated status/roadmap updated; historical reports marked superseded | documents |
| H07 | four tests skipped without optional dependencies | Optional deps installed for verification; suite 0 skipped | suite run |
| H08 | `least_fixed_point` assumed monotonicity without checking it | `check_monotone` verifies the precondition exhaustively; `require_monotone` raises on non-monotone models; results carry explicit `guarantees` | regression tests |

**Backwards compatibility.** The bare-integer literal encoding is preserved;
all existing tests pass unchanged except for the optional-dependency skips,
which now pass. The full suite is green.

### 2.1 Review-pass corrections

An independent review of the Phase IV-B diff found additional defects, all
corrected with regression tests in `test_phase_ivb_review_regressions.py`:

- `merge_theories` renamed every second-theory rule, so undercut attacks were
  lost; contrariness/preferences were not consistently remapped and input
  metadata was discarded. It now renames only real collisions (including a
  first-theory rule colliding with a second-theory literal), remaps references,
  and preserves metadata.
- List and tuple values produced the same canonical context; claim IDs used
  `str(value)` so `1` and `"1"` shared an evidence axiom. Both now use the
  injective encoding.
- Causal certificate verifiers now reject self-causes under
  `exclude_outcome=True`, cause certificates that do not contain the claimed
  responsibility variable, unknown intervention/counterfactual queries, and
  unknown blame variables; `verify_causes_complete` defaults a `None` outcome to
  the actual value; builders align unsorted variables/values and support
  function-equation models via a structural fingerprint.
- ASPIC+ certificate verifiers now check the claimed `top_rule`, require the
  defeat's rebut mode to match the attack certificate, and require a credulous
  acceptance certificate to include an extension witness.
- `check_monotone` requires a total order on every endogenous domain, and
  `require_monotone` checks the precondition before iteration (so oscillating
  non-monotone models raise `CyclicModelError`, not `TemporalLimit`).
- `abduct` propagates model errors instead of silently skipping invalid
  exogenous assignments.

**Documented limitations.**

- H02's encoding is injective for the supported finite value types but is not a
  cryptographic commitment.
- H03's axiom-wins rule is an engineering resolution, not a formal merge
  semantics.
- H04 cannot statically check Python functions; the check is enforced at
  evaluation time.
- H05's completeness and AC3 minimality require exhaustive enumeration; no
  proof-complexity certificate is claimed.
- H08's monotonicity check is bounded (`max_pairs`); it does not prove
  monotonicity for large models.

## 3. Verification independence

Created `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`. It distinguishes:

1. internal consistency;
2. recomputation-based verification;
3. independent-reference verification;
4. certificate-based verification;
5. empirical model validation (not implemented).

**Audit findings.**

- The ASPIC+ explanation verifier and the causal verifiers reuse the
  generators (`build_arguments`/`attacks`/`defeats`/`extensions`;
  `actual_causes`/`causal_responsibility`). They are recomputation-based. The
  independent evidence is `tests/reference_semantics.py` and
  `tests/reference_causation.py`.
- The new certificate verifiers check each obligation directly from the
  model/theory and do not call the production search. This is a genuine
  independence improvement for positive witnesses.

**Certificates implemented.**

| Claim | Positive witness | Completeness / minimality |
|---|---|---|
| Argument construction | yes | no |
| Attack witness | yes | no |
| Defeat witness / preference | yes | no |
| Extension membership | yes | maximality by bounded superset enumeration |
| Credulous acceptance | yes | — |
| Skeptical acceptance | — | by recomputing all extensions |
| Structural intervention | yes | — |
| Counterfactual result | yes | uniqueness recorded |
| AC1 / AC2(a) / AC2(b) | yes (AC2(b) verifier enumerates all subsets) | — |
| AC3 minimality | — | bounded exhaustive recomputation |
| Causal responsibility | `1/(k+1)` for the witness | minimality of `k` is bounded exhaustive |
| Epistemic blame | recomputation | — |

Negative tests manipulate alternative values, witnesses, responsibility,
conclusions, attack elements, defeat reasons, extension membership and
acceptance flags.

## 4. Formal integration and A23

Updated `docs/JIMINY_FORMAL_INTEGRATION.md` and
`docs/JIMINY_ASPIC_CORRESPONDENCE.md`.

**A23 status.**

- Conjecture R (symmetric/empty attacks): exhaustively checked for 3 heads
  (48/48) and 4 heads (1536/1536).
- Conjecture R′ (authority-respecting asymmetric attacks, C7): exhaustively
  checked for 3 heads (48/48) and 4 heads (1536/1536).
- The **general** correspondence is **refuted** by an explicit counterexample
  (`d0 ≻ d1 ≻ d2`, one-way contrary `d1 → d0`): JIMINY selects all three heads;
  ASPIC+ skeptically accepts only `{d1,d2}`.
- The restricted proof is a sketch for the stated family, not a general
  theorem. Bounded exhaustive testing is not a proof.

**Semantic representation of causal claims.** The bridge now guarantees:
different intervention contexts are distinguishable; distinct causal values
cannot produce identical identifiers; observations, interventions,
counterfactuals and causes have distinct literal kinds; causal claims are
defeasible conclusions from evidence axioms (not structural mechanisms);
argument acceptance is not proof of causation; evidence provenance
(model hash, exogenous, intervention, observations, evidence) is preserved.

## 5. Counterfactual coordination (C32)

Implemented a **separated** query interface in `jiminy/causal/coordination.py`:

- argumentative premise removal;
- argumentative rule modification;
- normative policy modification;
- preference modification;
- structural intervention;
- structural mechanism modification;
- exogenous context modification.

Each query records `kind`, `engine`, `question`, `before`, `after`, `changed`,
assumptions, `composition_claimed=False`, `equivalence_claimed=False`. The
two-step workflow (`coordinate_counterfactual`) remains available. **No claim is
made that premise removal is equivalent to a structural intervention**; the
documentation provides examples and a non-reducibility counterexample.

## 6. End-to-end demonstrator

`jiminy/end_to_end.py` now produces, for each scenario:

- observations, candidate actions, causal predictions, applicable norms,
  stakeholder preferences;
- an ASPIC+ theory merging the normative theory and the causal claims, with
  argument construction, attacks, defeats and grounded acceptance;
- action evaluation, decision justification, simulated observed outcome;
- actual causation and responsibility analysis;
- alternative-action counterfactuals and a separated structural counterfactual
  query;
- an independent causal-explanation verification result;
- an accountability record and replay verification.

Simulated outcomes are labelled `simulated`. The merged theory uses grounded
semantics for tractability; preferred/credulous/skeptical acceptance is
exercised on the small individual theories in the dedicated tests. Each engine
contributes information the others do not: the SCM predicts consequences, JIMINY
selects obligations under authority, and ASPIC+ exposes the argumentative
support and defeat structure. Argument acceptance is explicitly not treated as
proof of causation.

## 7. Deliverables

- `JIMINY_PROJECT_STATUS.md` (updated)
- `JIMINY_MASTER_ROADMAP.md` (updated)
- `JIMINY_PHASE_IVB_REPORT.md` (this document)
- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` (new)
- `docs/JIMINY_FORMAL_INTEGRATION.md` (updated)
- `docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md` (updated)
- `docs/JIMINY_ASPIC_CORRESPONDENCE.md` (updated)
- `docs/JIMINY_REQUIREMENTS_MATRIX.csv` (new, machine-readable)
- `jiminy/causal/certificates.py`, `jiminy/aspic/certificates.py` (new)
- `jiminy/causal/coordination.py` (extended with separated queries)
- `scripts/verify_aspic_correspondence.py` (new)
- new test files: `test_phase_ivb_regressions.py`,
  `test_causal_certificates.py`, `test_aspic_certificates.py`,
  `test_aspic_correspondence_exhaustive.py`,
  `test_counterfactual_query_interface.py`

## 8. Classification of results

| Result | Classification |
|---|---|
| H01–H04, H07, H08 corrections | verified by regression tests |
| Review-pass corrections | verified by regression tests |
| H05 independence improvement | verified for positive witnesses; completeness bounded exhaustive |
| Certificate generation/verification | implemented and verified on finite examples |
| A23 R/R′ 3–4 heads | verified by exhaustive bounded testing |
| A23 general correspondence | **refuted** (explicit counterexample) |
| A23 restricted proof | **conjectured** (sketch for the restricted family) |
| C32 separated queries | implemented and verified; composed semantics **not claimed** |
| End-to-end integration | empirically tested on ten simulated scenarios |
| Empirical HRI validation | **blocked** |

## 9. Remaining work

1. CI job that installs the optional dependencies.
2. Unified explanation serializer.
3. Persist the ten end-to-end scenarios as scenario files.
4. Automated evaluation harness (C0–C5).
5. Packaged ROS 2 node.
6. Arbitrary-size proof of the authority-respecting correspondence (R′).
7. Formal restricted counterfactual-composition soundness (C32).
8. Systematic literature review.
9. HRI study with ethics approval (blocked).
