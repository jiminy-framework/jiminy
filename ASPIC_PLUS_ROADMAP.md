# ASPIC+ Development Roadmap

> **Superseded for status (Phase IV-B):** current status and verified counts are
> in `JIMINY_PROJECT_STATUS.md` and `JIMINY_MASTER_ROADMAP.md`. The test counts
> in this historical roadmap are stale.
>
> Machine-readable task table. States: TODO, IN_PROGRESS, IMPLEMENTED, VERIFIED,
> FAILED, BLOCKED, EXPERIMENTAL, DEFERRED.
> Implementation and independent verification are distinguished.
>
> Ordered execution plan for the remaining tasks (for a new opencode session):
> `docs/superpowers/plans/2026-12-12-causal-reasoning-phase-iii.md`.

| ID | Task | Priority | Status | Dependencies | Files | Acceptance criteria | Tests | Evidence | Next action |
|---|---|---|---|---|---|---|---|---|---|
| A01 | Standard contrariness direction and classical negation | P0 | VERIFIED | none | `jiminy/aspic/language.py`, `jiminy/aspic/attacks.py` | Attacks use `Conc(A) in \overline{phi}`; contradictories built in; asymmetric direction correct | `test_aspic_language.py`, `test_aspic_attacks.py`, `test_aspic_integration_policies.py` | Audit §4.1–4.2; 153 tests pass | Maintain regression tests |
| A02 | Preference-independent contrary attacks | P0 | VERIFIED | A01 | `jiminy/aspic/attacks.py` | Undercuts and one-way contraries defeat independently; contradictories use preferences | `test_aspic_attacks.py::test_asymmetric_contrary_rebut_is_preference_independent`, `test_aspic_literature.py` | Audit §4.3 | Maintain regression tests |
| A03 | Elitist/democratic set comparison | P0 | VERIFIED | none | `jiminy/aspic/preferences.py` | Elitist matches M&P Definition 19; empty-set rules correct | `test_aspic_attacks.py::test_last_link_and_weakest_link_differ` | Audit §4.4 | Add more partial-order ordering tests |
| A04 | Independent Dung reference evaluator | P0 | VERIFIED | none | `tests/reference_semantics.py`, `tests/test_aspic_semantics_reference.py` | Exhaustive agreement for all directed graphs on ≤3 arguments; random 4–5 | Reference differential tests | Audit §5.3 | Extend exhaustive size if resources permit |
| A05 | No-extension acceptance representation | P1 | VERIFIED | A04 | `jiminy/aspic/theory.py` | `no_extensions`, `extensions_exist`, vacuous-skeptical convention documented | `test_aspic_semantics_reference.py::test_acceptance_without_extensions_is_explicit` | Audit §5.2 | Document in user docs |
| A06 | Independent explanation verifier | P0 | VERIFIED | A01–A03 | `jiminy/aspic/explanations.py` | Recomputes theory state; verifies premises/rules/attacks/defeats/preferences/extensions/acceptance | `test_aspic_explanation_verification.py` | Audit §7 | Extend to narrative consistency if feasible |
| A07 | Explanation negative tests | P0 | VERIFIED | A06 | `tests/test_aspic_explanation_verification.py` | Detects wrong premise, invalid rule, fabricated attack, invalid extension, unsupported conclusion | 12 verifier tests pass | Audit §7.3 | Add more adversarial cases |
| A08 | Configurable transposition closure | P1 | VERIFIED | A03 | `jiminy/aspic/theory.py` | Closure with provenance, idempotent, explicit limit | `test_aspic_transposition.py` | Audit §8 | Validate against published examples |
| A09 | Postulate scope checks | P1 | VERIFIED | A08 | `jiminy/aspic/theory.py` | Check one extension vs all extensions; no proof claims | `test_aspic_transposition.py` | Audit §8 | Add theory-class proofs (research) |
| A10 | Cycle completeness indicators | P1 | VERIFIED | none | `jiminy/aspic/arguments.py` | `build_result`, diagnostics, quotient/unroll incomplete | `test_aspic_arguments.py` | Audit §9 | Validate quotient against literature |
| A11 | Native backtracking backend | P2 | VERIFIED | A04 | `jiminy/aspic/backends.py` | Same semantics as reference; differential tests | `test_aspic_backends.py` | Audit §10 | Optimize admissible enumeration |
| A12 | Optional SAT backend | P2 | VERIFIED | external `pysat` | `jiminy/aspic/backends.py` | Explicit `BackendUnavailable`; differential test if installed | `test_aspic_backends.py::test_sat_backend_reports_absence_explicitly`, `test_sat_backend_matches_reference_on_random_frameworks` | `python-sat` installed in isolated `/tmp/satenv`; stable extensions agree with the reference on random frameworks (sizes 2–5); absence path raises `BackendUnavailable` | SAT encoding covers stable only; extend to preferred if needed |
| A13 | JIMINY–ASPIC+ mapping policies | P1 | VERIFIED | A01 | `jiminy/aspic/integration.py`, `docs/JIMINY_ASPIC_RELATIONSHIP.md` | Policies for context/constitutive/regulative/permissive/preference/chaining; diagnostics | `test_aspic_integration_policies.py` | Audit §6 | Formal equivalence study (research) |
| A14 | Counterexample documentation | P1 | VERIFIED | A13 | `docs/JIMINY_ASPIC_RELATIONSHIP.md` | Explicit divergences and restricted conjecture | Integration policy tests | Audit §6 | Add more empirical counterexamples |
| A15 | Metamorphic/property tests | P2 | VERIFIED | A01–A13 | `tests/test_aspic_metamorphic.py` | Order independence, renaming, serialization, backend agreement | 6 tests pass | Audit §11 | Add hypothesis-based tests if dependency allowed |
| A16 | CLI | P2 | VERIFIED | A06 | `cli/aspic_cli.py` | validate/arguments/attacks/defeats/semantics/explain/verify/export/convert | `test_aspic_cli.py` | Audit §12 | Add richer DOT rendering |
| A17 | Packaging metadata | P2 | VERIFIED | none | `pyproject.toml` | Installable package; entry point; extras | `pip install -e .` (editable build + import smoke) | `.venv/bin/python -m pip install -e .` succeeded; `import jiminy.causal, cli.causal_cli` OK; scripts `jiminy-aspic`/`jiminy-causal` declared | Maintain install smoke in CI |
| A18 | CI workflow | P2 | VERIFIED | A16/A17 | `.github/workflows/aspic.yml` | Runs ASPIC+ tests, full suite, benchmark | Workflow file + local equivalent runs | Workflow adds `pytest tests/test_aspic_*.py`, `pytest tests/test_causal_*.py`, full suite, benchmark; local equivalents pass (ASPIC+ + causal subsets, 215 full) | Observe first CI run |
| A19 | Extended reproducible benchmark | P2 | VERIFIED | A11 | `scripts/benchmark_aspic.py` | Families, backends, semantics, timeouts, completeness, JSON/CSV, environment | Benchmark smoke run | Audit §12 | Add more families/sizes |
| A20 | Literature-based tests | P2 | VERIFIED | A01–A03 | `tests/test_aspic_literature.py` | García example, Nixon diamond, Pollock red light, negation-as-failure contrary | 4 tests pass | Audit §11 | Add more published examples |
| A21 | First-order language | P3 | VERIFIED | A01 | `jiminy/aspic/first_order.py` | Terms, unification, safe grounding, limits | `tests/test_aspic_first_order.py` | Isolated optional layer: `Constant`/`Variable`/`Function`, `Atom`, `FirstOrderRule`/`GroundRule`, occurs-checked unification, `safe_ground` with safety checks and explicit limits, `to_literal` bridge; ground core unchanged. 14 tests pass | Extend with sorts/equality if needed |
| A22 | Quotient cycle literature validation | P2 | EXPERIMENTAL | A10 | `jiminy/aspic/arguments.py` | Compare quotient to published cyclic example | `test_aspic_arguments.py::test_canonical_cyclic_theory_quotient_is_experimental_approximation`, `test_cycle_unroll_exceeding_depth_raises_explicitly`, `test_acyclic_theory_unroll_is_complete` | Canonical rule cycle `p => q, q => p`: reject raises, quotient is finite but flagged incomplete/experimental, unroll raises an explicit depth limit. No published ASPIC+ semantics exists for cyclic *rule derivations* (arguments are finite rule sequences); attack-graph cycles are validated separately under A04 | Keep EXPERIMENTAL until a published rule-cycle semantics exists |
| A23 | Formal equivalence theorem | P3 | EXPERIMENTAL | A13 | `docs/JIMINY_ASPIC_CORRESPONDENCE.md`, `docs/JIMINY_ASPIC_RELATIONSHIP.md` | Prove/delimit restricted correspondence | `test_aspic_integration_policies.py::test_restricted_correspondence_without_attacks`, `test_restricted_correspondence_with_symmetric_attacks` | Restricted conjecture R (authority-only, total order, symmetric/empty attacks) stated and exhaustively checked for 3 heads; general case open with counterexamples (asymmetric attacks agree in only 630/3072 cases) | Prove/refute for asymmetric attacks with a unique preferred extension |
| A24 | External solver differential testing | P2 | VERIFIED | A12 | `jiminy/aspic/backends.py` | Agreement with external solver | `test_aspic_backends.py::test_sat_backend_matches_reference_on_random_frameworks` | With `python-sat` present: 11 backend tests pass; without it: 10 pass + 1 skip (absence handled) | Maintain an optional-solver CI job |
| A25 | TUI/visualization integration | P3 | VERIFIED | A16 | `tui/app/aspic_causal_render.py`, `tui/app/aspic_causal_panels.py`, `tui/app/app.py` | ASPIC+ graph panel and explanation view | `tests/test_tui_aspic_causal.py` (render smoke + headless app smoke) | TUI adds `AspicGraphPanel` (arguments/attacks/defeats/extensions), `CausalModelPanel` (variables/edges/equations/world), and `ExplanationPanel` distinguishing argumentative vs causal explanations; keys `a`/`c`/`x`. Limitations: text/ASCII only, causal model optional via JSON path, explanation view uses the first accepted conclusion and a default exogenous assignment | Add rendered image panels if desired |

## Status summary

- **VERIFIED:** A01–A12, A13–A21, A24–A25.
- **EXPERIMENTAL:** A22, A23.
- **BLOCKED:** none (the optional solver was verified in an isolated environment; absence is handled explicitly).
- **DEFERRED:** none.

## Next actions

1. Add more published ASPIC+ examples with exact expected results (A20).
2. Prove or refute the restricted JIMINY–ASPIC+ correspondence for asymmetric
   attacks with a unique preferred extension (A23; see
   `docs/JIMINY_ASPIC_CORRESPONDENCE.md`).
3. Integrate the optional first-order layer into a workflow (A21 is implemented
   as an isolated module; core integration is separate).
4. Keep quotient/unroll cycle modes EXPERIMENTAL until a published rule-cycle
   semantics exists (A22).
