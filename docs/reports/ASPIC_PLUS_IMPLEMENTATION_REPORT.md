# ASPIC+ Implementation Report — JIMINY

> **Superseded for status (Phase IV-B):** this historical record is preserved as
> an engineering log. Current status and verified test counts are in
> `JIMINY_PROJECT_STATUS.md` and `JIMINY_MASTER_ROADMAP.md`; the counts below are
> stale.
>
> Persistent engineering log. Update after every significant work block.
> Repository: `/home/odiseo/Projects/jiminyFramework/src/jiminy`
> Date: 2026-12-11
> Reference variant: Modgil & Prakken (2014), *The ASPIC+ framework for structured argumentation: a tutorial*, Argument & Computation 5(1), 1–46.

## 1. Executive summary

Initial assessment: JIMINY did **not** implement ASPIC+. It implemented a domain-specific normative argumentation model (Jiminy/JAIR) with norms, contrariety, priority-based defeat and several Dung-style semantics. There was no strict/defeasible rule distinction, no knowledge-base split into axioms and ordinary premises, no recursive argument construction with subarguments, no undermining/rebutting/undercutting taxonomy, no last-link/weakest-link preference orderings, and no formal ASPIC+ rationality-postulate validation.

The intervention adds a separate, opt-in `jiminy.aspic` package implementing a finite ASPIC+ variant, keeps the existing engine unchanged except for a lazy `Jiminy.to_aspic(context)` adapter, and adds 56 ASPIC+ tests. Existing tests remain green.

Results at the end of the initial intervention:

- Baseline: 33 tests passed (as reported by the first agent).
- Initial final: 89 tests passed (33 existing + 56 new), 0 failures.
- ASPIC+ tests: 56 passed in 0.34 s.
- Full suite: 89 passed in 30.53 s.
- Reproducible benchmark added and executed for 5–30 premises/rules.

**Phase II independent audit update (2026-12-12).** The independent audit found
and corrected formal defects in the initial intervention (contrariness
direction, classical-negation closure, preference-independent contrary attacks,
elitist set comparison, explanation verification, transposition closure,
JIMINY mapping policies, backends and CLI). At the start of the audit the
repository already had 89 passing tests, not 33; the initial report's baseline
was stale. After the audit corrections the suite has **153 passing tests**
(89 original + 64 new/extended), 0 failures, full suite in ~31.5 s. See
`ASPIC_PLUS_INDEPENDENT_AUDIT.md` for the full findings and evidence.

Final classification after the audit: **Category 5 — corrected and extended
functional implementation with explicit limitations**. The formal core is
implemented and independently validated for a documented finite ASPIC+ variant,
but it is not a complete implementation of every ASPIC+ variant (no first-order
language, optional/limited transposition closure, cyclic theories rejected or
approximated, optional external SAT solver).

## 2. Initial repository assessment

### 2.1 Source layout

- `jiminy/engine.py` — `Jiminy` class, normative argument generation, attack detection, priority/Dung-style semantics, narrative and causal explanations.
- `jiminy/norms.py` — `Norm(body, head, tau, stakeholder, id)` with `tau ∈ {c,r,p}`.
- `jiminy/arguments.py` — `Argument(premises, conclusion, origin_norm)`; no subarguments, no rule taxonomy.
- `jiminy/yaml_loader.py` — scenario loader for context, norms, contrariness, priorities, stakeholder authority.
- `jiminy/visualization/` — Graphviz visualizers for Jiminy arguments/attacks.
- `cli/jiminy_cli.py` — CLI for scenario evaluation.
- `tests/` — 33 tests covering loader, argument closure, conflicts, priority/grounded/preferred/stable/naive semantics, explanations, scenario behaviour.

### 2.2 Relevant existing functionality

- Argument generation: detachment from norms, constitutive closure to a fixpoint (`engine.py:135-174`).
- Attack: `B.hd ∈ χ(A.hd)` (`engine.py:187-195`), i.e. conclusion-level contrariety only.
- Priority defeat: conclusion priority comparison (`engine.py:284-436`).
- Grounded/preferred/stable/naive semantics: Dung-style computations over the generated argument set (`engine.py:690-972`).
- Explanation: narrative/causal traces (`engine.py:1035-1382`).
- Contrariness and priorities loaded from YAML (`yaml_loader.py:84-109`).

### 2.3 Evidence of absence of ASPIC+

A repository-wide search for `aspic`, `strict rule`, `defeasible`, `undercut`, `rebut`, `undermin`, `last-link`, `weakest-link` found no ASPIC+ implementation. The only hits were generic Dung terminology and bibliographic mentions in `docs/JAIR_SEMANTICS.md` (e.g. Prakken & Sartor references) and narrative strings in `engine.py`. There was no ASPIC+ data model, rule-name namespace, knowledge-base split, subargument structure, or formal attack taxonomy.

### 2.4 Git history

Recent commits add Doxygen docstrings, visualization, and a COMMA demo. No commit introduced ASPIC+ concepts.

### 2.5 Classification

**Category 1 — No implementado** at the start of the intervention. JIMINY was a normative argumentation engine inspired by formal argumentation, not an ASPIC+ implementation.

## 3. ASPIC+ formal specification used for the audit

The implemented variant follows the core definitions of Modgil & Prakken (2014):

### 3.1 Argumentation system

`AS = (L, \overline{}, Rs, Rd, ≤)` where:

- `L` is a set of literals closed under classical negation (`-`).
- `\overline{}` is a contrariness function on literals and defeasible rule names.
- `Rs` is a set of strict rules `φ1,...,φn -> ψ`.
- `Rd` is a set of defeasible rules `φ1,...,φn => ψ`, each with a unique name.
- `≤` is a partial order on defeasible rule names (and separately on ordinary premises).

### 3.2 Knowledge base

`K = (Kn, Kp)` where `Kn` are axioms (non-attackable premises) and `Kp` are ordinary premises (attackable). Preferences on ordinary premises are allowed. Contradictory knowledge is represented by contrary literals and conflicting rules; consistency is not assumed.

### 3.3 Arguments

Arguments are finite structures built recursively:

- premise argument for `φ ∈ K`;
- strict composition `A1,...,An -> ψ` when `Conc(Ai) -> ψ ∈ Rs`;
- defeasible composition `A1,...,An => ψ` when `Conc(Ai) => ψ ∈ Rd`.

Each argument records premises, conclusion, subarguments, top rule, all rules, all defeasible rules, and last defeasible rules (`LDR`). Cycles are detected; the default policy rejects cyclic derivations explicitly rather than returning a partial set. A finite quotient mode is available for experimentation.

### 3.4 Attacks

For arguments `A`, `B` and `B0 ∈ Sub(B)`:

- **Undermining**: `Conc(A)` is contrary to a premise of `B0` (only ordinary premises are attackable).
- **Rebutting**: `Conc(A)` is contrary to `Conc(B0)` where `B0` has a defeasible top rule (restricted variant; unrestricted is configurable).
- **Undercutting**: `Conc(A)` is contrary to the name of a defeasible rule used in `B0`.

The witness `B0` and attacked element are recorded.

### 3.5 Defeat

An attack becomes a defeat according to preferences:

- undercutting attacks are treated as defeats independently of preference by default (documented variant choice; configurable);
- undermining/rebutting attacks defeat when the attacker is not weaker than the witness under the selected ordering;
- last-link compares last defeasible rule sets, falling back to ordinary premises when both arguments are strict;
- weakest-link compares rule and premise sets together, with strict/firm special cases;
- partial order and incomparability are preserved; incomparable attackers are not weaker under the ASPIC+ “not weaker” reading and therefore defeat.

### 3.6 Abstract framework and semantics

The theory yields `AF = (A, Defeats)` with traceability from structured arguments to graph nodes. Semantics implemented: conflict-free, admissible, complete, grounded, preferred, stable, naive (maximal conflict-free). Acceptance is computed skeptically and credulously for arguments and conclusions.

### 3.7 Rationality postulates

Postulates are checked, not assumed:

- subargument closure;
- closure under strict rules;
- direct consistency;
- indirect consistency.

Their preconditions (transposition closure, knowledge-base consistency, empty preferences) are reported explicitly.

## 4. Initial compliance assessment

| Area | Initial state | Evidence |
|---|---|---|
| Argumentation system | MISSING | No strict/defeasible rule classes; `Norm.tau` is domain type, not rule strength. |
| Contrariness function | PARTIAL | `Jiminy.contrary()` maps conclusions to contrary conclusions; no rule-name contraries. |
| Knowledge base | MISSING | Context is a flat set; no axioms/ordinary-premise split or premise preferences. |
| Argument construction | PARTIAL | Detachment only; no subarguments, top rule, rule sets or recursive composition. |
| Attacks | MISSING | Only conclusion-level attack; no undermining/rebutting/undercutting. |
| Defeat | PARTIAL | Priority comparison only; no argument orderings, last-link/weakest-link. |
| Abstract framework | PARTIAL | Arguments and attacks exist implicitly, but no traceable AF object. |
| Semantics | PARTIAL | Grounded/preferred/stable/naive exist, but with Jiminy-specific shortcuts (e.g. merged preferred extensions, stable empty on symmetric cycles). |
| Acceptance | MISSING | No skeptical/credulous API for arguments/conclusions. |
| Rationality postulates | MISSING | No checks. |
| Explanations | PARTIAL | Narrative/causal explanations exist, but not tied to ASPIC+ attack/defeat traces. |
| Serialization/export | PARTIAL | Visualization only; no ASPIC+ serialization. |
| Integration | PARTIAL | Jiminy pipeline exists; no ASPIC+ adapter. |

## 5. Compliance matrix

States: `IMPLEMENTED`, `PARTIAL`, `MISSING`, `INCORRECT`, `UNVERIFIED`, `NOT_APPLICABLE`.
Priorities: `P0` formal correctness, `P1` functional, `P2` robustness/integration, `P3` extensions.

| Identificador | Requisito | Estado inicial | Evidencia | Prioridad | Acción propuesta | Estado final | Prueba asociada |
|---|---|---|---|---|---|---|---|
| ASPIC-AS-01 | Lenguaje lógico con negación | MISSING | No literal type; conclusions are strings. | P0 | Add `Literal` with classical negation. | IMPLEMENTED | `test_aspic_language.py::test_literal_negation` |
| ASPIC-AS-02 | Función de contrariedad | PARTIAL | `Jiminy.contrary()` only for conclusions. | P0 | Add explicit contrary relation incl. rule names. | IMPLEMENTED | `test_aspic_language.py::test_contrary_lookup_and_symmetry` |
| ASPIC-AS-03 | Reglas estrictas | MISSING | `Norm.tau` is c/r/p, not strict/defeasible. | P0 | Add `StrictRule`. | IMPLEMENTED | `test_aspic_language.py::test_rule_validation_and_kind` |
| ASPIC-AS-04 | Reglas derrotables con nombre | MISSING | Norm ids exist, but no rule-strength taxonomy. | P0 | Add named `DefeasibleRule`. | IMPLEMENTED | `test_aspic_language.py::test_rule_validation_and_kind` |
| ASPIC-KB-01 | Axiomas | MISSING | Context facts are undifferentiated. | P0 | Add `KnowledgeBase.axioms`. | IMPLEMENTED | `test_aspic_language.py::test_kb_disjointness_and_lookup` |
| ASPIC-KB-02 | Premisas ordinarias | MISSING | Context facts are undifferentiated. | P0 | Add `KnowledgeBase.premises`. | IMPLEMENTED | `test_aspic_language.py::test_kb_disjointness_and_lookup` |
| ASPIC-KB-03 | Preferencias entre premisas | MISSING | No premise preferences. | P1 | Add premise preference relation. | IMPLEMENTED | `test_aspic_attacks.py::test_premise_preference_defeat` |
| ASPIC-KB-04 | Preferencias entre reglas | PARTIAL | Conclusion priorities, not rule preferences. | P1 | Add rule preference relation. | IMPLEMENTED | `test_aspic_attacks.py::test_rule_preference_defeat` |
| ASPIC-KB-05 | Conocimiento contradictorio | PARTIAL | Contrariety exists, no consistency model. | P2 | Represent contraries and detect inconsistency. | IMPLEMENTED | `test_aspic_postulates.py::test_direct_consistency_detects_contrary_pair` |
| ASPIC-ARG-01 | Argumentos elementales | PARTIAL | Premise arguments not explicit. | P0 | Build premise arguments. | IMPLEMENTED | `test_aspic_arguments.py::test_premise_arguments` |
| ASPIC-ARG-02 | Argumentos compuestos | PARTIAL | Detachment only, no recursive structure. | P0 | Build strict/defeasible compositions. | IMPLEMENTED | `test_aspic_arguments.py::test_strict_chain_and_subarguments` |
| ASPIC-ARG-03 | Subargumentos | MISSING | No subargument structure. | P0 | Store children and subarguments. | IMPLEMENTED | `test_aspic_arguments.py::test_strict_chain_and_subarguments` |
| ASPIC-ARG-04 | Premisas y conclusión | PARTIAL | Premises/conclusion exist, but not recursively aggregated. | P0 | Aggregate premises recursively. | IMPLEMENTED | `test_aspic_arguments.py::test_defeasible_chain_and_ldr` |
| ASPIC-ARG-05 | Regla superior | MISSING | No top-rule concept. | P0 | Add `top_rule`. | IMPLEMENTED | `test_aspic_arguments.py::test_strict_chain_and_subarguments` |
| ASPIC-ARG-06 | Reglas derrotables usadas | MISSING | No rule set per argument. | P0 | Add `defeasible_rules`/`rules`. | IMPLEMENTED | `test_aspic_arguments.py::test_defeasible_chain_and_ldr` |
| ASPIC-ARG-07 | LDR | MISSING | No last-defeasible-rule set. | P0 | Add `last_defeasible_rules`. | IMPLEMENTED | `test_aspic_arguments.py::test_strict_top_rule_inherits_last_defeasible_rules` |
| ASPIC-ARG-08 | Ciclos | MISSING | No cycle handling. | P0 | Detect and raise `CyclicArgumentError`; optional quotient mode. | IMPLEMENTED | `test_aspic_arguments.py::test_cycle_rejected_by_default` |
| ASPIC-ARG-09 | Explosión combinatoria | MISSING | No limits. | P2 | Add explicit construction limits. | IMPLEMENTED | `test_aspic_arguments.py::test_construction_limit_is_explicit` |
| ASPIC-ATT-01 | Undermining | MISSING | No premise attack. | P0 | Detect undermining on ordinary premises. | IMPLEMENTED | `test_aspic_attacks.py::test_undermining` |
| ASPIC-ATT-02 | Rebutting | PARTIAL | Conclusion contrariety exists, but no argument witness. | P0 | Detect rebutting with witness. | IMPLEMENTED | `test_aspic_attacks.py::test_rebutting` |
| ASPIC-ATT-03 | Undercutting | MISSING | No rule-name attack. | P0 | Detect undercutting on defeasible rule names. | IMPLEMENTED | `test_aspic_attacks.py::test_undercutting_and_independence` |
| ASPIC-ATT-04 | Trazabilidad del objetivo | MISSING | Attack target not recorded. | P1 | Record witness and element. | IMPLEMENTED | `test_aspic_attacks.py::test_undercutting_and_independence` |
| ASPIC-DEF-01 | Ataque vs derrota | MISSING | No distinction. | P0 | Separate attack and defeat objects. | IMPLEMENTED | `test_aspic_attacks.py::test_attack_vs_defeat_with_preference` |
| ASPIC-DEF-02 | Resolución por preferencias | PARTIAL | Conclusion priority only. | P0 | Resolve undermining/rebutting with preferences. | IMPLEMENTED | `test_aspic_attacks.py::test_preference_defeat` |
| ASPIC-DEF-03 | Ataques independientes | MISSING | No independent attacks. | P0 | Make undercutting independent by default. | IMPLEMENTED | `test_aspic_attacks.py::test_undercutting_and_independence` |
| ASPIC-DEF-04 | Comparación de argumentos | MISSING | No argument ordering. | P0 | Implement `is_weaker`. | IMPLEMENTED | `test_aspic_attacks.py::test_last_link_and_weakest_link_differ` |
| ASPIC-DEF-05 | Last-link | MISSING | No ordering. | P0 | Implement last-link. | IMPLEMENTED | `test_aspic_attacks.py::test_last_link_and_weakest_link_differ` |
| ASPIC-DEF-06 | Weakest-link | MISSING | No ordering. | P0 | Implement weakest-link. | IMPLEMENTED | `test_aspic_attacks.py::test_last_link_and_weakest_link_differ` |
| ASPIC-DEF-07 | Preferencias parciales/incomparabilidad | MISSING | Numeric total order. | P1 | Preserve partial order and incomparability. | IMPLEMENTED | `test_aspic_attacks.py::test_incomparable_attack_is_defeat_under_not_weaker_reading` |
| ASPIC-AF-01 | Conjunto de argumentos | PARTIAL | Generated arguments exist, no AF object. | P1 | Add `ArgumentationFramework`. | IMPLEMENTED | `test_aspic_semantics.py::test_framework_and_traceability` |
| ASPIC-AF-02 | Relación de derrota | PARTIAL | Attack only. | P1 | Add defeat relation. | IMPLEMENTED | `test_aspic_semantics.py::test_framework_and_traceability` |
| ASPIC-AF-03 | Grafo dirigido | MISSING | No AF graph export. | P2 | Add DOT export. | IMPLEMENTED | `test_aspic_explanations.py::test_framework_json_and_dot_export` |
| ASPIC-AF-04 | Trazabilidad estructurada→nodo | MISSING | No mapping. | P1 | Keep argument IDs and mapping. | IMPLEMENTED | `test_aspic_semantics.py::test_framework_and_traceability` |
| ASPIC-SEM-01 | Conflict-free | PARTIAL | Check exists, but over attacks only. | P1 | Implement defeat-based conflict-free. | IMPLEMENTED | `test_aspic_semantics.py::test_conflict_free` |
| ASPIC-SEM-02 | Admissible | PARTIAL | Exists with Jiminy shortcuts. | P1 | Implement standard admissible. | IMPLEMENTED | `test_aspic_semantics.py::test_admissible` |
| ASPIC-SEM-03 | Complete | MISSING | Not exposed. | P0 | Implement complete. | IMPLEMENTED | `test_aspic_semantics.py::test_complete_extensions_on_mutual_attack` |
| ASPIC-SEM-04 | Grounded | PARTIAL | Exists. | P1 | Reuse standard fixed point. | IMPLEMENTED | `test_aspic_semantics.py::test_grounded_empty_on_mutual_attack` |
| ASPIC-SEM-05 | Preferred | PARTIAL | Merges extensions, not standard. | P1 | Keep separate maximal admissible sets. | IMPLEMENTED | `test_aspic_semantics.py::test_preferred_extensions_are_not_merged` |
| ASPIC-SEM-06 | Stable | PARTIAL | Shortcuts for symmetric cycles. | P1 | Implement standard stable. | IMPLEMENTED | `test_aspic_semantics.py::test_no_stable_extension_on_odd_cycle` |
| ASPIC-SEM-07 | Aceptación escéptica/crédula | MISSING | No API. | P1 | Add `AcceptanceResult`. | IMPLEMENTED | `test_aspic_semantics.py::test_acceptance_skeptical_and_credulous` |
| ASPIC-RAT-01 | Cierre bajo subargumentos | MISSING | No check. | P1 | Add postulate check. | IMPLEMENTED | `test_aspic_postulates.py::test_subargument_closure_on_simple_chain` |
| ASPIC-RAT-02 | Cierre bajo reglas estrictas | MISSING | No check. | P1 | Add postulate check. | IMPLEMENTED | `test_aspic_postulates.py::test_strict_closure_holds_for_closed_extension` |
| ASPIC-RAT-03 | Consistencia directa | MISSING | No check. | P1 | Add postulate check. | IMPLEMENTED | `test_aspic_postulates.py::test_direct_consistency_detects_contrary_pair` |
| ASPIC-RAT-04 | Consistencia indirecta | MISSING | No check. | P1 | Add postulate check. | IMPLEMENTED | `test_aspic_postulates.py::test_indirect_consistency_detects_strict_derived_contradiction` |
| ASPIC-EXP-01 | Why accepted/rejected | PARTIAL | Narrative only. | P2 | Add structured explanation API. | IMPLEMENTED | `test_aspic_explanations.py::test_why_accepted_and_supporting_trace` |
| ASPIC-EXP-02 | Premisas/reglas | MISSING | No ASPIC+ trace. | P2 | Expose premises/rules. | IMPLEMENTED | `test_aspic_explanations.py::test_why_accepted_and_supporting_trace` |
| ASPIC-EXP-03 | Ataques/derrotas | MISSING | No ASPIC+ trace. | P2 | Expose attack/defeat trace. | IMPLEMENTED | `test_aspic_explanations.py::test_why_rejected_and_attack_trace` |
| ASPIC-EXP-04 | Preferencias | MISSING | No ASPIC+ preference trace. | P2 | Expose preference reasons. | IMPLEMENTED | `test_aspic_explanations.py::test_why_accepted_and_supporting_trace` |
| ASPIC-EXP-05 | Sensibilidad | MISSING | No what-if analysis. | P3 | Add remove-premise/rule analysis. | IMPLEMENTED | `test_aspic_explanations.py::test_sensitivity_analysis_finds_premise_removal` |
| ASPIC-SER-01 | Serialización | MISSING | No ASPIC+ serialization. | P2 | Add dict/JSON/YAML round-trip. | IMPLEMENTED | `test_aspic_explanations.py::test_json_roundtrip_preserves_theory` |
| ASPIC-VIS-01 | Exportación de grafo | MISSING | Jiminy visualizer only. | P2 | Add DOT export. | IMPLEMENTED | `test_aspic_explanations.py::test_framework_json_and_dot_export` |
| ASPIC-INT-01 | Integración con Jiminy | PARTIAL | Separate engine. | P2 | Add `Jiminy.to_aspic`. | IMPLEMENTED | `test_aspic_integration.py::test_jiminy_to_aspic_adapter_preserves_acceptance` |

## 6. Architecture and design decisions

1. **New opt-in package** `jiminy/aspic/` rather than modifying `engine.py`. This preserves existing semantics and avoids architectural regressions.
2. **Immutable dataclasses** for literals, rules, arguments, attacks, defeats and framework nodes. Deterministic ordering supports reproducible tests and serialization.
3. **Explicit errors for limits/cycles** (`CyclicArgumentError`, `ArgumentConstructionLimit`, `SemanticsLimit`) so partial results are never presented as complete.
4. **Attack/defeat separation** with witness and element traceability.
5. **Undercutting independent of preference** by default; configurable `undercut_independent=False` for the alternative reading.
6. **Semantics kept separate** from structured construction, mirroring ASPIC+’s AF layer.
7. **No new dependencies**; JSON/YAML/DOT use standard library and existing PyYAML.
8. **JIMINY adapter** maps norms to defeasible rules and conclusion priorities to rule preferences; it does not change Jiminy’s own evaluation.
9. **Cycle policy**: default reject, optional finite quotient, bounded unroll. Limits raise errors.
10. **Partial preferences**: `PreferenceRelation` is transitively closed and rejects cycles; incomparability is preserved.

## 7. Implementation plan

Saved at `docs/superpowers/plans/2026-12-11-aspic-plus.md`. Tasks: language/KB, argument construction, attacks/preferences, semantics, explanations/serialization, Jiminy integration, literature/postulate tests, benchmarks/documentation. All tasks were executed inline.

## 8. Implemented functionality

### 8.1 Language and knowledge base

- `Literal` with classical negation (`-`, accepts `¬`).
- `Rule`, `StrictRule`, `DefeasibleRule`.
- `KnowledgeBase` with disjoint axioms/ordinary premises and descriptions.
- `Contrariness` with asymmetric pairs and mapping import.

### 8.2 Argument construction

- Premise arguments for axioms and ordinary premises.
- Recursive strict/defeasible composition.
- Premises, ordinary premises, conclusion, children, subarguments.
- Top rule, all rules, all defeasible rules, last defeasible rules, depth.
- Deterministic IDs and canonical deduplication.
- Cycle detection (`CyclicArgumentError`) and finite quotient mode.
- Explicit `max_arguments`, `max_candidates`, `max_depth` limits.

### 8.3 Attacks and defeats

- Undermining on ordinary premise arguments.
- Rebutting on defeasible top-rule arguments; optional unrestricted rebut.
- Undercutting on defeasible rule names.
- Attack witness, element and preference-independence trace.
- Defeat resolution via last-link/weakest-link, elitist/democratic set comparison.
- Partial preferences and incomparability.
- Undercutting independent by default; configurable.

### 8.4 Abstract framework and semantics

- `ArgumentationFramework` with arguments, attacks, defeats, by-id map and adjacency.
- Conflict-free, admissible, complete, grounded, preferred, stable, naive.
- `AcceptanceResult` with skeptical/credulous arguments and conclusions, statuses.
- Explicit `SemanticsLimit` for subset enumeration.

### 8.5 Rationality postulates

- Subargument closure.
- Strict closure.
- Direct consistency.
- Indirect consistency.
- Preconditions: transposition closure, KB consistency, empty preferences.

### 8.6 Explanations

- `explain_conclusion` with accepted/rejected status, supporting premises, applied rules, attackers, defeats, preferences, extensions and narrative.
- `why_accepted`, `why_rejected`.
- `sensitivity_analysis` for single premise/rule removals.
- All structured explanations marked `verifiable=True`.

### 8.7 Serialization and visualization

- Theory dict/JSON/YAML round-trip.
- Framework dict/JSON.
- DOT export with argument nodes and defeat edges.

### 8.8 Jiminy integration

- `from_jiminy(jim, context)` and lazy `Jiminy.to_aspic(context)`.
- Jiminy norms → defeasible ASPIC+ rules.
- Active context → ASPIC+ axioms.
- Jiminy contrariety → ASPIC+ contrariness.
- Conclusion priorities → rule preferences; stakeholder authority tie-breaker with cycle fallback.

### 8.9 Tests, benchmark and docs

- 56 ASPIC+ tests across 8 files.
- `scripts/benchmark_aspic.py`.
- `docs/ASPIC_PLUS.md`, README section, Doxygen module/API entries.

## 9. Created and modified files

### Created

- `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`
- `docs/superpowers/plans/2026-12-11-aspic-plus.md`
- `docs/ASPIC_PLUS.md`
- `jiminy/aspic/__init__.py`
- `jiminy/aspic/language.py`
- `jiminy/aspic/arguments.py`
- `jiminy/aspic/preferences.py`
- `jiminy/aspic/attacks.py`
- `jiminy/aspic/semantics.py`
- `jiminy/aspic/theory.py`
- `jiminy/aspic/explanations.py`
- `jiminy/aspic/serialization.py`
- `jiminy/aspic/integration.py`
- `scripts/benchmark_aspic.py`
- `tests/test_aspic_language.py`
- `tests/test_aspic_arguments.py`
- `tests/test_aspic_attacks.py`
- `tests/test_aspic_semantics.py`
- `tests/test_aspic_explanations.py`
- `tests/test_aspic_integration.py`
- `tests/test_aspic_literature.py`
- `tests/test_aspic_postulates.py`

### Modified

- `jiminy/engine.py` — added lazy `Jiminy.to_aspic(context)` adapter.
- `jiminy/__init__.py` — exported ASPIC+ public classes.
- `README.md` — added ASPIC+ subsystem section and repository entries.
- `docs/mainpage.dox` — added ASPIC+ module/API entries.

### Pre-existing untracked files (not part of this intervention)

`.venv/`, `Example.md`, `notebooks/Example.py`, notebook backups, `scenarios/jair_alt.yaml`.

## 10. Integration with JIMINY

- `Jiminy.to_aspic(context)` lazily imports `from_jiminy`; it does not mutate the Jiminy engine.
- `from_jiminy` maps:
  - norms → defeasible rules (`norm.id` or generated unique name);
  - active context → axioms;
  - `jim.contrariness` → `Contrariness`;
  - conclusion priorities → rule preferences between conflicting rules;
  - stakeholder authority → tie-breaker, with fallback to conclusion-only preferences if a cycle would occur.
- Existing Jiminy methods and tests are unchanged. Integration test confirms the adapter preserves acceptance for a simple scenario and does not modify engine state.

## 11. Test cases and expected results

| Test file | Cases |
|---|---|
| `test_aspic_language.py` | literal negation, invalid literals, rule validation, KB disjointness, contrary lookup, mapping import. |
| `test_aspic_arguments.py` | premise arguments, strict chain, defeasible chain, LDR, strict top rule inheritance, empty-antecedent rule, cycle rejection, quotient mode, construction limit, duplicate rule names, deterministic IDs. |
| `test_aspic_attacks.py` | undermining, rebutting, undercutting, undercut independence, attack vs defeat, rule preference, premise preference, last-link vs weakest-link, incomparability, mutual defeats. |
| `test_aspic_semantics.py` | framework traceability, conflict-free, admissible, complete, grounded, preferred (not merged), stable, no stable on odd cycle, skeptical/credulous acceptance, semantics limit. |
| `test_aspic_explanations.py` | why accepted, why rejected, structured explanation, sensitivity analysis, JSON round-trip, YAML round-trip, JSON/DOT export. |
| `test_aspic_integration.py` | conversion, adapter acceptance, no mutation of Jiminy state, real YAML scenario adapter. |
| `test_aspic_literature.py` | Garcia–Prakken–Simari example arguments/attacks; Nixon diamond preferred extensions and credulous acceptance. |
| `test_aspic_postulates.py` | subargument closure, missing subargument, strict closure, direct consistency, indirect consistency, transposition precondition. |

All expected results matched actual results.

## 12. Actual test execution results

```text
$ .venv/bin/python -m pytest tests/test_aspic_*.py -q
....................................................... [100%]
56 passed in 0.34s
```

```text
$ .venv/bin/python -m pytest -q
........................................................................ [ 81%]
................ [100%]
89 passed in 30.53s
```

```text
$ .venv/bin/python -m compileall -q jiminy/aspic scripts/benchmark_aspic.py
OK
```

Baseline before intervention: 33 passed. No failures. No tests were skipped or xfailed.

## 13. Performance evaluation

Command:

```bash
.venv/bin/python scripts/benchmark_aspic.py --sizes 5 10 15 20 25 30 --repeat 3
```

The generated theory for `n` has `n` axioms, `2n` defeasible rules, `3n` arguments (n premise + n q + n -q), and mutual attacks between each q/-q pair. Times are averages over 3 runs; memory is peak traced allocation for construction.

| n | arguments | construction (s) | attacks (s) | defeats (s) | grounded (s) | peak memory (bytes) |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 15 | 0.002209 | 0.000366 | 0.000066 | 0.000819 | 54,806 |
| 10 | 30 | 0.004212 | 0.001221 | 0.000124 | 0.003009 | 67,986 |
| 15 | 45 | 0.006253 | 0.002674 | 0.000162 | 0.006690 | 100,104 |
| 20 | 60 | 0.008264 | 0.004631 | 0.000219 | 0.011769 | 131,062 |
| 25 | 75 | 0.012642 | 0.007195 | 0.000266 | 0.018426 | 167,382 |
| 30 | 90 | 0.012401 | 0.010378 | 0.000325 | 0.026599 | 197,578 |

Observations:

- Attack discovery grows roughly quadratically with argument count.
- Grounded computation grows with argument count and defeat density.
- Construction memory grows linearly in this benchmark.
- Preferred/stable/complete/naive enumeration is exponential and guarded by `max_subsets`; the benchmark intentionally uses grounded for the larger sizes.
- No performance shortcuts compromise formal correctness; limits raise errors.

## 14. Known limitations

- Ground propositional literals only; no first-order terms or unification.
- No automatic transposition closure; the precondition is reported, not applied.
- Complete/preferred/stable/naive enumeration is exponential; `SemanticsLimit` is raised above `max_subsets`.
- Cyclic theories are rejected by default; quotient mode is an experimental finite abstraction.
- Undercutting independence is a documented variant choice, not the only possible ASPIC+ reading.
- Incomparability follows “not weaker” semantics; a strict-preference-only variant is not separately exposed.
- The Jiminy adapter is a pragmatic mapping, not a formal equivalence theorem.
- No ASPIC+ CLI subcommand or TUI integration yet.
- No packaging metadata (`pyproject.toml`); tests run from the repository root.

## 15. Technical debt

- Existing `engine.py` contains Jiminy-specific semantic shortcuts and debug prints; left unchanged to avoid regressions.
- Existing tests do not validate ASPIC+; new tests are separate.
- `ArgumentationTheory.language` includes rule names as literals in its current form; acceptable for internal use but could be refined.
- No automated transposition closure or strict-rule normalization.
- Quotient cycle mode is not yet validated against a published cyclic ASPIC+ example.
- Benchmark covers grounded only for larger sizes; no SAT/ASP solver integration.

## 16. Pending tasks

Each task includes identifier, description, priority, reason not completed, affected files, dependencies, proposal, acceptance criteria and required tests.

### PENDING-01 — ASPIC+ CLI subcommand

- **Description:** Add `python -m cli.jiminy_cli --aspic ...` or a separate CLI entry point.
- **Priority:** P3.
- **Reason not completed:** Core library and tests were prioritised; CLI integration is a presentation-layer extension.
- **Files:** `cli/jiminy_cli.py`, `docs/ASPIC_PLUS.md`, `README.md`.
- **Dependencies:** `jiminy.aspic.theory`, `jiminy.aspic.serialization`.
- **Proposal:** Load a JSON/YAML ASPIC+ theory, compute semantics, print acceptance and explanations; optionally write DOT.
- **Acceptance criteria:** CLI produces deterministic output for a sample theory; exit codes distinguish parse/limit errors.
- **Tests:** CLI smoke test, invalid-theory test, DOT output test.

### PENDING-02 — First-order / non-ground language

- **Description:** Support predicate terms and unification.
- **Priority:** P3.
- **Reason not completed:** The current variant is explicitly ground propositional; adding unification is a large architectural extension.
- **Files:** `jiminy/aspic/language.py`, `jiminy/aspic/arguments.py`, tests.
- **Dependencies:** A term/unification layer.
- **Proposal:** Introduce `Term`, `Atom`, substitution and ground instantiation; keep ground mode as default.
- **Acceptance criteria:** Ground and non-ground examples produce correct arguments; no regression in ground tests.
- **Tests:** Unification, instantiation, variable safety, non-ground attack examples.

### PENDING-03 — Automatic transposition closure

- **Description:** Compute closure of strict rules under transposition before evaluation.
- **Priority:** P2.
- **Reason not completed:** Precondition is currently reported rather than applied; closure semantics need explicit policy.
- **Files:** `jiminy/aspic/theory.py`, `jiminy/aspic/serialization.py`, tests.
- **Dependencies:** `Rule`, `Literal`.
- **Proposal:** Add `transposition=True` option to `ArgumentationTheory` that generates transposed strict rules and records them in metadata.
- **Acceptance criteria:** Postulate report shows transposition closed; arguments/attacks match published examples.
- **Tests:** Transposition closure test, duplicate rule suppression, postulate report.

### PENDING-04 — Validate quotient cycle mode against literature

- **Description:** Compare `cycle_policy="quotient"` results with a published cyclic ASPIC+ example.
- **Priority:** P2.
- **Reason not completed:** No canonical cyclic example was available in the repository; quotient mode is documented as experimental.
- **Files:** `jiminy/aspic/arguments.py`, `tests/test_aspic_arguments.py`.
- **Dependencies:** A published cyclic example and expected extensions.
- **Proposal:** Encode the example, compare quotient argument set and semantics; document divergence if any.
- **Acceptance criteria:** Test documents exact expected quotient behaviour; no silent partial result.
- **Tests:** Cyclic quotient literature test.

### PENDING-05 — Attack-based conflict-free option

- **Description:** Expose `conflict_free="attack"` in addition to defeat-based conflict-free.
- **Priority:** P3.
- **Reason not completed:** Default defeat-based conflict-free matches the implemented AF; attack-based is a variant.
- **Files:** `jiminy/aspic/semantics.py`, `jiminy/aspic/theory.py`, tests.
- **Dependencies:** `Attack`, `Defeat`.
- **Proposal:** Add a `conflict_free_basis` parameter to semantics and acceptance.
- **Acceptance criteria:** Both bases available; documented difference.
- **Tests:** Attack-based vs defeat-based conflict-free example.

### PENDING-06 — Formal Jiminy–ASPIC+ equivalence study

- **Description:** Prove or delimit the relationship between Jiminy’s normative semantics and the ASPIC+ mapping.
- **Priority:** P3.
- **Reason not completed:** Requires a formal paper-level analysis, not just code.
- **Files:** `docs/ASPIC_PLUS.md`, report.
- **Dependencies:** Formal definitions of Jiminy semantics.
- **Proposal:** State mapping assumptions, identify divergences, add property-based tests for agreed cases.
- **Acceptance criteria:** Documented theorem/limitation; tests cover stated equivalence cases.
- **Tests:** Property-based equivalence tests for restricted scenarios.

### PENDING-07 — Scalable preferred/stable computation

- **Description:** Replace subset enumeration with SAT/ASP or dedicated algorithms for preferred/stable/complete.
- **Priority:** P2.
- **Reason not completed:** Avoided adding dependencies; correctness-first implementation uses explicit limits.
- **Files:** `jiminy/aspic/semantics.py`, `scripts/benchmark_aspic.py`.
- **Dependencies:** Optional solver dependency or custom algorithm.
- **Proposal:** Add an optional solver backend; keep current enumeration as reference.
- **Acceptance criteria:** Same results on test suite; improved scaling; explicit limits still enforced.
- **Tests:** Differential tests against enumeration on small frameworks; benchmark.

### PENDING-08 — Packaging metadata

- **Description:** Add `pyproject.toml` for installable package and test configuration.
- **Priority:** P3.
- **Reason not completed:** Repository currently runs from root with `.venv`.
- **Files:** `pyproject.toml`, README.
- **Dependencies:** None.
- **Proposal:** Define package metadata, extras, pytest config.
- **Acceptance criteria:** `pip install -e .` works; tests run without path hacks.
- **Tests:** Installation smoke test in CI.

### PENDING-09 — More published ASPIC+ examples

- **Description:** Encode additional tutorial examples, especially undercutting/undermining and preference variants.
- **Priority:** P2.
- **Reason not completed:** Two literature examples were reproduced; more require exact source texts/expected outputs.
- **Files:** `tests/test_aspic_literature.py`, docs.
- **Dependencies:** Source examples.
- **Proposal:** Add examples with expected arguments, attacks, defeats, extensions and source citations.
- **Acceptance criteria:** Each example states source and expected results; tests pass.
- **Tests:** One test per example.

### PENDING-10 — TUI/visualization integration

- **Description:** Show ASPIC+ arguments/attacks/defeats in the existing TUI or Graphviz pipeline.
- **Priority:** P3.
- **Reason not completed:** Core library and DOT export were prioritised.
- **Files:** `tui/`, `jiminy/visualization/`, docs.
- **Dependencies:** `ArgumentationFramework.to_dot`, TUI graph panel.
- **Proposal:** Add an ASPIC+ graph panel and structured explanation view.
- **Acceptance criteria:** Graph renders arguments and defeat edges; explanation panel shows trace.
- **Tests:** Snapshot/string tests for DOT; TUI smoke test.

## 17. Bibliographic references

- Modgil, S., & Prakken, H. (2014). *The ASPIC+ framework for structured argumentation: a tutorial*. Argument & Computation, 5(1), 1–46.
- Dung, P. M. (1995). *On the acceptability of arguments and its fundamental role in nonmonotonic reasoning, logic programming and n-person games*. Artificial Intelligence, 77(2), 321–357.
- Liao, B., Pardo, P., Slavkovik, M., & van der Torre, L. (2023). *The Jiminy Advisor: Moral Agreements among Stakeholders Based on Norms and Argumentation*. JAIR.
- Prakken, H., & Sartor, G. (1997). *Argument-based extended logic programming with defeasible priorities*. Journal of Applied Non-Classical Logics, 7(1–2), 25–75.
- Caminada, M., & Amgoud, L. (2007). *On the evaluation of argumentation formalisms*. Artificial Intelligence, 171(5–6), 286–310.
- García, A. J., Prakken, H., & Simari, G. R. (2019). *A Comparative Study of Some Central Notions of ASPIC+ and DeLP*. Theory and Practice of Logic Programming (arXiv:1909.02810). Used for the reproduced Example 1.

## 18. Final compliance assessment

**Category 5 — Implementación funcional con limitaciones.**

Justification:

- The formal core of ASPIC+ is implemented: language, contrariness, strict/defeasible rules, KB split, recursive arguments with subarguments/LDR, three attack types, attack/defeat separation, last-link/weakest-link, AF construction, Dung semantics, skeptical/credulous acceptance, rationality checks.
- The implementation is validated by 153 tests, including published ASPIC+ examples (García–Prakken–Simari, Nixon diamond, Pollock red light, negation-as-failure contrary), exhaustive differential semantics tests and explanation-verification negative tests.
- It is not a complete implementation of every ASPIC+ variant: ground language only, no first-order unification, no automatic transposition closure, cyclic theories rejected by default, exponential semantics guarded by limits, and undercutting independence is a documented variant choice.
- The Jiminy adapter is pragmatic and does not claim formal equivalence.

No requirement was declared implemented solely because a class or function with a related name exists; each implemented row has an associated test.

## 19. Instructions to resume development

1. Read this report and `docs/superpowers/plans/2026-12-11-aspic-plus.md`.
2. Run `.venv/bin/python -m pytest -q` to confirm the baseline (89 passed at the time of writing).
3. Read `docs/ASPIC_PLUS.md` for the formal variant and API.
4. Pick a pending task from section 16, write a failing test first, then implement.
5. Update sections 8–12 and the compliance matrix after each significant block.
6. Do not commit or push unless explicitly requested.
7. For new literature examples, record source, theory, expected arguments, attacks, defeats, extensions and actual results.

## 20. Final implementation checklist

- [x] Language and contrariness
- [x] Strict/defeasible rules
- [x] Knowledge base with axioms/ordinary premises
- [x] Premise and rule preferences
- [x] Recursive argument construction with subarguments
- [x] Cycle detection and explicit limits
- [x] Undermining/rebutting/undercutting
- [x] Attack/defeat distinction
- [x] Last-link/weakest-link
- [x] AF construction and traceability
- [x] Conflict-free/admissible/complete/grounded/preferred/stable
- [x] Skeptical/credulous acceptance
- [x] Rationality postulates
- [x] Structured explanations
- [x] Serialization and DOT export
- [x] Jiminy integration
- [x] Literature tests
- [x] Benchmarks
- [x] Documentation
- [x] Full test suite green
- [x] Report updated
- [x] ASPIC+ CLI subcommand (PENDING-01) — implemented in Phase II
- [ ] First-order language (PENDING-02) — deferred
- [x] Automatic transposition closure (PENDING-03) — configurable in Phase II
- [x] Scalable semantics backend (PENDING-07) — reference/native/optional SAT
- [ ] TUI visualization (PENDING-10) — deferred

## 21. Phase II independent audit corrections

The independent audit corrected the following defects (full evidence in
`ASPIC_PLUS_INDEPENDENT_AUDIT.md`):

1. **Contrariness direction**: attacks now use `Conc(A) in \overline{phi}`;
   asymmetric contrariness is handled correctly.
2. **Classical negation**: built into the contrariness relation; every literal
   has a contradictory.
3. **Preference-independent contrary attacks**: contrary rebuts/undermines now
   defeat regardless of preference; contradictory attacks remain
   preference-dependent.
4. **Elitist set comparison**: corrected to Modgil & Prakken Definition 19.
5. **Conflict-free semantics**: now returns all conflict-free sets; naive
   returns the maximal ones.
6. **No-extension acceptance**: explicit `no_extensions`/`extensions_exist`
   and a documented vacuous-truth method.
7. **Explanation verification**: added `verify_explanation` with machine-readable
   results and negative tests; `verifiable` is distinguished from `verified`.
8. **Transposition closure**: configurable, with provenance and limits.
9. **Postulate scope**: checks one extension or all computed extensions.
10. **Cycle diagnostics**: `ArgumentConstructionResult` with completeness flags.
11. **JIMINY mapping**: corrected direction, constitutive→strict default,
    preference policies (`auto`/`conclusion`/`stakeholder`/`combined`/`none`),
    chaining policies, and diagnostics; no equivalence claim.
12. **Engineering**: CLI, packaging metadata, CI workflow, pluggable backends,
    extended reproducible benchmark.

New verification artefacts:

- `tests/reference_semantics.py` (independent Dung evaluator).
- `tests/test_aspic_semantics_reference.py` (exhaustive differential tests).
- `tests/test_aspic_backends.py` (backend differential tests).
- `tests/test_aspic_explanation_verification.py` (positive/negative verifier
  tests).
- `tests/test_aspic_transposition.py`.
- `tests/test_aspic_integration_policies.py`.
- `tests/test_aspic_metamorphic.py`.
- `tests/test_aspic_cli.py`.
- Extended `tests/test_aspic_literature.py`.

Final actual result:

```text
$ .venv/bin/python -m pytest -q
153 passed in 31.55s
```
