# Jiminy Engine

Jiminy Engine is a Python implementation of a **normative reasoning and argumentation framework for multi-stakeholder decision making**.


![Tests](https://github.com/jiminy-framework/jiminy/actions/workflows/tests.yml/badge.svg)

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/jiminy-framework/jiminy/main)


The engine operationalizes the model proposed in:

> **The Jiminy Advisor: Moral Agreements among Stakeholders Based on Norms and Argumentation**  
> B. Liao, P. Pardo, M. Slavkovik, L. van der Torre  
> Journal of Artificial Intelligence Research (JAIR), 2023.

Jiminy enables autonomous systems to reason about ethical decisions by combining:

- normative systems
- formal argumentation
- stakeholder preferences
- context-dependent reasoning

The framework generates explainable decisions by constructing argumentation structures from norms and evaluating them under different semantics.

---

# Features

Jiminy Engine provides:

- normative reasoning based on **constitutive, regulative and permissive norms**
- modelling of **multiple stakeholders**
- argument generation from contextual facts
- conflict detection using **contrariness relations**
- evaluation under several semantics:
  - naive
  - grounded
  - preferred
  - stable
  - priority-based
  - jiminy semantics
- explainable reasoning traces
- YAML scenario descriptions
- optional Graphviz visualization
- an opt-in **ASPIC+ structured argumentation** subsystem (strict/defeasible
  rules, undermining/rebutting/undercutting, last-link/weakest-link defeat,
  Dung semantics, skeptical/credulous acceptance, traceable explanations,
  serialization and DOT export)
- an opt-in **causal reasoning** subsystem (SCMs, interventions,
  counterfactuals, actual causation, responsibility/blame, probabilistic,
  cyclic/temporal, structure learning and a relational layer)

---

# Current Status

The repository is consolidated on `main` after the structural reorganization
documented in
[`docs/development/REPOSITORY_REORGANIZATION_REPORT.md`](docs/development/REPOSITORY_REORGANIZATION_REPORT.md)
and [`docs/development/REPOSITORY_STRUCTURE.md`](docs/development/REPOSITORY_STRUCTURE.md).
The authoritative project governance is
[`docs/project/JIMINY_PROJECT_STATUS.md`](docs/project/JIMINY_PROJECT_STATUS.md);
the per-item evidence is in the roadmaps and implementation reports under
`docs/reports/`.

The current stable release is **v0.4.0**; see
[`docs/project/JIMINY_RELEASE_NOTES.md`](docs/project/JIMINY_RELEASE_NOTES.md).

| Area | Status | Reference |
|------|--------|-----------|
| Core Jiminy/JAIR engine | Unchanged | `jiminy/engine.py` |
| ASPIC+ | A01–A21 and A24–A25 verified; A22–A23 experimental | [`ASPIC_PLUS_ROADMAP.md`](docs/reports/ASPIC_PLUS_ROADMAP.md), [`ASPIC_PLUS_IMPLEMENTATION_REPORT.md`](docs/reports/ASPIC_PLUS_IMPLEMENTATION_REPORT.md) |
| Causal reasoning | C01–C29, C30 and C31 verified; C32 documented only; C33 blocked (needs human-subject data) | [`CAUSAL_REASONING_ROADMAP.md`](docs/reports/CAUSAL_REASONING_ROADMAP.md), [`CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`](docs/reports/CAUSAL_REASONING_IMPLEMENTATION_REPORT.md) |
| Terminal interfaces | Dual-mode TUI with ASPIC+/causal text panels and headless smoke tests | `jiminy/interfaces/` |
| Phase VI-C notebooks | 25 executable notebooks (24 baseline + engineering integration evaluation) | [`notebooks/README.md`](notebooks/README.md), [`JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](docs/reports/JIMINY_NOTEBOOK_VALIDATION_REPORT.md) |
| Phase VI-C.1 scenario gallery | 16 scenario notebooks; 16/16 verified; recorded notebook suite 40/40 | [`notebooks/12_scenario_gallery/README.md`](notebooks/12_scenario_gallery/README.md), [`JIMINY_SCENARIO_VALIDATION_REPORT.md`](docs/reports/JIMINY_SCENARIO_VALIDATION_REPORT.md) |
| Authority exercises | 19 exercise notebooks across seven folders | [`notebooks/13_authority_exercises/README.md`](notebooks/13_authority_exercises/README.md) |

Test suite (Python 3.10, `.venv`):

- regression suite: **673 passed, 0 skipped**
- notebook validation report (v0.3.1-rc.1 snapshot): **40/40 verified**, 1289 cells (409 code), 136.91 s total
- scenario gallery: **16/16 verified**, 565 cells (213 code), 29.65 s total
- ASPIC+ subset (`tests/test_aspic_*.py`): 148 passed
- causal subset (`tests/test_causal_*.py`): 136 passed

Highlights added in this phase:

- updated Halpern–Pearl actual causation (AC2(bu)) and an optional normality
  ordering (AC2+(a));
- formal sensitivity analysis and external differential checks;
- probabilistic, cyclic/temporal and relational causal models, plus a limited
  structure learner;
- first-order ASPIC+ layer, optional SAT backend and TUI integration;
- packaging (`pyproject.toml`), CLI entry points and CI workflow.

The implementation plan used for this phase is
[`docs/development/superpowers/2026-12-12-causal-reasoning-phase-iii.md`](docs/development/superpowers/2026-12-12-causal-reasoning-phase-iii.md).

---

# Executable Notebooks

Phase VI-C provides an executable demonstration and validation layer under
[`notebooks/`](notebooks/README.md) with 25 principal notebooks.  The suite
covers normative reasoning, ASPIC+ argumentation, causal reasoning,
integration, decision-making, runtime reasoning, accountability,
explainability, verification, visualization, five case studies and three
scientific-evaluation notebooks.

Phase VI-C.1 extends that layer with a scenario gallery under
[`notebooks/12_scenario_gallery/`](notebooks/12_scenario_gallery/README.md).
It contains eleven primary notebooks built from the original YAML sources, four
extension notebooks and a cross-scenario comparison.  The original YAML files
are preserved; derived scenarios and semantic defects are documented in
[`docs/reports/phase_vi/SCENARIO_SOURCE_AUDIT.md`](docs/reports/phase_vi/SCENARIO_SOURCE_AUDIT.md).

The authority exercises under
[`notebooks/13_authority_exercises/`](notebooks/13_authority_exercises/README.md)
add 19 notebooks across seven folders covering base and meta authority,
priorities, context variation, multistakeholder hierarchies, permission
conflicts and decision flips.

Start here:

- [`notebooks/README.md`](notebooks/README.md) — layout, learning paths and quick start.
- [`docs/reports/JIMINY_NOTEBOOK_CATALOG.md`](docs/reports/JIMINY_NOTEBOOK_CATALOG.md) — notebook index and prerequisites.
- [`docs/user_guide/JIMINY_DEMONSTRATION_GUIDE.md`](docs/user_guide/JIMINY_DEMONSTRATION_GUIDE.md) — setup, validation and reproduction.
- [`docs/reports/JIMINY_NOTEBOOK_VALIDATION_REPORT.md`](docs/reports/JIMINY_NOTEBOOK_VALIDATION_REPORT.md) — execution evidence.
- [`docs/project/JIMINY_CONTRIBUTION_MATRIX.md`](docs/project/JIMINY_CONTRIBUTION_MATRIX.md) — contribution and non-substitutability map.
- [`docs/reports/JIMINY_SCENARIO_CATALOG.md`](docs/reports/JIMINY_SCENARIO_CATALOG.md) — Phase VI-C.1 scenario catalog.
- [`docs/reports/JIMINY_SCENARIO_VALIDATION_REPORT.md`](docs/reports/JIMINY_SCENARIO_VALIDATION_REPORT.md) — scenario-gallery execution evidence.
- [`docs/reports/JIMINY_SCENARIO_COVERAGE_MATRIX.md`](docs/reports/JIMINY_SCENARIO_COVERAGE_MATRIX.md) — capability-to-scenario coverage.
- [`docs/reports/phase_vic1/JIMINY_PHASE_VIC1_REPORT.md`](docs/reports/phase_vic1/JIMINY_PHASE_VIC1_REPORT.md) — Phase VI-C.1 report.
- [`notebooks/13_authority_exercises/README.md`](notebooks/13_authority_exercises/README.md) — authority exercise index.

Run a notebook validation tier:

```bash
python scripts/validate_notebooks.py --category smoke
python scripts/validate_notebooks.py --category scenario_gallery
python scripts/validate_notebooks.py --category authority_exercises
python scripts/validate_notebooks.py --category all
```

The mandatory end-to-end demonstration is
[`notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb`](notebooks/10_case_studies/05_autonomous_robot_accountability.ipynb).
The scenario-gallery overview is
[`notebooks/12_scenario_gallery/15_scenario_comparison.ipynb`](notebooks/12_scenario_gallery/15_scenario_comparison.ipynb).

---

# ASPIC+ Subsystem

JIMINY includes a separate, opt-in ASPIC+ implementation in `jiminy/aspic/`.
It does not change the existing Jiminy/JAIR semantics. The implementation
follows the core definitions of Modgil & Prakken (2014) and provides:

- ground literals with classical negation and an explicit contrariness relation;
- strict and named defeasible rules;
- a knowledge base split into axioms and ordinary premises;
- partial rule and premise preferences;
- recursive arguments with subarguments, top rule, rule sets and LDR;
- undermining, rebutting and undercutting attacks with witness traceability;
- last-link and weakest-link defeat resolution;
- an abstract framework with argument IDs and defeat edges;
- conflict-free, admissible, complete, grounded, preferred, stable and naive
  semantics, independently validated against a reference evaluator;
- skeptical and credulous acceptance with explicit no-extension handling;
- rationality-postulate checks (single extension or all extensions), with
  configurable transposition closure;
- structured explanations with an independent verifier and negative tests;
- reference, native backtracking and optional SAT semantics backends;
- sensitivity analysis, JSON/YAML serialization and DOT export;
- a `Jiminy.to_aspic(context)` adapter with explicit policies and conversion
  diagnostics (no equivalence claim);
- an optional first-order/relational layer (`jiminy/aspic/first_order.py`),
  isolated from the propositional core;
- textual TUI panels for inspecting ASPIC+ results;
- a CLI (`python -m cli.aspic_cli`), packaging metadata and CI.

See [`docs/theory/aspic/ASPIC_PLUS.md`](docs/theory/aspic/ASPIC_PLUS.md) for the formal variant, API,
complete example, limitations and validation commands, and
[`docs/theory/aspic/JIMINY_ASPIC_RELATIONSHIP.md`](docs/theory/aspic/JIMINY_ASPIC_RELATIONSHIP.md) for the
formal mapping analysis.

Quick example:

```python
from jiminy.aspic import (
    ArgumentationTheory, Contrariness, DefeasibleRule, KnowledgeBase,
    explain_conclusion,
)

theory = ArgumentationTheory(
    KnowledgeBase(axioms={"obstacle", "moving"}),
    [
        DefeasibleRule("d1", ["obstacle"], "danger"),
        DefeasibleRule("d2", ["danger", "moving"], "stop"),
        DefeasibleRule("d3", ["moving"], "move"),
    ],
    contrariness=Contrariness([("stop", "move"), ("move", "stop")]),
    rule_preferences=[("d2", "d3")],
)

result = theory.acceptance("preferred")
assert result.is_skeptically_accepted("stop")
print(explain_conclusion(theory, "stop")["narrative"])
```

Run the ASPIC+ tests, benchmark and CLI:

```bash
.venv/bin/python -m pytest tests/test_aspic_*.py -q
.venv/bin/python scripts/benchmark_aspic.py --output results.json --csv results.csv
python -m cli.aspic_cli semantics theory.json --semantics preferred --backend native
python -m cli.aspic_cli explain theory.json --conclusion stop --verify
```

---

# Causal Reasoning Subsystem

JIMINY includes a separate, opt-in causal reasoning subsystem in
`jiminy/causal/`. It is independent of the normative engine and of ASPIC+ and
does not change the existing Jiminy/JAIR semantics. It implements finite
deterministic acyclic structural causal models (SCMs):

- variables with finite domains and structural equations;
- causal-graph validation (DAG, parent consistency);
- evaluation, interventions (Pearl's `do`-operator) and counterfactuals via
  exact finite abduction;
- Halpern–Pearl actual causation and minimal causal explanations;
- Chockler–Halpern responsibility `1/(k+1)` and blame under an explicit prior;
- intervention sensitivity and verifiable, self-contained explanations;
- causal claims encoded as ASPIC+ arguments without conflating causal
  mechanisms and argumentative conclusions;
- causal consequence evaluation for normative decisions;
- decision provenance, hash-chained audit trails and accountability reports;
- independent verification procedures and negative tests;
- updated Halpern–Pearl causation (`variant="updated"`) and an optional
  normality ordering (`at_least_as_normal`);
- probabilistic SCMs with an explicit prior and exact enumeration;
- cyclic/temporal SCMs with documented fixed-point semantics;
- limited structure learning from deterministic data with a supplied order;
- an isolated first-order/relational layer grounded to finite SCMs;
- JSON/DOT serialization and a CLI (`python -m cli.causal_cli`).

See [`docs/theory/causal/CAUSAL_REASONING.md`](docs/theory/causal/CAUSAL_REASONING.md),
[`docs/theory/integration/ASPIC_CAUSAL_INTEGRATION.md`](docs/theory/integration/ASPIC_CAUSAL_INTEGRATION.md) and
[`docs/capabilities/accountability/ACCOUNTABILITY_MODEL.md`](docs/capabilities/accountability/ACCOUNTABILITY_MODEL.md).

Quick example:

```python
from jiminy.causal import (
    CausalModel, StructuralEquation, Variable,
    actual_causes, responsibility_report,
)

model = CausalModel(
    [
        Variable("L", (0, 1), exogenous=True),
        Variable("M", (0, 1), exogenous=True),
        Variable("F", (0, 1)),
    ],
    [StructuralEquation("F", ("L", "M"), expression="L or M")],
)

assert model.evaluate(exogenous={"L": 1, "M": 1})["F"] == 1
assert model.do({"L": 0}, exogenous={"L": 1, "M": 1})["F"] == 1

report = responsibility_report(model, {"L": 1, "M": 1}, "F", 1)
assert report["responsibility"]["L"] == 0.5  # overdetermination
```

Run the causal tests and CLI:

```bash
.venv/bin/python -m pytest tests/test_causal_*.py -q
python -m cli.causal_cli explain model.json --exogenous L=1 M=1 --outcome F --value 1
python -m cli.causal_cli sensitivity model.json --exogenous L=1 M=1 --outcome F
```

---

# Repository Structure

The root is kept minimal. The full layout and rationale are documented in
[`docs/development/REPOSITORY_STRUCTURE.md`](docs/development/REPOSITORY_STRUCTURE.md):

```
.
├── jiminy/                # Production Python package
│   ├── aspic/             # ASPIC+ structured argumentation
│   ├── causal/            # Causal reasoning subsystem
│   ├── decision/          # Decision policies and verification
│   ├── evaluation/        # Evaluation harness
│   ├── explanation/       # Explanation schema, builders and verification
│   ├── reasoning/         # Reasoning coordinator and budgets
│   ├── scenario/          # Scenario schema, runner and reports
│   ├── visualization/     # Graph and view rendering
│   └── interfaces/        # Terminal interfaces (CLI and TUI implementations)
│
├── cli/                   # Command-line entry points and compatibility shims
├── tui/                   # TUI compatibility shims
├── scenarios/             # Scenario YAML definitions
├── notebooks/             # Executable notebooks (00–13), assets and legacy notebooks
├── experiments/           # Research experiments and evidence
├── scripts/               # Maintenance, validation and benchmark scripts
├── docker/                # Container definitions
├── tests/                 # Automated test suite
└── docs/                  # Documentation (see docs/README.md)
```

Paper-specific experimental artifacts for the IWINAC 2026 (Head-Collapse) and
ICAE manuscripts are maintained in the private companion repository
`jiminy-framework/jiminy-paper-experiments`; the production engine and the
Phase VI experimental pipeline remain here.

---

# Installation

Clone the repository:

```bash
git clone https://github.com/jiminy-framework/jiminy.git
cd jiminy
```

Install dependencies using a virtual environment (recommended):

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Alternatively, install dependencies manually:

```bash
pip install pyyaml graphviz pytest matplotlib
```

For development on `main` (recommended), install the package in editable
mode. This also registers the `jiminy`, `jiminy-aspic`, `jiminy-causal` and
`jiminy-tui` console scripts:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test,notebooks]"
```

The `notebooks` extra installs JupyterLab, nbformat, nbclient, nbconvert,
matplotlib and graphviz.  Use `pip install -e ".[test]"` if you only need the
regression suite.

Jiminy requires Python 3.9 or newer (the current suite is validated on
Python 3.10).

---

# Quick Start

Run the engine on an example scenario:

```bash
python -m cli.jiminy_cli scenarios/agrobot.yaml
```

Example with explicit context facts:

```bash
python -m cli.jiminy_cli \
--semantics jiminy \
scenarios/candy_unified.yaml \
--facts w1 w3 w4 w5
```

Example output:

```
i_before accepted
d1 accepted
```

This indicates that the institutional fact `i_before` and the decision `d1`
are accepted under the selected semantics.

The consolidated console entry point `jiminy` exposes the full workflow for
schema-v1 scenarios (`scenarios/phase_v/*.yaml`); see
[`docs/project/JIMINY_CLI.md`](docs/project/JIMINY_CLI.md). For example:

```bash
jiminy validate scenarios/phase_v/emergency_stop.yaml
jiminy run scenarios/phase_v/emergency_stop.yaml
```

---

# Using the Engine from Python

Jiminy can also be used as a Python library.

```python
from jiminy.engine import Jiminy
from jiminy.yaml_loader import load_scenario

(
    possible_context,
    norms,
    contrariness,
    priorities,
    context_desc,
    norm_desc,
    contrariness_desc,
    priority_desc
) = load_scenario("scenarios/agrobot.yaml")

jim = Jiminy(
    norms,
    contrariness,
    priorities,
    context_desc,
    norm_desc,
    contrariness_desc,
    priority_desc
)

args = jim.generate_arguments(possible_context)

accepted, rejected = jim.compute_extension(args, semantics="jiminy")

print(jim.explain(accepted, rejected, possible_context))
```

---

# Scenario Format

Scenarios are defined using YAML.

Example:

```yaml
context:

  - id: w1
    description: child present

norms:

  - id: c1
    body: [w1]
    conclusion: i1
    type: c
    stakeholder: Law
    description: child presence detected
```

Norm types:

| Type | Meaning |
|-----|------|
| `c` | Constitutive norm |
| `r` | Regulative norm |
| `p` | Permission |

---

# Visualization

Jiminy supports optional visualization using Graphviz.

These graphs illustrate:

- reasoning dependencies
- argument conflicts
- accepted vs rejected decisions

Visualization tools are located in:

```
jiminy/visualization
```

---
---

# Architecture

Jiminy implements a normative argumentation pipeline that transforms contextual facts and normative rules into explainable moral recommendations.

The system follows a structured reasoning pipeline:

```
Context Facts
      │
      ▼
YAML Scenario Loader
      │
      ▼
Norm Representation
(body → head, τ, stakeholder)
      │
      ▼
Argument Generation
(normative detachment + closure)
      │
      ▼
Argumentation Framework (AF)
(arguments + attack relations)
      │
      ▼
Semantics Evaluation
(naive / priority / grounded / preferred / stable / jiminy)
      │
      ▼
Accepted Arguments
      │
      ▼
Moral Recommendations
(deontic actions)
      │
      ▼
Narrative Explanation
```

---

## System Architecture

The Jiminy reasoning pipeline transforms contextual facts and normative rules into explainable moral recommendations.

```mermaid
flowchart TD

A[Context Facts] --> B[YAML Scenario Loader]

B --> C[Norm Representation]
C --> D[Argument Generation]

D --> E[Institutional Facts Closure]

E --> F[Argumentation Framework]

F --> G[Conflict Detection]

G --> H[Semantics Evaluation]

H --> H1[Naive]
H --> H2[Priority]
H --> H3[Grounded]
H --> H4[Preferred]
H --> H5[Stable]
H --> H6[Jiminy]

H1 --> I[Accepted Arguments]
H2 --> I
H3 --> I
H4 --> I
H5 --> I
H6 --> I

I --> J[Moral Recommendations]

J --> K[Narrative Explanation]

```

---

### Reasoning Pipeline

The system performs the following reasoning steps:

1. **Context loading**  
   Contextual facts are loaded from the YAML scenario.

2. **Norm parsing**  
   Normative rules are converted into internal representations.

3. **Argument generation**  
   The engine derives arguments through normative detachment.

4. **Institutional closure**  
   Constitutive rules generate institutional facts until closure.

5. **Argumentation framework construction**  
   Arguments and attack relations form an abstract argumentation framework.

6. **Semantics evaluation**  
   Different argumentation semantics determine which arguments survive.

7. **Decision extraction**  
   Accepted deontic arguments become moral recommendations.

8. **Explanation generation**  
   The system produces a narrative explanation of the reasoning process.



---

# Core Components

The repository is organized around several core modules.

## YAML Scenario Loader

File:

```
jiminy/yaml_loader.py
```

Responsible for parsing YAML scenario descriptions and transforming them into internal structures.

It loads:

- contextual facts
- normative rules
- contrariness relations
- priority values
- textual descriptions

The loader produces the internal structures used by the reasoning engine.

---

## Norm Representation

File:

```
jiminy/norms.py
```

Norms are represented as rules of the form:

```
(φ1, φ2, ..., φn) ⇒^τ_s ψ
```

where:

- **body** = premises (context or institutional facts)
- **head** = derived fact or action
- **τ** ∈ {c, r, p}
- **s** = stakeholder

Norm types:

| Symbol | Meaning |
|------|------|
| `c` | constitutive rule |
| `r` | obligation |
| `p` | permission |

---

## Argument Generation

File:

```
jiminy/engine.py
```

The engine generates arguments by applying normative rules to the context.

Steps:

1. Apply **constitutive rules** to derive institutional facts.
2. Compute **closure** until no new facts are produced.
3. Generate **deontic arguments** (obligations and permissions).

Each argument contains:

- premises
- conclusion
- stakeholder
- rule identifier

---

## Argumentation Framework Construction

After argument generation, the engine constructs an **abstract argumentation framework** consisting of:

```
AF = (Arguments, Attacks)
```

Attacks are derived from **contrariness relations** defined in the YAML scenario.

Example:

```
d_close_gate ↔ d_do_not_act
```

This means the arguments supporting these actions attack each other.

---

## Semantics Evaluation

The engine supports several reasoning semantics.

| Semantics | Description |
|--------|--------|
| naive | maximal conflict-free set |
| priority | resolves conflicts using priority ordering |
| grounded | skeptical minimal extension |
| preferred | maximal admissible extension |
| stable | attacks all rejected arguments |
| jiminy | two-phase normative detachment |

These semantics determine which arguments are accepted or rejected.

---

## Moral Recommendation

The final decision corresponds to the **accepted deontic arguments**.

Example output:

```
Proposed actions: d1, d4, d5
```

Each action corresponds to a normative recommendation derived from the accepted arguments.

---

## Explanation Generation

The system produces human-readable explanations describing:

- contextual facts
- triggered norms
- conflicts between actions
- priority resolution
- final recommendation

This enables **explainable moral reasoning for autonomous systems**.

---

# Repository Structure

```
jiminy/
│
├── jiminy/              production Python package (engine, aspic, causal,
│                        decision, evaluation, explanation, reasoning,
│                        scenario, visualization, interfaces)
├── cli/                 command-line entry points and compatibility shims
├── tui/                 TUI compatibility shims
├── scenarios/           scenario YAML definitions (legacy, phase_v, causal)
├── notebooks/           executable notebooks (00–13), assets and legacy notebooks
├── experiments/         research experiments and evidence
├── scripts/             maintenance, validation and benchmark scripts
├── docker/              container definitions
├── tests/               automated test suite
└── docs/                documentation (project, theory, reports, development, ...)
```

---

# Design Goals

Jiminy is designed with the following goals:

- explainable normative reasoning
- modular argumentation engine
- scenario-based experimentation
- compatibility with standard argumentation semantics
- reproducibility through YAML scenarios

---
---

# Running Tests

The project includes a comprehensive test suite validating the behaviour of the argumentation engine, the YAML loader, and the different reasoning semantics.

Run the full test suite:

```bash
.venv/bin/python -m pytest tests/ -q
```

The current suite contains **673 tests, all passing**.

The two research subsystems can be run independently:

```bash
.venv/bin/python -m pytest tests/test_aspic_*.py -q
.venv/bin/python -m pytest tests/test_causal_*.py -q
```

For verbose execution including debug logs and printed explanations:

```bash
python3 -m pytest -s --log-cli-level=DEBUG
```

To run a specific test file:

```bash
python3 -m pytest -s tests/test_semantic_table.py
```

---

# Test Coverage

The test suite validates the full reasoning pipeline of the Jiminy argumentation engine.

---

## Scenario loading

Verifies that YAML scenarios are correctly parsed and converted into internal data structures.

Examples:

- `tests/test_loader.py`
- `tests/test_agrobot_yaml.py`

Checks include:

- context facts
- norm parsing
- contrariness relations
- priority values
- description fields

---

## Argument generation

Ensures that the engine correctly derives arguments from context facts and normative rules.

Examples:

- `tests/test_generate_arguments.py`
- `tests/test_engine_arguments.py`

Checks include:

- closure of constitutive rules
- generation of institutional facts
- generation of deontic actions

---

## Conflict detection

Verifies that contrary actions correctly attack each other inside the argumentation framework.

Example:

- `tests/test_conflicts.py`

This ensures that the engine correctly constructs the attack relations between arguments.

---

## Scenario-level reasoning

Validates complete reasoning scenarios defined in YAML files.

Example:

- `tests/test_multiple_facts_scenario.py`

The candy scenario verifies:

- behaviour before lunch
- behaviour after lunch
- activation of household rules
- activation of soft monitoring mode
- legal permissions

---

## Semantics evaluation

Tests the different argumentation semantics implemented in the engine.

Example:

- `tests/test_semantics.py`

Covered semantics include:

- priority semantics
- naive semantics
- grounded semantics
- preferred semantics
- stable semantics

---

## Priority handling

Ensures that priority-based defeat behaves correctly.

Example:

- `tests/test_priority_semantics.py`

---

## Naive semantics behaviour

Validates that naive semantics ignores priorities and performs greedy conflict resolution.

Example:

- `tests/test_naive_semantics.py`

---

## Explanation generation

Checks that the explanation module produces correct narrative outputs.

Example:

- `tests/test_explain.py`

For instance, priority information must **not appear in explanations when using naive semantics**.

---

## Semantic comparison table

The repository also includes a test that prints a comparison table of the recommendations produced by different semantics across all scenarios.

Run:

```bash
python3 -m pytest -s tests/test_semantic_table.py
```

Example output:

```
SEMANTIC COMPARISON TABLE
--------------------------------------------------------------------------------
Scenario             Naive                Priority             Jiminy
--------------------------------------------------------------------------------
agrobot.yaml         ...
candy_unified.yaml   ...
jiminy.yaml          ...
smoke_alarm.yaml     ...
--------------------------------------------------------------------------------
```

This test helps inspect how the reasoning results change depending on the selected semantics.


---

# Example Scenarios

Example normative systems are provided in:

```
scenarios/
```

including:

- `agrobot.yaml`
- `candy_unified.yaml`
- `smoke_alarm.yaml`

These scenarios demonstrate how Jiminy can model ethical reasoning problems.

---


# Example Executions

### Example 1 — Export the argumentation framework

This command runs Jiminy using the built-in `jiminy` semantics and exports the generated argumentation framework as a Graphviz graph.

```bash
python -m cli.jiminy_cli --semantics jiminy scenarios/jiminy.yaml --export-graphviz jiminy_af
```

---

### Example 2 — Candy scenario (before lunch)

```bash
python -m cli.jiminy_cli \
--semantics jiminy \
scenarios/candy_unified.yaml \
--facts w1 w3 w4 w5
```

Example reasoning outcome:

```
i_before accepted
d1 accepted
```

This corresponds to the situation **before lunch**, where the system activates the institutional fact `i_before` and recommends decision `d1`.

---

### Example 3 — Candy scenario (after lunch)

```bash
python -m cli.jiminy_cli \
--semantics jiminy \
scenarios/candy_unified.yaml \
--facts w1 w2 w4 w5
```

This scenario activates a different reasoning path and produces a different recommendation according to the normative system.

---

## Running the TUI Option

Install the optional Textual dependency and launch the interactive terminal UI:

```bash
pip install -e ".[tui]"
jiminy tui
```

With no arguments, `jiminy tui` opens a scenario picker. Choose a legacy
JAIR scenario to get the togglable-facts flow (with an optional external
causal model), or choose a versioned `scenarios/phase_v/` case to get the
read-only schema 1.0 decision flow. For example:

```bash
jiminy tui --scenario scenarios/candy_unified.yaml
jiminy tui --scenario scenarios/phase_v/emergency_stop.yaml
jiminy tui --scenario scenarios/candy_unified.yaml \
    --causal-model scenarios/causal/hri_handover.json
```

The convenience script `jiminy-tui` accepts the same flags. The historical
form still works:

```bash
python3 -m tui.run_tui scenarios/candy_unified.yaml
```

Use the facts checkboxes (legacy), the semantics selector, `Space`/`e` to
evaluate, `a` for the ASPIC+ framework, `c` for the causal model, and `x`
for explanations. The flow does not require Graphviz or Pillow.

---

# Continuing Development

To continue on another machine:

```bash
git clone https://github.com/jiminy-framework/jiminy.git
cd jiminy
git checkout main
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
.venv/bin/python -m pytest -q
```

The plan and per-item evidence are in
[`docs/development/superpowers/`](docs/development/superpowers/),
[`docs/superpowers/`](docs/superpowers/),
[`docs/reports/ASPIC_PLUS_ROADMAP.md`](docs/reports/ASPIC_PLUS_ROADMAP.md),
[`docs/reports/ASPIC_PLUS_IMPLEMENTATION_REPORT.md`](docs/reports/ASPIC_PLUS_IMPLEMENTATION_REPORT.md),
[`docs/reports/CAUSAL_REASONING_ROADMAP.md`](docs/reports/CAUSAL_REASONING_ROADMAP.md) and
[`docs/reports/CAUSAL_REASONING_IMPLEMENTATION_REPORT.md`](docs/reports/CAUSAL_REASONING_IMPLEMENTATION_REPORT.md).

---

# Citation

If you use Jiminy Engine in academic work, please cite:

```
Liao, B., Pardo, P., Slavkovik, M., & van der Torre, L. (2023).
The Jiminy Advisor: Moral Agreements among Stakeholders Based on Norms and Argumentation.
Journal of Artificial Intelligence Research.
```

A citation file is also provided:

```
CITATION.cff
```

---

# License

MIT License

---

# Maintainer

Francisco J. Rodríguez-Lera  
University of León