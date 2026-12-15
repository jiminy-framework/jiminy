# Causal Reasoning Phase III — Remaining Tasks Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. A new opencode session can execute this file directly.

**Goal:** Finish the remaining verification, correctness, integration and research tasks for the JIMINY causal-reasoning subsystem and the ASPIC+ subsystem, in dependency order, without breaking existing behaviour.

**Architecture:** The work is split across two independent optional subsystems. `jiminy/causal/` implements finite deterministic SCMs, interventions, counterfactuals, Halpern–Pearl causation, Chockler–Halpern responsibility/blame, verification, and bridges to ASPIC+ and the normative engine. `jiminy/aspic/` implements structured argumentation and Dung semantics. The plan keeps causal inference, normative evaluation and argumentation formally separate.

**Tech Stack:** Python 3.10, dataclasses, pytest, PyYAML, standard-library JSON/DOT. Optional external tools only in isolated environments.

**Spec:** `CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`, `CAUSAL_REASONING_ROADMAP.md`, `docs/CAUSAL_REASONING.md`, `docs/ASPIC_CAUSAL_INTEGRATION.md`, `docs/ACCOUNTABILITY_MODEL.md`, `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`, `ASPIC_PLUS_ROADMAP.md`.

## Global Constraints

- Do not commit or push unless the human partner explicitly asks.
- Preserve existing JIMINY/ASPIC+ behaviour and all existing tests.
- Keep Python 3.10 compatibility.
- Do not add mandatory runtime dependencies; external tools are optional and isolated.
- Keep logical inference, normative rules, argumentative support, causal mechanisms and statistical association separate.
- Formal limits must raise explicit errors; never present partial results as complete.
- Do not equate causal responsibility with moral, legal or institutional responsibility.
- Tests run with `.venv/bin/python -m pytest`; full suite must stay green.
- Update the persistent reports/roadmap after every task.

## Baseline (verified before this plan)

- Full suite: **215 passed**.
- Causal tests: **62 passed**.
- Existing causal API: `CausalModel`, `StructuralEquation`, `Variable`, `actual_causes`, `causal_responsibility`, `cause_responsibility`, `blame`, `causal_explanation`, `intervention_sensitivity`, `responsibility_report`, verification functions, `claims_from_model`, `claims_to_aspic_theory`, `merge_theories`, `evaluate_action(s)`, `rank_actions`, `AuditTrail`.
- Correct responsibility is Chockler–Halpern `1/(k+1)` with minimal-`k` witness selection. Do not regress to `1/|X|`.

## Status legend

`TODO` — not started; `BLOCKED` — external dependency missing; `EXPERIMENTAL` — code exists, semantics unvalidated; `DEFERRED` — intentionally out of scope for now.

## Execution order

1. A17/A18 packaging and CI verification (quick, unblocks release confidence).
2. A12/A24 optional SAT backend differential testing.
3. C23 updated Halpern–Pearl definition.
4. C31 formal sensitivity analysis.
5. C28 external causal tool differential testing.
6. C32 argumentative vs structural counterfactual composition.
7. C33 empirical HRI user study.
8. A22 quotient-cycle literature validation.
9. A23 formal JIMINY–ASPIC+ correspondence theorem.
10. A21 first-order ASPIC+ layer.
11. A25 TUI/visualization integration.
12. C24 probabilistic SCMs.
13. C25 temporal and cyclic SCMs.
14. C26 extended causal models with normality.
15. C27 structure learning.
16. C29 first-order/relational causal models.

---

### Task 1: Verify packaging and CI (A17/A18)

**Files:**
- Modify: `pyproject.toml` (only if install fails)
- Modify: `.github/workflows/aspic.yml` (add causal tests)
- Modify: `CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`, `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: existing `pyproject.toml` with `packages = ["jiminy", "jiminy.aspic", "jiminy.causal", "jiminy.visualization", "cli"]` and scripts `jiminy-aspic`, `jiminy-causal`.
- Produces: verified installable package and CI evidence.

- [ ] Run `.venv/bin/python -m pip install -e .` in a clean environment and confirm `jiminy.causal` and `cli.causal_cli` import.
- [ ] Run `.venv/bin/python -m pytest -q` and confirm 215+ pass.
- [ ] Run `python -m cli.causal_cli --help` and `python -m cli.aspic_cli --help`.
- [ ] Add causal tests to `.github/workflows/aspic.yml` (or a parallel workflow) and run locally if possible.
- [ ] Record the exact commands and results in the implementation report and roadmap (A17/A18 → VERIFIED).

### Task 2: Optional SAT backend differential testing (A12/A24)

**Files:**
- Test: `tests/test_aspic_backends.py`
- Modify: `ASPIC_PLUS_ROADMAP.md`

**Interfaces:**
- Consumes: `jiminy.aspic.backends` optional SAT backend.
- Produces: verified differential agreement or an explicit BLOCKED record.

- [ ] Create an isolated environment and install `python-sat` (e.g. `python -m venv /tmp/satenv && /tmp/satenv/bin/pip install python-sat`).
- [ ] Run the SAT differential tests in that environment.
- [ ] If the solver is unavailable, keep the explicit `BackendUnavailable` path and record A12/A24 as BLOCKED with the exact reason.
- [ ] Update `ASPIC_PLUS_ROADMAP.md` with evidence.

### Task 3: Updated Halpern–Pearl definition (C23)

**Files:**
- Modify: `jiminy/causal/causes.py`
- Test: `tests/test_causal_causes.py`, `tests/reference_causation.py`
- Modify: `docs/CAUSAL_REASONING.md`, `CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`

**Interfaces:**
- Consumes: existing `CauseSet`, `actual_causes`, `_subsets`.
- Produces: a configurable `variant` parameter (`"original"` default, `"updated"`) and updated reference support.

- [ ] Add a failing test for an example where the updated HP definition and the original differ; assert the updated result.
- [ ] Run `.venv/bin/python -m pytest tests/test_causal_causes.py -q` and confirm failure.
- [ ] Implement the updated HP contingency conditions behind `variant="updated"` without changing the default.
- [ ] Extend `tests/reference_causation.py` with an independent updated-variant reference.
- [ ] Run the differential tests and the full suite until green.
- [ ] Document the exact variant and its source (Halpern 2016) in the docs and report.

### Task 4: Formal sensitivity analysis (C31)

**Files:**
- Modify: `jiminy/causal/causes.py` or create `jiminy/causal/sensitivity.py`
- Test: `tests/test_causal_causes.py` or new `tests/test_causal_sensitivity.py`
- Modify: `docs/CAUSAL_REASONING.md`, `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: `CausalModel`, `actual_causes`.
- Produces: a formal sensitivity API that distinguishes intervention sensitivity from model/graph perturbation sensitivity.

- [ ] Define the perturbation semantics explicitly (for example removing an edge by replacing the child equation with one that ignores that parent, or changing a structural equation to a constant).
- [ ] Write a failing test for at least one edge-removal and one equation-perturbation case.
- [ ] Implement the perturbation API with explicit limits and no partial results.
- [ ] Verify results independently (recompute the perturbed model from scratch).
- [ ] Document assumptions, limitations and the distinction from `intervention_sensitivity`.

### Task 5: External causal tool differential testing (C28)

**Files:**
- New: `tests/test_causal_external.py` (skipped when tool absent)
- Modify: `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: `CausalModel`, `actual_causes`, `counterfactual`.
- Produces: optional differential evidence against an external SCM/causality tool.

- [ ] Choose an installable external tool with an SCM or actual-causation API; install it in an isolated environment.
- [ ] Write tests that skip cleanly when the tool is absent.
- [ ] Compare evaluation, intervention, counterfactual and actual-cause results on small models.
- [ ] Record agreement or discrepancies; do not claim equivalence without evidence.
- [ ] If no tool is available, mark C28 BLOCKED with the exact reason.

### Task 6: Argumentative vs structural counterfactual composition (C32)

**Files:**
- New: `docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`
- Test: `tests/test_causal_integration.py` (if a formal API is added)
- Modify: `docs/ASPIC_CAUSAL_INTEGRATION.md`

**Interfaces:**
- Consumes: ASPIC+ `sensitivity_analysis` and causal `counterfactual`.
- Produces: a documented formal comparison and, if justified, a composition API.

- [ ] Perform a literature review of argumentative counterfactuals and structural counterfactuals.
- [ ] Write a design note that distinguishes premise-removal counterfactuals from `do`-counterfactuals.
- [ ] Identify conditions under which they can be composed; mark hypotheses as hypotheses.
- [ ] If a formally justified API exists, implement it with tests; otherwise document why not.
- [ ] Update the research assessment in the implementation report.

### Task 7: Empirical HRI user study (C33)

**Files:**
- New: `scenarios/causal/hri_*` (additional scenarios)
- New: `docs/HRI_EVALUATION.md`
- Modify: `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: existing HRI scenario and accountability report.
- Produces: a study protocol and, if executed, recorded results.

- [ ] Define the study protocol, participants, metrics and ethics constraints.
- [ ] Build the reproducible scenario set and logging.
- [ ] If human-subject data cannot be collected in this environment, mark C33 TODO/BLOCKED and document the protocol only.
- [ ] Do not claim empirical results without data.

### Task 8: Quotient-cycle literature validation (A22)

**Files:**
- Modify: `jiminy/aspic/arguments.py` (only if validation exposes a bug)
- Test: `tests/test_aspic_arguments.py`
- Modify: `ASPIC_PLUS_ROADMAP.md`

**Interfaces:**
- Consumes: existing quotient cycle mode.
- Produces: validation against a published cyclic ASPIC+ example or an explicit EXPERIMENTAL limitation.

- [ ] Find a published cyclic example with expected semantics.
- [ ] Encode it and compare quotient/unroll results.
- [ ] If the mode is unsound or unvalidated, keep it EXPERIMENTAL and document the limitation.

### Task 9: Formal JIMINY–ASPIC+ correspondence theorem (A23)

**Files:**
- New: `docs/JIMINY_ASPIC_CORRESPONDENCE.md`
- Modify: `docs/JIMINY_ASPIC_RELATIONSHIP.md`
- Modify: `ASPIC_PLUS_ROADMAP.md`

**Interfaces:**
- Consumes: conversion policies in `jiminy/aspic/integration.py`.
- Produces: a restricted conjecture/theorem or a documented impossibility.

- [ ] State the restricted correspondence precisely (conditions, mapping policies).
- [ ] Prove or delimit it; if only a conjecture is available, mark it as such.
- [ ] Add property tests for the agreed cases.
- [ ] Do not claim equivalence beyond what is proved.

### Task 10: First-order ASPIC+ layer (A21)

**Files:**
- New: `jiminy/aspic/first_order.py`
- Test: `tests/test_aspic_first_order.py`
- Modify: `ASPIC_PLUS_ROADMAP.md`

**Interfaces:**
- Consumes: existing ground `Literal`/`Rule`.
- Produces: terms, unification, safe grounding and explicit limits, isolated from the propositional core.

- [ ] Write failing tests for terms, unification, grounding and limit errors.
- [ ] Implement the isolated optional layer without changing the ground core.
- [ ] Run the full suite until green.
- [ ] Document the supported fragment and limitations.

### Task 11: TUI/visualization integration (A25)

**Files:**
- Modify: `tui/`, `jiminy/visualization/`
- Test: snapshot/CLI tests as available
- Modify: `ASPIC_PLUS_ROADMAP.md`

**Interfaces:**
- Consumes: ASPIC+ and causal serialization/DOT.
- Produces: graph/explanation panels in the TUI.

- [ ] Add an ASPIC+ graph panel and a causal model panel.
- [ ] Add explanation views that distinguish argumentative and causal explanations.
- [ ] Run the TUI smoke tests; document limitations.

### Task 12: Probabilistic SCMs (C24)

**Files:**
- New: `jiminy/causal/probabilistic.py`
- Test: `tests/test_causal_probabilistic.py`
- Modify: `docs/CAUSAL_REASONING.md`, `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: finite deterministic SCM and explicit distributions.
- Produces: counterfactual probabilities with validated distributions and no invented probabilities.

- [ ] Write failing tests for a finite probabilistic model with known probabilities.
- [ ] Implement exact enumeration for finite models; raise limits explicitly.
- [ ] Differential-test against hand-computed results.
- [ ] Document assumptions and limitations.

### Task 13: Temporal and cyclic SCMs (C25)

**Files:**
- New: `jiminy/causal/temporal.py`
- Test: `tests/test_causal_temporal.py`
- Modify: `docs/CAUSAL_REASONING.md`, `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: existing deterministic model.
- Produces: a documented fixed-point semantics for cycles and a temporal extension.

- [ ] Specify the fixed-point semantics and cycle policies (reject/skip/least fixed point).
- [ ] Write failing tests for a canonical cyclic example.
- [ ] Implement the isolated extension; never silently truncate.
- [ ] Document the semantics and limitations.

### Task 14: Extended causal models with normality (C26)

**Files:**
- Modify: `jiminy/causal/causes.py`
- Test: `tests/test_causal_causes.py`
- Modify: `docs/CAUSAL_REASONING.md`

**Interfaces:**
- Consumes: existing actual-cause search.
- Produces: an optional normality ordering used in AC2.

- [ ] Write failing tests for a published normality-sensitive example.
- [ ] Implement the ordering as an optional parameter; keep the default unchanged.
- [ ] Differential-test against hand-computed results.
- [ ] Document assumptions.

### Task 15: Structure learning (C27)

**Files:**
- New: `jiminy/causal/learning.py`
- Test: `tests/test_causal_learning.py`
- Modify: `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: observational/interventional data.
- Produces: a learned graph/equations with validation and explicit assumptions.

- [ ] Define the learning assumptions and supported data format.
- [ ] Write failing tests on synthetic data with a known ground truth.
- [ ] Implement a limited learner; validate the output with `CausalModel.validate`.
- [ ] Document assumptions, identifiability limits and no-causality-from-correlation caveats.

### Task 16: First-order/relational causal models (C29)

**Files:**
- New: `jiminy/causal/relational.py`
- Test: `tests/test_causal_relational.py`
- Modify: `CAUSAL_REASONING_ROADMAP.md`

**Interfaces:**
- Consumes: existing finite SCM.
- Produces: terms/relations, safe grounding and explicit limits, isolated from the propositional core.

- [ ] Write failing tests for grounding and limits.
- [ ] Implement the isolated optional layer.
- [ ] Document the supported fragment and limitations.

---

## Self-review checklist (run before execution)

- [ ] Every remaining roadmap item (A12, A17, A18, A21–A25, C23–C29, C31–C33) appears above.
- [ ] Every task has files, interfaces, a testable deliverable and a verification command.
- [ ] No task claims equivalence or novelty without evidence.
- [ ] The causal/normative/argumentative separation is preserved in every task.
- [ ] The full suite is re-run after each task; no task leaves the suite red.

## Handoff

A new opencode session should:

1. Read this plan, the implementation report and the roadmaps.
2. Execute tasks in the order above, one at a time.
3. Run `.venv/bin/python -m pytest -q` after each task.
4. Update the persistent reports/roadmap and record exact evidence.
5. Stop and ask the human partner before any commit, push, destructive change or external-tool installation outside `/tmp`.
