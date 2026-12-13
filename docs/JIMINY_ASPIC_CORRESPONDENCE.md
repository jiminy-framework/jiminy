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

### 6.1 Conjecture R (symmetric / empty attacks)

`tests/test_aspic_correspondence_exhaustive.py` enumerates every total authority
order and every symmetric attack subset:

| Heads | Cases | Agreement |
|---|---|---|
| 3 | 6 orders × 2^3 = 48 | 48 / 48 |
| 4 | 24 orders × 2^6 = 1536 | 1536 / 1536 |

### 6.2 Conjecture R′ (authority-respecting asymmetric attacks, C7)

`C7` restricts every asymmetric attack to go from a strictly higher-authority
head to a strictly lower-authority head.  The exhaustive check enumerates every
total authority order and every subset of the authority-respecting directed
edges:

| Heads | Cases | Agreement |
|---|---|---|
| 3 | 6 orders × 2^3 = 48 | 48 / 48 |
| 4 | 24 orders × 2^6 = 1536 | 1536 / 1536 |

Reproduce with:

```text
.venv/bin/python scripts/verify_aspic_correspondence.py --max-heads 4
```

### 6.3 General case (refuted)

The general correspondence is **refuted** by the counterexample in §5: with
`d0 ≻ d1 ≻ d2` and a one-way contrary from `d1` to `d0`, JIMINY selects
`{d0,d1,d2}` while ASPIC+ skeptically accepts only `{d1,d2}`.  The divergence is
reproduced by
`tests/test_aspic_correspondence_exhaustive.py::test_general_correspondence_counterexample`.

### 6.4 What the checks establish

These are **bounded exhaustive checks** for the tested finite families.  They
are not a general mathematical proof.  The sketch in §4 is a proof only for the
stated restricted family (one defeasible argument per head, total authority,
symmetric or authority-respecting attacks, no permissions/chaining/constitutive
norms/meta-priorities).  The general claim is refuted, not merely unproved.

## 7. Status and open problems

- **A23: EXPERIMENTAL (restricted conjecture).** R (symmetric/empty) and R′
  (authority-respecting asymmetric) are stated, sketched for the restricted
  family, and exhaustively checked for 3 and 4 heads with zero mismatches.  The
  general correspondence is **refuted** by an explicit counterexample.
- Open: a proof for arbitrary head counts under C1–C7 (the sketch is not yet a
  full induction; the exhaustive checks are bounded).
- Open: a faithful encoding of permissions and obligation filtering.
- Open: representing JIMINY's greedy tie-break inside Dung semantics.
- Open: meta-priority escalation as a dynamic argument ordering.
