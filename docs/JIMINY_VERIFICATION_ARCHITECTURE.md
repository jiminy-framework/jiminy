# JIMINY Verification Architecture

> Phase IV-B verification record. This document distinguishes the kinds of
> verification the repository performs, audits the ASPIC+ and causal verifiers,
> identifies the dependencies they share with the generators, and records which
> results admit independently checkable certificates. It deliberately separates
> what is *proved* from what is *verified by bounded exhaustive testing*, what is
> *recomputation-based*, and what remains *conjectured*.

## 1. Verification kinds

| Kind | What it does | Trust basis | Example |
|---|---|---|---|
| **Internal consistency** | Checks that a result is well formed and agrees with the generator's own definitions. | The implementation is self-consistent. | `verify_model` validates an SCM; `verify_causal_explanation` checks hashes and fields. |
| **Recomputation-based** | Recomputes the result from the input and compares. | Agreement between two executions of (possibly the same) algorithm. | `verify_actual_causes` calls `actual_causes` again; `verify_extension_certificate` rebuilds defeats. |
| **Independent-reference** | Compares against a separate implementation written from the definition. | Agreement between two independently written algorithms. | `tests/reference_semantics.py`, `tests/reference_causation.py`, exhaustive differential tests. |
| **Certificate-based** | A claimed witness is checked directly against the definition, without trusting the generator. | Each obligation is re-evaluated from the model/theory. | `jiminy.causal.certificates`, `jiminy.aspic.certificates`. |
| **Empirical model validation** | Compares model predictions with observed data. | Data, not definitions. | **Not implemented**; requires an HRI study (C33, blocked). |

The kinds are not interchangeable. A recomputation check proves internal
consistency, not correctness against the definition. An independent reference
raises confidence but is still empirical evidence for the tested finite cases.
A certificate checks a positive witness; it does not, by itself, establish
completeness, universal conditions or minimality.

## 2. ASPIC+ verifier audit

**Implementation.** `jiminy.aspic.explanations.verify_explanation`, with
negative tests in `tests/test_aspic_explanation_verification.py`.

What it checks: theory hash, conclusion existence, argument ids, supporting
premises, applied rules, attack references and validity, defeat references and
validity, preference decisions, extension membership and validity, acceptance
status, and the no-extensions flag.

**Shared dependencies.** The verifier calls `ArgumentationTheory.build_arguments`,
`attacks`, `defeats` and `extensions` — the same functions used by the generator.
It is therefore **recomputation-based**, not independent-reference-based, for
the structural claims. The genuine independent evidence is
`tests/reference_semantics.py`, which implements the Dung semantics directly and
is compared exhaustively for all directed graphs on up to three arguments.

**Strengthened in Phase IV-B.** `jiminy.aspic.certificates` provides
independent certificate verification:

- `build_argument_certificate` / `verify_argument_certificate`: a derivation is
  rebuilt from the theory and the claimed premises/rules/conclusion are checked.
- `build_attack_certificate` / `verify_attack_certificate`: the attacker, target
  and witness must exist; the witness must be a subargument of the target; the
  contrariness direction `Conc(A) ∈ \overline{element}` must hold; the attack
  must be produced by `find_attacks`.
- `build_defeat_certificate` / `verify_defeat_certificate`: the attack must
  defeat under the stated ordering and comparison, with the claimed reason and
  preference.
- `build_extension_certificate` / `verify_extension_certificate`: the claimed
  set must satisfy the defining property of the semantics (conflict-free,
  admissible, complete, grounded, preferred, stable, naive). Maximality for
  preferred/naive is checked by bounded superset enumeration.
- `build_acceptance_certificate` / `verify_acceptance_certificate`: credulous
  acceptance is a positive witness (one extension); skeptical acceptance is a
  universal condition over all extensions and is verified by recomputing the
  extension family.

## 3. Causal verifier audit

**Implementation.** `jiminy.causal.verification` (`verify_model`,
`verify_intervention`, `verify_counterfactual`, `verify_actual_causes`,
`verify_responsibility`, `verify_blame`, `verify_causal_explanation`), with
negative tests in `tests/test_causal_verification.py`.

**Shared dependencies.** `verify_actual_causes` and `verify_responsibility`
call `actual_causes` and `causal_responsibility` — the same implementation they
check. `verify_causal_explanation` likewise recomputes causes with
`actual_causes`. This is **recomputation-based** verification, not
independent-reference verification. The independent evidence is
`tests/reference_causation.py` (a from-scratch Halpern–Pearl implementation)
used by the differential tests.

**Strengthened in Phase IV-B.**

1. `verify_causal_explanation` now performs an **independent positive-witness
   check** on every claimed cause: each cause with a witness is turned into a
   certificate and checked by `verify_cause_certificate`, which re-evaluates
   AC1, AC2(a) and AC2(b) directly with `CausalModel.evaluate` and does not call
   `actual_causes`.
2. `jiminy.causal.certificates` provides:
   - `build_cause_certificate` / `verify_cause_certificate` — positive witness
     for AC1, AC2(a), AC2(b). Explicitly `proves.minimality = False`,
     `proves.completeness = False`.
   - `verify_causes_complete` — completeness and AC3 minimality by bounded
     exhaustive recomputation with an independent `_check_cause` routine.
   - `build_intervention_certificate` / `verify_intervention_certificate`,
     `build_counterfactual_certificate` / `verify_counterfactual_certificate`.
   - `build_responsibility_certificate` / `verify_responsibility_certificate` —
     `1/(k+1)` for the claimed witness; completeness of the cause set is not
     established.
   - `build_blame_certificate` / `verify_blame_certificate` — expected
     responsibility over an explicit prior (recomputation-based).

**Negative tests.** `tests/test_causal_certificates.py` and
`tests/test_aspic_certificates.py` deliberately manipulate certificates
(wrong alternative values, wrong witness values, wrong responsibility, wrong
conclusion, wrong element, wrong reason, emptied extension, flipped acceptance)
and assert detection.

## 4. Certificate feasibility by claim

Legend: **P** = positive-witness certificate implemented; **C** = completeness /
universal / minimality established by bounded exhaustive recomputation;
**N** = not established by a certificate (documented limitation).

| Claim | Kind | Status | Note |
|---|---|---|---|
| Argument construction | derivation | **P** | rebuild + premise/rule membership |
| Attack witness | witness | **P** | contrariness direction + witness subargument |
| Defeat witness | witness | **P** | recompute defeat under ordering |
| Preference comparison | witness | **P** (within defeat cert) | reason/preference recomputed |
| Extension membership | membership | **P** | semantics property checked |
| Preferred/naive maximality | universal | **C** | bounded superset enumeration |
| Skeptical acceptance | universal | **C** (recomputation) | all extensions recomputed |
| Credulous acceptance | witness | **P** | one extension |
| Structural intervention | witness | **P** | direct `do` recomputation |
| Counterfactual result | witness | **P**; uniqueness **C** | multi-world results reported |
| Halpern–Pearl AC1 | witness | **P** | actual world |
| Halpern–Pearl AC2(a) | witness | **P** | witness makes outcome false |
| Halpern–Pearl AC2(b) | universal over subsets | **P** (checked) | verifier enumerates all required subsets itself |
| Halpern–Pearl AC3 minimality | universal | **C** | no witness proves minimality |
| Causal responsibility | witness + bound | **P** | `1/(k+1)`; minimality of `k` is **C** |
| Epistemic blame | recomputation | **P** (recomputation) | expected value over prior |

A single witness never establishes AC3 minimality, completeness of a cause set,
or universal sufficiency. Those require exhaustive enumeration (exact for the
finite model) or a proof. No such proof is claimed.

### 4.1 Review-pass hardening

An independent review of the Phase IV-B changes found certificate-validation
gaps that are now covered by negative tests
(`tests/test_phase_ivb_review_regressions.py`):

- causal certificates reject self-causes under `exclude_outcome=True`, cause
  certificates that do not contain the claimed responsibility variable, unknown
  intervention/counterfactual queries, and unknown blame variables;
- completeness verification defaults a `None` outcome to the actual value;
- builders align unsorted variables with their values and support
  function-equation models via a structural fingerprint (best-effort, not
  guaranteed stable across processes);
- ASPIC+ certificates check the claimed `top_rule`, require the defeat's rebut
  mode to match the attack certificate, and require a credulous acceptance
  certificate to include an extension witness.

`merge_theories` was also corrected: it renames only real collisions (including
first-theory rules colliding with second-theory literals), remaps
contrariness/preferences, and preserves input metadata, so undercut attacks
survive a merge.

## 5. Shared dependencies and independence caveats

| Verifier | Reuses generator | Independent evidence |
|---|---|---|
| `aspic.verify_explanation` | `build_arguments`, `attacks`, `defeats`, `extensions` | `tests/reference_semantics.py` |
| `aspic.certificates` | `build_arguments`, `find_attacks`, `defeats`, semantics predicates | structural checks are direct; recomputation for extension families |
| `causal.verify_*` | `actual_causes`, `causal_responsibility` | `tests/reference_causation.py` |
| `causal.certificates` | `CausalModel.evaluate` only | direct AC checks; `_check_cause` is independent of `actual_causes` |

The certificate verifiers depend on the *model/theory* and the *definition*,
not on the generator's search. This is a genuine independence improvement for
the positive-witness parts. Completeness and skeptical acceptance still require
recomputation over the full finite space; they are exact for the checked model
but are not proof-complexity certificates.

## 6. Non-claims

- No certificate proves a general theorem for arbitrary theories or models.
- No certificate authenticates a result cryptographically (hashes are content
  hashes, not signatures).
- Empirical validation of causal explanations is **not** performed (C33 blocked).
- The ASPIC+ explanation verifier checks structure and semantics, not narrative
  text.
- Skeptical acceptance is a universal claim; a credulous witness is not evidence
  for it.

## 7. Unified explanation verification (Phase V)

`jiminy.explanation.verification.verify_explanation_record` adds a verification
layer over the versioned explanation envelope:

1. **Structural** — `Explanation.validate()` checks identifier, schema version,
   type, question, answer, statuses and payload shape.
2. **Integrity** — the deterministic explanation identifier is recomputed from
   the record content and compared; the answer hash recorded in provenance is
   recomputed and compared. Tampering with the answer is detected.
3. **Kind-specific** — causal records delegate to
   `verify_causal_explanation` (the independent positive-witness verifier) when
   a model is supplied; decision records require a policy; argumentative records
   keep attacks and defeats separate; accountability records require a record.
4. **Optional semantic verifier** — callers may supply a callback for kinds not
   covered by a built-in verifier.

The verifier never trusts the record's own `verification_status`. Migration
from legacy dictionaries sets `UNVERIFIED` until an independent verifier runs.
The schema round-trip, validation, migration and tamper-detection are tested in
`tests/test_explanation_schema.py`.

## 8. Phase VI-B verification taxonomy

`verify_explanation_record` now returns a `taxonomy` object that reports each
dimension independently:

| Dimension | Meaning |
|---|---|
| `structural_validity` | schema/envelope validity |
| `content_integrity` | deterministic identifier and answer-hash consistency |
| `semantic_correctness` | kind-specific semantic verification |
| `certificate_validity` | certificate checks (reported separately by certificate verifiers) |
| `search_completeness` | explicit completeness status, never inferred from the record |
| `empirical_validity` | `NOT_ASSESSED` unless real-world data exists |
| `policy_conformance` | for decision explanations: the recorded selection follows the declared policy |
| `verification_methods` | the methods actually used |

Verification methods are distinguished:

- `structural_validation`;
- `content_integrity`;
- `independent_positive_witness` (causal certificate checks);
- `production_recomputation`;
- `policy_reapplication`;
- `caller_supplied_semantic_verifier`.

A decision policy being present does not establish that the decision follows the
policy. A unique counterfactual does not establish completeness of counterfactual
alternatives. The presence of all arguments does not automatically establish
completeness of an argumentative explanation.

## 9. Decision verification

`jiminy/decision/verification.py` verifies a decision against its declared policy
identifier and version, criteria recomputation, frontier recomputation,
admissibility, policy conformance and optimality. It distinguishes:

- **admissible**: the selected action is feasible;
- **optimal under the declared policy**: the policy re-selection matches the
  record and all required alternatives were evaluated.

Optimality is `UNKNOWN` when the candidate evaluations are missing; it is not
claimed from policy presence.

## 10. Claim-specific completeness obligations

| Claim | Completeness obligation |
|---|---|
| Causal cause set | bounded exhaustive recomputation over the finite model |
| Counterfactual alternatives | all abducted exogenous assignments; uniqueness alone is insufficient |
| Argumentative explanation | claimed argument ids compared with the full argument set; attacks and defeats recomputed |
| Decision optimality | all feasible alternatives evaluated and policy re-applied |
| Certificate | positive witness only; completeness/minimality are separate |

## 11. Phase VI-B certificate robustness

New regressions (`tests/test_phase_vib_certificate_robustness.py`) cover removed
evidence, added unsupported evidence, wrong model fingerprints, wrong intervention
and counterfactual contexts, wrong uniqueness/minimality claims, wrong ASPIC+
attack kinds, wrong extension claims, acceptance-mode tampering, and semantic
tampering followed by recomputed content hashes.

A content hash detects content changes but is **not** authentication. Semantic
verification still rejects a tampered record whose hash was recomputed. False
acceptances and false rejections are recorded where observed; the Phase VI-B
sample had none.

## 12. Non-claims (Phase VI-B)

- No general theorem for arbitrary theories/models.
- No proof-complexity certificates or cryptographic authentication.
- No empirical validation of causal models (requires external data).
- No universal safety guarantee from decision verification.
- No claim that a passing visualization or policy presence proves correctness.
