# JIMINY–ASPIC+ Restricted Correspondence

> Status: **restricted conjecture**, not a theorem. This document states a
> correspondence for a narrow family of mappings, sketches why it holds there,
> delimits it with counterexamples, and records the exhaustive property tests
> that check the agreed cases. No general equivalence between JIMINY and ASPIC+
> is claimed.

## 1. Objects being compared

- **JIMINY.** `compute_jiminy(context)` returns `(E, P, O)` where `O` is the set
  of obligations selected by a two-phase, greedy, stakeholder-authority
  procedure. See `docs/JIMINY_ASPIC_RELATIONSHIP.md`.
- **ASPIC+.** A theory built by `jiminy.aspic.integration.from_jiminy`. Under a
  selected semantics `σ`, a conclusion `φ` is *skeptically accepted* when it is
  in every `σ`-extension.

The correspondence below compares `O` with the set of norm heads that are
skeptically accepted under `σ = preferred`.

## 2. Mapping policies

The restricted correspondence uses these explicit policies:

| Policy | Value |
|---|---|
| `context_mode` | `"axiom"` |
| `constitutive_mode` | `"strict"` |
| `regulative_mode` | `"defeasible"` |
| `permissive_mode` | `"defeasible"` (no permissive norms present) |
| `preference_mode` | `"stakeholder"` |
| `chaining` | `"recursive"` (no chaining needed in the family) |
| `transposition` | default |

## 3. Restricted correspondence (conjecture R)

Let `context` be a set of facts, and let every norm be regulative with body
`["w1"]` (a context fact) and a distinct head `h`. Let `H` be the set of heads.
Suppose:

- **C1.** No `meta_priorities` (static authority).
- **C2.** A single preference source: stakeholder authority only (no conclusion
  priorities).
- **C3.** No permissive norms.
- **C4.** No constitutive norms, or every constitutive body depends only on
  context and constitutive conclusions.
- **C5.** The stakeholder authority order is **total** over the stakeholders that
  issue the norms (no ties).
- **C6.** The contrariness relation is **symmetric** (mutual attacks) or empty.

Then, under the policies in §2 and `preferred` semantics:

```
h ∈ O(JIMINY, context)  ⇔  h is skeptically accepted in the ASPIC+ theory,
                            for every h ∈ H.
```

**Conjecture R is not a theorem in general.** It is proved only for the
restricted family C1–C6 (sketch below) and checked exhaustively for small
instances by the property tests.

## 4. Why it holds for the restricted family (sketch)

Under C1–C6:

1. Each norm yields exactly one defeasible argument for its head, from the axiom
   `w1`. There is no chaining, so the argument set is flat.
2. Symmetric attacks mean conflicting heads attack each other in both
   directions. With a total authority order and `preference_mode="stakeholder"`,
   in every conflicting pair the higher-authority rule strictly defeats the
   lower-authority rule.
3. A preferred extension therefore contains the higher-authority head of each
   conflict component and excludes the lower-authority one. No head is attacked
   by an accepted argument unless it is lower authority in a conflict.
4. JIMINY's greedy procedure visits norms in descending authority and skips a
   candidate whose head is contrary to an already-active head. With symmetric
   contrariness this selects exactly the higher-authority head of each conflict
   and keeps every non-conflicting head.
5. Hence the greedy obligation set equals the set of heads present in every
   preferred extension (the skeptical conclusions).

This is a proof for the symmetric/no-attack family only. It does not extend to
asymmetric attacks, self-attacks, ties, multiple preference sources, chaining,
permissions or meta-priorities.

## 5. Delimitation (where it fails)

The relationship document records these counterexamples:

- **Conclusion priorities vs stakeholder authority** (relationship §4.1): with
  `preference_mode="conclusion"` the outcome can differ from JIMINY's
  authority-based selection.
- **Greedy tie-break vs multiple extensions** (relationship §4.2): with equal
  authority, JIMINY picks one obligation by a deterministic tie-break while
  ASPIC+ returns multiple preferred extensions and accepts neither skeptically.
- **Chained regulative norms** (relationship §4.3): `compute_jiminy` can chain
  obligations, `generate_arguments` cannot; recursive ASPIC+ construction can.
- **Constitutive norm over a defeasible head** (relationship §4.4): ASPIC+ can
  use a defeasible argument in a strict rule where JIMINY's institutional
  closure would not.
- **Asymmetric attacks and self-attacks** break the correspondence. An
  exhaustive probe over all three-head theories with arbitrary attack relations
  agrees with JIMINY in only 630 of 3072 cases, so no general claim is made.

## 6. Validation

Property tests (in `tests/test_aspic_integration_policies.py`):

- `test_restricted_correspondence_without_attacks` — all total authority orders
  for three heads with no attacks: obligations and skeptical acceptance both
  equal all heads.
- `test_restricted_correspondence_with_symmetric_attacks` — all total authority
  orders and all symmetric attack subsets for three heads: obligations equal
  skeptical acceptance in every case.

These are finite exhaustive checks, not a general proof. They support the
conjecture for the restricted family and do not extend it.

## 7. Status and open problems

- **A23: EXPERIMENTAL (restricted conjecture).** The restricted family C1–C6 is
  stated, sketched and exhaustively checked on small instances; the general
  correspondence is open and has known counterexamples.
- Open: prove or refute Conjecture R for asymmetric attack graphs with a unique
  preferred extension.
- Open: a faithful encoding of permissions and obligation filtering.
- Open: representing JIMINY's greedy tie-break inside Dung semantics.
- Open: meta-priority escalation as a dynamic argument ordering.
