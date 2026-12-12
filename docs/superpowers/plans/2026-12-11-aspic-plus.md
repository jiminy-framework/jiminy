# ASPIC+ Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a formally grounded ASPIC+ subsystem to JIMINY without changing existing normative semantics.

**Architecture:** A new `jiminy.aspic` package holds the ASPIC+ language, rules, knowledge base, argument construction, attack/defeat resolution, Dung semantics, explanations, serialization and JIMINY conversion. The existing `Jiminy` engine remains untouched except for a lazy `to_aspic()` adapter.

**Tech Stack:** Python 3.10, dataclasses, pytest, PyYAML (already present), standard-library JSON/DOT export.

**Spec:** User request in this session; formal reference Modgil & Prakken (2014), *The ASPIC+ framework for structured argumentation: a tutorial*.

## Global Constraints

- Do not remove or alter existing JIMINY behaviour.
- Keep Python 3.10 compatibility.
- Avoid new runtime dependencies.
- No git commits or remote pushes.
- Formal limits must raise explicit errors, never return partial results as complete.
- Tests run with `.venv/bin/python -m pytest`.

## Review Focus

- Cyclic rule theories must not silently produce an incomplete argument set.
- Partial/incomparable preferences must be handled explicitly.
- Undercutting attacks must be distinguishable from preference-dependent defeats.
- Multiple preferred/stable extensions must remain separate, not merged.
- Explanations must be traceable to real arguments, attacks and defeats.

---

### Task 1: Language, rules and knowledge base

**Files:**
- Create: `jiminy/aspic/__init__.py`
- Create: `jiminy/aspic/language.py`
- Test: `tests/test_aspic_language.py`

**Interfaces:**
- Produces: `Literal`, `Rule`, `StrictRule`, `DefeasibleRule`, `KnowledgeBase`, `ContraryRelation`.

- [ ] Write tests for literal negation, strict/defeasible rule validation, KB disjointness and contrary lookup.
- [ ] Run tests and watch them fail because the module does not exist.
- [ ] Implement the data classes with validation and deterministic sorting.
- [ ] Run tests until green.

### Task 2: Argument construction

**Files:**
- Create: `jiminy/aspic/arguments.py`
- Test: `tests/test_aspic_arguments.py`

**Interfaces:**
- Consumes: `Literal`, `Rule`, `KnowledgeBase`.
- Produces: `Argument`, `ArgumentBuilder`, `CyclicArgumentError`, `ArgumentConstructionLimit`.

- [ ] Write tests for premise arguments, strict chains, defeasible chains, subarguments, top rule, LDR and cycle rejection.
- [ ] Run tests and watch them fail.
- [ ] Implement fixpoint construction with canonical deduplication and explicit limits.
- [ ] Run tests until green.

### Task 3: Attacks, preferences and defeats

**Files:**
- Create: `jiminy/aspic/attacks.py`
- Create: `jiminy/aspic/preferences.py`
- Test: `tests/test_aspic_attacks.py`

**Interfaces:**
- Consumes: `Argument`, `ArgumentationTheory`-style rule/premise preference data.
- Produces: `Attack`, `Defeat`, `find_attacks`, `resolve_defeats`, `is_weaker`, `last_link`, `weakest_link`.

- [ ] Write tests for undermining, rebutting, undercutting, preference-dependent defeat, independent undercutting, last-link and weakest-link differences, incomparability.
- [ ] Run tests and watch them fail.
- [ ] Implement attack discovery over every subargument and preference resolution.
- [ ] Run tests until green.

### Task 4: Theory orchestration and Dung semantics

**Files:**
- Create: `jiminy/aspic/theory.py`
- Create: `jiminy/aspic/semantics.py`
- Test: `tests/test_aspic_semantics.py`

**Interfaces:**
- Consumes: all previous modules.
- Produces: `ArgumentationTheory`, `ArgumentationFramework`, `AcceptanceResult`, semantics functions.

- [ ] Write tests for conflict-free, admissible, complete, grounded, preferred, stable, skeptical and credulous acceptance.
- [ ] Run tests and watch them fail.
- [ ] Implement the theory pipeline and semantics.
- [ ] Run tests until green.

### Task 5: Explanations, serialization and graph export

**Files:**
- Create: `jiminy/aspic/explanations.py`
- Create: `jiminy/aspic/serialization.py`
- Test: `tests/test_aspic_explanations.py`

**Interfaces:**
- Consumes: `ArgumentationTheory`, `ArgumentationFramework`, `AcceptanceResult`.
- Produces: `explain_conclusion`, `why_accepted`, `why_rejected`, `sensitivity_analysis`, `to_dict`, `from_dict`, `to_json`, `to_dot`.

- [ ] Write tests for structured explanation fields, JSON round-trip and DOT edges.
- [ ] Run tests and watch them fail.
- [ ] Implement traceable explanations and serialization.
- [ ] Run tests until green.

### Task 6: JIMINY integration and public exports

**Files:**
- Create: `jiminy/aspic/integration.py`
- Modify: `jiminy/engine.py` (add lazy `to_aspic`)
- Modify: `jiminy/__init__.py`
- Test: `tests/test_aspic_integration.py`

**Interfaces:**
- Produces: `from_jiminy(jim, context)`, `Jiminy.to_aspic(context)`.

- [ ] Write tests converting a Jiminy scenario into an ASPIC+ theory and preserving conclusions.
- [ ] Run tests and watch them fail.
- [ ] Implement the conversion and public exports.
- [ ] Run tests until green.

### Task 7: Literature examples and rationality postulates

**Files:**
- Test: `tests/test_aspic_literature.py`
- Test: `tests/test_aspic_postulates.py`

- [ ] Encode the Modgil–Prakken-style examples available in the repo and expected extensions.
- [ ] Write tests for subargument closure, strict closure, direct consistency and indirect consistency under stated hypotheses.
- [ ] Run tests and watch them fail where functionality is missing.
- [ ] Fix implementation until green.

### Task 8: Benchmarks and documentation

**Files:**
- Create: `scripts/benchmark_aspic.py`
- Create: `docs/ASPIC_PLUS.md`
- Modify: `README.md`
- Modify: `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`

- [ ] Add a reproducible benchmark for construction, attack detection, defeat resolution and semantics.
- [ ] Run it and record actual results in the report.
- [ ] Document the formal variant, API, examples, limitations and validation commands.
- [ ] Run the full suite and update the report.
