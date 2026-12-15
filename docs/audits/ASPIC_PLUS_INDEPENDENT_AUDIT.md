# ASPIC+ Independent Audit — JIMINY

> **Superseded for status (Phase IV-B):** the audit findings remain the formal
> record; current counts and status are in `JIMINY_PROJECT_STATUS.md`. See
> `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` for the verification taxonomy and
> `docs/JIMINY_ASPIC_CORRESPONDENCE.md` for the updated A23 results.
>
> Independent verification of the previous ASPIC+ intervention.
> Repository: `/home/odiseo/Projects/jiminyFramework/src/jiminy`
> Date: 2026-12-12
> Primary references: Modgil & Prakken (2014) *The ASPIC+ framework for
> structured argumentation: a tutorial*; Modgil & Prakken (2013) *A general
> account of argumentation with preferences* (arXiv:1804.06763, journal AIJ
> 195:361–397); García, Prakken & Simari (2019) arXiv:1909.02810; Dung (1995).
>
> This report treats the previous implementation report as a set of claims to be
> verified, not as ground truth.

## 1. Executive summary

The previous intervention produced a real, working finite ASPIC+ subsystem, but
it contained several formal defects that its own tests did not detect. The most
serious were:

1. **Inverted contrariness direction** in attack detection for asymmetric
   contrariness.
2. **Classical negation was not built into the contrariness relation**, although
   ASPIC+ requires every literal to have at least one contradictory.
3. **Preference-independent contrary attacks were missing**: only undercuts were
   treated as preference-independent; contrary rebuts/undermines were not.
4. **The elitist set comparison was dualised** relative to Modgil & Prakken's
   Definition 19.
5. **The explanation subsystem marked explanations `verifiable=True` without
   running any verification procedure.**
6. **The JIMINY adapter mapped all norms to defeasible rules and reversed the
   contrariness direction**, losing the constitutive/regulative distinction and
   changing attack semantics.
7. **No independent semantics reference evaluator, no exhaustive differential
   testing, no automatic transposition closure, no CLI/packaging, and no
   pluggable solver backends.**

All seven were corrected and independently tested. The corrected subsystem now
has 153 passing tests (including the original JIMINY suite), an independent
reference evaluator for Dung semantics, exhaustive differential tests for all
directed graphs on up to three arguments, negative tests for manipulated
explanations, configurable transposition closure, a native backtracking backend,
optional SAT support, a CLI, packaging metadata, CI and a reproducible benchmark.

**Classification: Category 4/5 — a corrected and extended functional
implementation with explicit limitations.** It is not a complete implementation
of every ASPIC+ variant: the language is ground propositional, cyclic theories
are rejected or approximated, the SAT backend depends on an optional external
solver, and the JIMINY adapter is a policy-driven mapping, not an equivalence
theorem.

## 2. Baseline and preservation

### 2.1 Repository state at audit start

- Branch: `main`; no commits were made or pushed during this intervention.
- Working tree contained the previous agent's uncommitted ASPIC+ work plus
  pre-existing user files. The following were modified/untracked:
  - Modified: `README.md`, `docs/mainpage.dox`, `jiminy/__init__.py`,
    `jiminy/engine.py`.
  - Untracked: `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`, `docs/ASPIC_PLUS.md`,
    `docs/superpowers/`, `jiminy/aspic/`, `scripts/benchmark_aspic.py`,
    `tests/test_aspic_*.py`, `scenarios/jair_alt.yaml`, notebooks/backups,
    `.venv/`, `Example.md`.
- The original JIMINY engine and its tests were preserved. The only engine
  change from the previous intervention is the lazy `Jiminy.to_aspic` adapter.

### 2.2 Baseline test execution

```text
$ .venv/bin/python -m pytest -q
89 passed in 31.36s
```

The previous report claimed a baseline of 33 tests and a final count of 89; at
the start of this audit the suite already contained 89 passing tests. That
inconsistency is recorded and corrected here. The previous report also states
"56 ASPIC+ tests" in one place and "55 tests" in another; the actual count at
audit start was 56 ASPIC+ tests (89 total).

### 2.3 Final test execution

```text
$ .venv/bin/python -m pytest -q
153 passed in 31.55s
```

No tests are skipped or xfailed. The original JIMINY tests remain green.

## 3. Methodology

For every formal notion the audit:

1. identified the formal source;
2. identified the implementation;
3. analysed whether the implementation matches the definition;
4. constructed an independent test;
5. corrected discrepancies;
6. recorded the result.

The primary source for the orderings and attacks is Modgil & Prakken (2013),
Definitions 2, 8, 9, 19, 20, 21, and Modgil & Prakken (2014). The García,
Prakken & Simari paper was used to confirm the restricted/unrestricted rebut
definitions and the defeat-on-`B0` preference comparison.

## 4. Formal audit: findings and corrections

### 4.1 Contraries versus contradictories and direction

**Source.** Modgil & Prakken (2013), Definition 2: `phi` is a contrary of `psi`
if `phi in \overline{psi}` and `psi notin \overline{phi}`; `phi` is a
contradictory of `psi` if both directions hold; every literal has at least one
contradictory. Attack: `Conc(A) in \overline{phi}` for the attacked element
`phi`.

**Previous implementation.** `Contrariness` stored `(source, target)` and
`of(source)` returned `targets`; attack detection called
`is_contrary(attacker.conclusion, witness.element)`. This checks
`witness.element in \overline{Conc(A)}`, the reverse of the required
`Conc(A) in \overline{witness.element}`. The error is invisible for symmetric
negation but wrong for asymmetric contrariness.

**Finding.** **Incorrect.** Asymmetric contrariness produced the wrong attack
direction.

**Correction.** `of(source)` now returns `\overline{source}` (contraries of the
source), and attacks call `is_contrary(witness_element, attacker.conclusion)`.
`from_attack_mapping` converts JIMINY's attacker→attacked mapping into the
ASPIC+ direction.

**Tests.** `test_aspic_language.py::test_from_attack_mapping_reverses_direction`,
`test_aspic_attacks.py::test_asymmetric_contrary_rebut_is_preference_independent`,
`test_aspic_integration_policies.py::test_contrariness_direction_matches_jiminy_attack`.

### 4.2 Classical negation

**Source.** Modgil & Prakken (2013), Definition 2: every literal has at least one
contradictory; contradictories are symmetric contraries.

**Previous implementation.** Classical negation was only available if the user
explicitly added both directions. The documentation said "Add both directions
for symmetric negation."

**Finding.** **Non-standard.** A theory with `a` and `-a` but no explicit pairs
did not produce attacks.

**Correction.** `Contrariness` now builds in classical negation:
`-phi in \overline{phi}` and `phi in \overline{-phi}` for every literal.
`include_contradictories=False` is available for explicit-only experiments.
`is_contradictory` distinguishes contradictories from one-way contraries.

**Tests.** `test_aspic_language.py::test_contrariness_from_mapping`,
`test_aspic_language.py::test_from_attack_mapping_reverses_direction`,
`test_aspic_attacks.py::test_undermining`,
`test_aspic_attacks.py::test_rebutting`.

### 4.3 Preference-independent contrary attacks

**Source.** Modgil & Prakken (2013), Definition 9: undercuts, contrary-rebuts
and contrary-undermines are preference-independent; contradictory
rebuts/undermines are preference-dependent. Defeat: preference-independent
attacks always defeat; preference-dependent attacks defeat iff `A not≺ B0`.

**Previous implementation.** Only undercuts were preference-independent. All
rebuts and undermines were resolved by preference, so a contrary attack from a
strictly weaker attacker did not defeat.

**Finding.** **Incorrect.** The implementation conflated contrary and
contradictory attacks.

**Correction.** `find_attacks` now sets `preference_independent=True` for
undercuts and for one-way contrary attacks; `resolve_defeats` treats them as
defeats regardless of preference. Contradictory attacks remain
preference-dependent.

**Tests.** `test_aspic_attacks.py::test_asymmetric_contrary_rebut_is_preference_independent`,
`test_aspic_literature.py::test_modgil_prakken_negation_as_failure_contrary`,
`test_aspic_literature.py::test_pollock_red_light_undercutting`.

### 4.4 Elitist set comparison

**Source.** Modgil & Prakken (2013), Definition 19: for a set comparison `/s`,
elitist means `exists X in Gamma such that for all Y in Gamma', X < Y` (one
element of the left set is weaker than every element of the right set).
Democratic means `forall X in Gamma, exists Y in Gamma', X < Y`.

**Previous implementation.** Elitist was implemented as `exists Y in right such
that for all X in left, X < Y`, the dual condition. The two agree in a total
order but differ in a partial order.

**Finding.** **Incorrect for partial orders.**

**Correction.** `set_less` now implements the M&P direction. The empty-set
conditions (empty left is not strictly weaker; non-empty left is strictly weaker
than empty right) are preserved.

**Tests.** `test_aspic_attacks.py::test_last_link_and_weakest_link_differ`,
plus the differential semantics tests (the orderings feed defeat resolution).

### 4.5 Last-link and weakest-link

**Source.** Modgil & Prakken (2013), Definitions 20 and 21.

**Previous implementation.** Last-link compared LDR sets when either is
non-empty, otherwise ordinary premises. Weakest-link used the strict/firm
special cases and the conjunction of premise-set and rule-set comparisons. This
matches Definitions 20 and 21.

**Finding.** **Correct**, once the elitist comparison is fixed. The
implementation's empty-set conventions match Definition 19.

**Tests.** `test_aspic_attacks.py::test_last_link_and_weakest_link_differ`,
`test_aspic_attacks.py::test_incomparable_attack_is_defeat_under_not_weaker_reading`.

### 4.6 Undermining, rebutting and undercutting

**Source.** Modgil & Prakken (2013), Definition 8; García, Prakken & Simari
(2019), Definitions 7–10.

**Previous implementation.** Undermining on ordinary premise arguments,
rebutting on defeasible top-rule arguments (restricted) or defeasible
subarguments (unrestricted), undercutting on defeasible rule names. Witness and
element were recorded.

**Finding.** **Correct in structure**, but affected by the direction defect
(4.1) and the preference-independence defect (4.3). The restricted/unrestricted
rebut distinction matches the literature.

**Tests.** `test_aspic_attacks.py::test_undermining`,
`test_aspic_attacks.py::test_rebutting`,
`test_aspic_attacks.py::test_undercutting_and_independence`,
`test_aspic_literature.py::test_garcia_prakken_simari_example_arguments_and_attacks`.

### 4.7 Attack versus defeat

**Source.** Modgil & Prakken (2013), Definitions 8–10.

**Finding.** **Correct** after 4.3: attacks and defeats are separate objects;
defeat resolution uses the attacked subargument `B0`; undercuts and contrary
attacks are independent; contradictory attacks use `not weaker`.

**Tests.** `test_aspic_attacks.py::test_attack_vs_defeat_with_preference`,
`test_aspic_attacks.py::test_premise_preference_defeat`,
`test_aspic_attacks.py::test_mutual_defeats`.

### 4.8 Argument identity, deduplication and LDR

**Source.** Modgil & Prakken (2014), Definitions of arguments, subarguments,
rules, defeasible rules and last defeasible rules.

**Previous implementation.** Recursive construction with deterministic ids,
canonical deduplication, premises/ordinary premises, children, top rule, rule
sets, defeasible rules, LDR, depth.

**Finding.** **Correct** for finite acyclic theories. The canonical key includes
the structure (children), so structurally distinct arguments are not merged.
Quotient mode deliberately collapses structure and is marked experimental.

**Tests.** `test_aspic_arguments.py` (premise arguments, strict/defeasible
chains, LDR, strict-top inheritance, empty antecedents, cycle rejection,
quotient, limits, deterministic ids).

### 4.9 Ordinary premises, axioms, firm and strict arguments

**Source.** Modgil & Prakken (2014), Definitions 3–4.

**Finding.** **Correct.** Axioms are non-attackable; ordinary premises are
attackable; `is_strict` = no defeasible rules; `is_firm` = no ordinary premises.
`KnowledgeBase` enforces disjointness.

**Tests.** `test_aspic_arguments.py::test_premise_arguments`,
`test_aspic_language.py::test_kb_disjointness_and_lookup`.

### 4.10 Rule naming

**Source.** Modgil & Prakken (2013), Definition 2 (naming function).

**Finding.** **Partially correct.** Defeasible rules are named; strict rules are
also named for implementation convenience. Rule names are treated as atoms of
the language and must not collide with object literals. The `language` property
now includes rule names and their negations. This is a documented
implementation choice; standard ASPIC+ strict rules are unnamed.

**Tests.** `test_aspic_language.py::test_rule_validation_and_kind`,
`test_aspic_language.py::test_rule_names_must_be_unique_in_theory_but_rules_are_hashable`.

### 4.11 Contradictory knowledge

**Source.** Modgil & Prakken (2014), Definition 3 (direct/indirect consistency).

**Finding.** **Correct** at the postulate level; consistency is not assumed.
`direct_consistency` and `indirect_consistency` check contrary pairs and strict
closure.

**Tests.** `test_aspic_postulates.py::test_direct_consistency_detects_contrary_pair`,
`test_aspic_postulates.py::test_indirect_consistency_detects_strict_derived_contradiction`.

## 5. Semantics audit

### 5.1 Definitions checked

- conflict-free: no defeat between members.
- admissible: conflict-free and every member is defended.
- complete: admissible and contains every defended argument.
- grounded: least fixed point of the characteristic function.
- preferred: maximal admissible sets.
- stable: conflict-free and attacks every outside argument.
- naive: maximal conflict-free.

The implementation uses defeat-based conflict-freeness, matching the ASPIC+ AF
constructed from defeats.

### 5.2 Findings

- **Conflict-free semantics conflation.** The previous `extensions("conflict_free")`
  returned maximal conflict-free sets, which is the naive semantics. **Corrected**:
  `conflict_free` now returns all conflict-free sets; `naive` returns the maximal
  ones. `all_conflict_free_sets` is exported.
- **No extensions.** The previous `AcceptanceResult` did not represent the
  absence of extensions explicitly. **Corrected**: `no_extensions` is a field;
  `extensions_exist` and `is_vacuously_skeptically_accepted` make the
  conventions explicit. The engineering convention (nothing accepted when no
  extension exists) is documented and distinguished from the vacuous-truth
  convention.
- **Grounded/complete/preferred/stable/naive algorithms.** Verified against an
  independent reference evaluator.

### 5.3 Independent reference evaluator and exhaustive differential testing

`tests/reference_semantics.py` implements the Dung semantics directly from their
definitions and does not import `jiminy.aspic.semantics`.

`tests/test_aspic_semantics_reference.py` compares the production evaluator with
the reference:

- **exhaustively** for every directed graph on 0, 1, 2 and 3 arguments, including
  self-loops (1 + 2 + 16 + 512 = 531 graphs), for all seven semantics;
- on named edge cases: empty framework, self-attack, symmetric attacks, odd
  cycle (no stable extension), even cycle (two stable extensions), disconnected
  components, multiple preferred extensions, multiple stable extensions;
- on deterministic random frameworks of size 4 and 5 (150 each).

All comparisons passed. This establishes agreement for the tested finite
frameworks; it is empirical evidence, not a proof for all frameworks.

### 5.4 External solvers

`pysat`, `pycosat` and `clingo` are not installed in the baseline environment.
The optional `SATBackend` reports this explicitly (`BackendUnavailable`) rather
than silently substituting a different semantics. If installed, it is
differentially tested against the native backend for stable extensions.

## 6. JIMINY–ASPIC+ mapping audit

The detailed analysis is in `docs/JIMINY_ASPIC_RELATIONSHIP.md`. Key findings:

- **Contrariness direction**: corrected via `from_attack_mapping`.
- **All norms were mapped to defeasible rules**: the previous adapter lost the
  constitutive/regulative distinction. The corrected default maps `tau=c` to
  strict rules (matching JIMINY's monotonic institutional closure) and `tau=r/p`
  to defeasible rules. The legacy all-defeasible mapping is available via
  `constitutive_mode="defeasible"`.
- **Preference ambiguity**: the previous adapter always used conclusion
  priorities first and stakeholder authority as a tie-breaker, which is not
  faithful to JIMINY's `jiminy` semantics (authority-based) or `priority`
  semantics (conclusion-based). The corrected `preference_mode="auto"` selects
  the available source, warns when both are present, and supports explicit
  `conclusion`, `stakeholder`, `combined` and `none` modes.
- **Chaining**: recursive ASPIC+ construction can chain regulative norms, while
  `generate_arguments` does not. `chaining="single_step"` approximates
  `generate_arguments`; `chaining="recursive"` is the default.
- **Counterexample**: with conclusion priorities conflicting with stakeholder
  authority, `preference_mode="conclusion"` changes the outcome relative to
  `compute_jiminy`. This is recorded in
  `test_aspic_integration_policies.py::test_counterexample_conclusion_preferences_change_jiminy_outcome`.
- **Diagnostics**: `theory.metadata["conversion"]` records policies, warnings,
  mapped/dropped norms, preference pairs, cycle fallback, stakeholder
  priorities, assumptions and unsupported features.

**No formal equivalence is claimed.** The restricted correspondence conjecture in
the relationship document is explicitly a conjecture.

## 7. Explanation and verification audit

### 7.1 Findings

- The previous `explain_conclusion`, `why_accepted`, `why_rejected` and
  `sensitivity_analysis` set `verifiable=True` unconditionally. **This was not
  justified**: no verification procedure existed.
- The explanations were structured and traceable to real arguments/attacks/
  defeats, but they were not independently checked.

### 7.2 Correction

- Added `theory_hash` (deterministic serialization hash) and `explanation_id`.
- Added `verify_explanation`, which recomputes the theory state and independently
  checks: theory hash, conclusion existence, argument ids, supporting premises,
  applied rules, attack references and validity, defeat references and validity,
  preference decisions, extension membership and validity, acceptance status,
  and the no-extensions flag.
- Explanations now distinguish `verifiable` (structured enough to verify) from
  `verified` (verification executed successfully) and carry
  `verification_status`.
- `explain_conclusion(..., verify=True)` runs the verifier and records the
  result. Without `verify=True`, `verified=False` and
  `verification_status="UNVERIFIED"`.

### 7.3 Negative tests

`tests/test_aspic_explanation_verification.py` deliberately manipulates real
explanations and asserts detection of:

- wrong premise;
- invalid rule;
- fabricated attack;
- manipulated attack witness;
- invalid extension;
- unsupported conclusion;
- missing argument id;
- wrong theory hash;
- wrong acceptance status.

All negative tests pass (the verifier rejects the manipulated explanations).

### 7.4 Guarantees and limitations

- The verifier checks a claimed explanation against the theory; it is not a
  proof that the explanation is the only or best explanation.
- The verifier's local extension validation enumerates subsets, so it is
  exponential; this is acceptable for explanation-sized theories and is bounded
  by explicit limits in the CLI/benchmark.
- The verifier checks structural and semantic claims, not the narrative text.
- No cryptographic authentication is provided; `theory_hash` is a content hash,
  not a signature.

## 8. Rationality postulates

### 8.1 Findings

- The previous implementation checked subargument closure, strict closure,
  direct consistency and indirect consistency for a given extension, and
  reported transposition/KB-consistency/preference preconditions.
- It did not distinguish checking one extension from checking every computed
  extension.
- It did not implement automatic transposition closure.

### 8.2 Corrections

- Added `rationality_postulates_all(semantics)` and
  `postulate_holds_for_all_extensions(postulate, semantics)`.
- Added configurable `transposition=True` to `ArgumentationTheory`, which closes
  strict rules under transposition with generated names, provenance and an
  explicit limit. The closure is idempotent.
- The postulate report remains an empirical check over a finite theory; it is
  not a mathematical proof for a class of theories.

### 8.3 Tests

`tests/test_aspic_transposition.py` covers satisfied/unsatisfied preconditions,
consistent/inconsistent theories, strict-closure counterexamples, generated
transposed rules, provenance, idempotence and explicit limits.

## 9. Cyclic theories

### 9.1 Findings

- The previous builder detected cycles and raised `CyclicArgumentError` by
  default; quotient and unroll modes existed but lacked explicit completeness
  indicators.
- Cycles in rule derivations and cycles in the abstract argumentation graph are
  different phenomena; the implementation does not conflate them, but the
  documentation did not make this explicit.

### 9.2 Corrections

- Added `ArgumentConstructionResult` and `ArgumentBuilder.build_result()` /
  `diagnostics()` with `complete`, `cycle_detected`, `limit_reached`, `policy`
  and `reason`.
- Quotient and unroll modes are marked `complete=False` when a cycle is
  detected; they are experimental approximations, never presented as complete.
- Cycle rejection raises an explicit error and sets `complete=False` before
  raising.

### 9.3 Tests

`tests/test_aspic_arguments.py` covers default rejection, quotient mode,
construction limits and deterministic ids. The benchmark records quotient-mode
completeness explicitly.

## 10. Scalable computation

- The exhaustive reference evaluator remains the reference backend.
- Added `jiminy.aspic.backends` with a common `SemanticsBackend` interface:
  `ReferenceBackend`, `NativeBackend` (backtracking + characteristic function),
  and `SATBackend` (optional `pysat`).
- `ArgumentationTheory.extensions` and `acceptance` accept `backend="reference"`,
  `"native"` or `"sat"`.
- Differential tests compare native vs reference exhaustively for all directed
  graphs on up to three arguments and on random frameworks of size 4–6.
- Limits raise explicit errors (`SemanticsLimit`, `BackendLimit`,
  `BackendUnavailable`).
- External solvers are unavailable in the baseline environment; this is
  documented and handled explicitly.

## 11. Testing audit

New and extended tests:

- `tests/test_aspic_semantics_reference.py` — independent reference evaluator,
  exhaustive small frameworks, named cases, random frameworks, no-extension
  acceptance.
- `tests/test_aspic_backends.py` — backend differential tests, limits,
  explicit absence of SAT solver.
- `tests/test_aspic_explanation_verification.py` — positive and negative
  verification tests.
- `tests/test_aspic_transposition.py` — transposition closure and postulate
  scope.
- `tests/test_aspic_integration_policies.py` — mapping policies, diagnostics,
  counterexample.
- `tests/test_aspic_metamorphic.py` — rule/premise order independence, renaming
  invariance, deterministic serialization, backend agreement.
- `tests/test_aspic_cli.py` — CLI smoke tests, verification exit codes, export,
  conversion.
- `tests/test_aspic_literature.py` — added Pollock red-light undercutting and
  Modgil–Prakken negation-as-failure contrary examples.

Test count: **153 passing** (89 original + 64 new/extended). The exact count is
recorded by the final run; this report is updated when the suite changes.

## 12. Engineering

- Added `cli/aspic_cli.py` with commands: `validate`, `arguments`, `attacks`,
  `defeats`, `semantics`, `explain`, `verify`, `export-dot`, `export-json`,
  `convert`. Exit codes distinguish success, parse errors, limits and failed
  verification.
- Added `pyproject.toml` with package metadata, optional extras and a
  `jiminy-aspic` entry point.
- Added `.github/workflows/aspic.yml` to run the ASPIC+ tests, the full suite and
  a benchmark smoke test across Python 3.9–3.11.
- Extended `scripts/benchmark_aspic.py` with reproducible families, backends,
  semantics, timeouts, completeness flags, hardware/software metadata, JSON and
  CSV export.
- DOT/JSON export retained; `write_dot` and `framework_to_json` work.

## 13. Remaining limitations and unverified claims

- Ground propositional language only; no first-order terms or unification.
- No arithmetic or constraint reasoning.
- Quotient/unroll cycle handling is experimental; no literature validation of
  the quotient abstraction.
- The SAT backend requires an optional external solver; not available in the
  baseline environment.
- The native backend still enumerates admissible sets; it avoids the full
  powerset but remains exponential in the worst case.
- Transposition closure can grow; it is limited and raises explicitly.
- The JIMINY adapter is a policy-driven mapping; no equivalence theorem.
- The explanation verifier is not a proof system and does not authenticate
  explanations cryptographically.
- The benchmark covers selected families and sizes; performance claims must not
  be extrapolated beyond the evaluated ranges.
- No first-order or temporal ASPIC+ support.
- No external solver differential testing was performed because no solver was
  installed; the interface and explicit failure mode are implemented.

## 14. Status of previous requirements

| Requirement | Status |
|---|---|
| Language, contraries, classical negation | Implemented and independently tested |
| Strict/defeasible rules, KB split | Implemented and tested |
| Recursive arguments, subarguments, LDR | Implemented and tested |
| Undermining/rebutting/undercutting | Implemented and tested; direction and independence corrected |
| Preference-dependent/independent attacks | Implemented and tested |
| Last-link/weakest-link, elitist/democratic | Implemented; elitist corrected and tested |
| Dung semantics | Implemented; independently validated |
| No-extension acceptance | Explicit and documented |
| Explanations | Structured; independently verifiable; negative tests |
| Rationality postulates | Implemented; scope-aware; transposition closure configurable |
| Cycles | Explicit completeness indicators; experimental quotient |
| Scalable backends | Reference + native + optional SAT; differential tests |
| JIMINY integration | Corrected policies and diagnostics; no equivalence claim |
| CLI/packaging/CI | Implemented |
| Benchmarks | Extended and reproducible |
| First-order language | Not implemented (deferred) |
| External solver differential tests | Blocked by unavailable solver; documented |

## 15. Final classification

The corrected subsystem is a **functional implementation of a documented finite
ASPIC+ variant, with explicit experimental extensions and limitations**. The
formal core (language, contrariness, rules, arguments, attacks, defeats,
orderings, Dung semantics) has been independently validated for the tested finite
cases. The JIMINY adapter is a policy-driven engineering bridge, not a formal
equivalence.
