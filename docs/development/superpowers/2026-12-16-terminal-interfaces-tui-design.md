# Terminal interfaces consolidation and dual-mode TUI — design

- Date: 2026-12-16
- Status: draft for approval
- Author: OpenCode session with the repository owner

## 1. Intent and why

The repository has two terminal-facing interfaces with different jobs:

- `cli/`: batch, non-interactive commands (`jiminy validate|run|reason|decide|explain|verify|visualize|...`), JSON-first, exit codes, suitable for scripts and CI. Registered entry points: `jiminy`, `jiminy-aspic`, `jiminy-causal`.
- `tui/`: an interactive Textual application for exploring one scenario (fact checkboxes, semantics, argumentation, ASPIC+, causal model, explanations).

The owner wants to use JIMINY from the terminal interactively: open the TUI, choose a
scenario (and optional causal model) without typing paths, and walk the full reasoning
flow — facts → semantics → evaluation → explanations. The owner also wants the TUI to
work with the newly developed versioned scenarios (`scenarios/phase_v/`, schema 1.0),
showing a notice about the schema change and launching the appropriate flow.

Because the two interfaces serve different purposes, both are centralized under one
package while preserving every existing entry point and import.

## 2. Goals

1. Centralize the real code of both terminal interfaces in `jiminy/interfaces/`:
   `jiminy/interfaces/cli/` and `jiminy/interfaces/tui/`.
2. Keep root `cli/` and `tui/` as thin compatibility shims so that:
   - entry points `jiminy = cli.main:main`, `jiminy-aspic = cli.aspic_cli:main`,
     `jiminy-causal = cli.causal_cli:main` keep working unchanged;
   - existing tests importing `cli.main`, `cli.jiminy_cli`, `tui.app`,
     `tui.app.aspic_causal_render`, `tui.app.aspic_causal_panels` keep working;
   - `python -m tui.run_tui` keeps working.
3. Add a terminal launch path: `jiminy tui` subcommand and `jiminy-tui` console
   script, with `textual` declared as an optional `[tui]` extra.
4. TUI launch flow:
   - With no arguments: a scenario picker listing scenarios discovered under
     `scenarios/` (default; configurable with `--scenarios-dir`), then (legacy only)
     an optional causal-model picker from `scenarios/causal/` (configurable with
     `--causal-dir`).
   - With `--scenario PATH` (and optional `--causal-model PATH`): skip the pickers.
   - Invalid scenario/model files produce a visible notice (aviso) and the app
     remains usable.
   - Selecting a versioned (schema 1.0) scenario shows an informational notice that
     the new schema flow will be used, then launches it.
5. Dual-mode TUI flow, complete through explanations:
   - Legacy JAIR scenarios: togglable facts → semantics selector → evaluate →
     accepted/rejected arguments, moral actions, narrative → ASPIC+ framework →
     optional external causal model → argumentative + causal explanations.
   - Versioned 1.0 scenarios: read-only observed/exogenous facts → semantics
     selector for ASPIC acceptance → evaluate → decision (selected action, ranking,
     abstention) → ASPIC+ framework → embedded causal model → argumentative, causal
     and decision explanations.
6. No graphs required in this stage: the default flow never renders PNG graphs;
   Graphviz/Pillow are not required to run the TUI. The existing graph panel and
   binding remain but degrade gracefully when the optional dependencies are absent.
7. All existing tests keep passing (baseline: 622 collected, 622 passed) plus new
   tests for layout compatibility, scenario discovery, pickers and the dual-mode
   flow.

## 3. Non-goals

- No changes to reasoning algorithms, semantics, or expected test outcomes.
- No graph rendering work in this stage (no PNG/ASCII graph generation in the flow).
- No explanation verification display and no JSON export from the TUI in this stage;
  those are a later stage (stage 3).
- No editing/saving of scenarios from the TUI.
- No support for other schema versions or arbitrary YAML dialects.
- No ROS 2 or planner changes.
- No commits, tags or pushes without explicit authorization.
- No version bump because of the reorganization.

## 4. Anti-goals (failure modes)

- Breaking any entry point, the legacy imports used by tests, or the 622-test
  baseline.
- Requiring Graphviz or Pillow for the TUI to start or to complete the flow.
- Duplicating reasoning logic in the TUI instead of reusing the engine, ASPIC+,
  causal, decision and explanation modules.
- A picker that silently hides or silently accepts invalid files without feedback.
- "Launching" versioned scenarios but showing empty or legacy-shaped panels.

## 5. Constraints

- Python >= 3.9 (use `from __future__ import annotations`; no 3.10+ syntax).
- Textual 8.x is available in the development environment but must be declared in
  packaging metadata.
- Keep `cli/jiminy_cli.py` import-safe (no work at import time).
- Keep root package layout and the three console scripts compatible with
  `AGENTS.md`.
- Scenario files must be loaded through existing loaders:
  `jiminy.yaml_loader.load_scenario` (legacy) and
  `jiminy.scenario.load_scenario_file` (versioned 1.0).
- The TUI must not be imported when `jiminy` is imported; `cmd_tui` imports it
  lazily.
- `tests/` must not be weakened; new tests are additive.

## 6. Decided how-it-gets-made (owner decisions)

- Use the existing Python/Textual stack; no new UI framework.
- `jiminy tui` is the primary launch command; `jiminy-tui` is the convenience
  script.
- The TUI must open versioned `scenarios/phase_v/` cases with the new flow.
- Scope of the terminal flow ends at explanations; graphs are not required now.
- Centralization target is `jiminy/interfaces/`.

## 7. Builder calls (settled here; the builder may adjust details, not outcomes)

### 7.1 Package layout

```
jiminy/interfaces/__init__.py
jiminy/interfaces/cli/__init__.py
jiminy/interfaces/cli/main.py
jiminy/interfaces/cli/aspic_cli.py
jiminy/interfaces/cli/causal_cli.py
jiminy/interfaces/cli/jiminy_cli.py
jiminy/interfaces/tui/__init__.py
jiminy/interfaces/tui/run_tui.py
jiminy/interfaces/tui/app/...   (existing app modules + new picker/adapters)
```

Root `cli/` and `tui/` keep only compatibility shims:
`cli/main.py`, `cli/aspic_cli.py`, `cli/causal_cli.py`, `cli/jiminy_cli.py`,
`tui/run_tui.py`, `tui/app/__init__.py`, `tui/app/aspic_causal_render.py`,
`tui/app/aspic_causal_panels.py` re-export the public names from
`jiminy.interfaces.*`. Shims are import-safe. The real `jiminy_ui.tcss` moves with
the real `app.py`; CSS_PATH stays relative and resolves next to the real module.

`pyproject.toml`:
- add packages `jiminy.interfaces`, `jiminy.interfaces.cli`,
  `jiminy.interfaces.tui`, `jiminy.interfaces.tui.app`;
- keep `cli`, `tui`, `tui.app`;
- add `[project.optional-dependencies] tui = ["textual>=8.0"]` and textual in `all`;
- add `[tool.setuptools.package-data]` for `jiminy.interfaces.tui.app = ["*.tcss"]`;
- add script `jiminy-tui = jiminy.interfaces.tui.run_tui:main`.

### 7.2 Scenario discovery and classification

A new module (`jiminy/interfaces/tui/app/scenario_loader.py`) discovers scenario
files recursively under the scenarios directory (`.yaml`/`.yml`). For each file:

- if the YAML mapping has `schema_version`, treat it as versioned and validate with
  `jiminy.scenario.load_scenario_file`; label `v1.0`;
- otherwise treat it as legacy and validate with `jiminy.yaml_loader.load_scenario`;
  label `legacy`;
- invalid files are listed with an "invalid" marker and the validation error is
  shown as a notice when selected (they are not silently dropped);
- descriptions come from the YAML `description` key when present, otherwise the
  file stem; results are grouped by relative directory.

Causal models are discovered under the causal directory (`*.json`) and validated
with `CausalModel.from_dict`; invalid files are marked and produce a notice.

Legacy `yaml_loader` prints INFO diagnostics to stdout; discovery suppresses that
noise (e.g. `contextlib.redirect_stdout`) so the TUI stays clean.

### 7.3 Launch and pickers

`jiminy tui [--scenario PATH] [--causal-model PATH] [--scenarios-dir DIR]
[--causal-dir DIR]`:

- `--scenario` given → load directly (versioned or legacy detected automatically).
- No `--scenario` → `ScenarioPickerScreen` (list with labels/badges). Selecting a
  legacy scenario pushes `CausalModelPickerScreen` with the discovered models plus
  a "(none)" option; selecting a versioned scenario shows the informational notice
  ("schema v1.0 — flujo decisión/explicaciones; hechos de solo lectura") and goes
  straight to the main screen (the causal model is embedded in the scenario).
- `--causal-model` applies to legacy scenarios; it is ignored with a notice for
  versioned ones. If `--causal-model` is given without `--scenario`, the scenario
  picker is still shown and the provided model is used after a legacy scenario is
  selected (the causal picker is skipped); for a versioned scenario it is ignored
  with a notice.
- Esc in a picker cancels and exits cleanly (exit code 0).
- Missing/invalid files: clear notice, no traceback, app stays usable.

`cmd_tui` imports the TUI lazily. If `textual` is missing it prints a one-line
install hint (`pip install "jiminy-engine[tui]"`) and returns `EXIT_BACKEND` (3).
`run_tui.main(argv=None) -> int` accepts both the new flags and the historical
positional form `scenario [causal_model]`, so `python -m tui.run_tui scenario.yaml
[causal.json]` behaves as before; with no arguments it opens the picker (the
intended new behavior).

### 7.4 Controllers / adapters

Two controllers implement a common shape used by the app:

- `LegacyController` (refactor of the current `JiminyController`):
  wraps `load_scenario` + `Jiminy`; exposes togglable facts with descriptions,
  semantics options `priority` (default), `naive`, `grounded`, `preferred`,
  `stable`, `preferred_head`; `evaluate(semantics)` returns accepted/rejected
  arguments, descriptions, narrative, moral actions, and builds an ASPIC+ theory
  via `from_jiminy`. The optional external causal model is loaded as today.
  Automatic graph rendering is removed from `evaluate`; graph code is lazy/optional.
- `VersionedController`:
  wraps `load_scenario_file` + the existing scenario preparation pipeline.
  Facts are read-only: baseline world values as `name=value` from
  `scenario.model.evaluate(exogenous=scenario.exogenous)` (displayed with
  descriptions where available; not togglable).
  `evaluate(semantics)`:
  - computes the decision with `DecisionEngine` using `scenario.policy`,
    `scenario.stakeholder_authority`, `scenario.risk` and the baseline outcome
    (same inputs as the CLI's scenario preparation);
  - builds the normative ASPIC+ theory with `from_jiminy(...,
    preference_mode="stakeholder")`, merges it with causal claims for the selected
    interventions (same merge as the CLI preparation), and computes
    arguments/attacks/defeats/acceptance for the chosen ASPIC semantics;
  - semantics options: `grounded` (default), `preferred`, `stable`, `naive`,
    `complete`, `admissible`, `conflict_free`.
  The versioned scenario preparation logic currently lives in
  `jiminy/interfaces/cli/main.py` (`_jiminy`/`_prepare`). Extract it into
  `jiminy/scenario/preparation.py` as `prepare_scenario(scenario)` and have the CLI
  import it (pure refactor; CLI behavior and tests unchanged). The TUI controller
  reuses the same function, so reasoning is not duplicated.

The app chooses the controller after loading the scenario. Panels receive the same
messages; a new `DecisionPanel` (selected action, ranked candidates, reason,
abstention) is visible only for versioned scenarios. The existing Actions panel
("moral actions") stays for legacy scenarios. A status/header label shows the
scenario id, schema badge (`legacy` / `v1.0`) and current semantics.

### 7.5 Semantics selector and evaluation

The main screen gains a `Select` widget bound to the controller's semantics options.
Changing semantics updates the header but does not auto-evaluate; evaluation stays
explicit (Space/`e`) for determinism. Existing `n`/`p` shortcuts keep working
(naive/priority) and update the Select. After evaluation the panels update as today.

### 7.6 Explanations (end of the flow)

The `x` action builds and displays, in the Explanation panel:

- legacy: argumentative explanation via `explain_conclusion` on the ASPIC+ theory
  built from the active facts, plus the causal explanation when an external causal
  model is loaded. ASPIC semantics mapping: `grounded→grounded`,
  `preferred→preferred`, `stable→stable`, `naive→naive`; `priority` and
  `preferred_head` map to `preferred`.
- versioned: a framework-level argumentative explanation built like the CLI's
  `build_argumentative_explanation` (question/answer/conclusion, arguments,
  attacks, defeats, acceptance, provenance) over the merged theory under the
  chosen ASPIC semantics. The conclusion field is a label (selected action id, or
  "(abstain)" when none); the TUI does not claim that the selected intervention
  literal is an accepted ASPIC conclusion, because the merged theory represents
  the baseline world (e.g. `emergency_stop` accepts `brake=0`). Causal explanation
  comes from the embedded model using the baseline outcome. The decision
  explanation (`build_decision_explanation`) is rendered with a TUI-local renderer
  that omits verification/completeness lines. When the selected action has no
  interventions, the merged theory is the normative theory and the causal/decision
  explanations still render.

No verification status is displayed in this stage.

### 7.7 Dependencies and docs

- `textual` in the `[tui]` extra and in `all`; `requirements.txt` gains `textual`
  for development.
- Pillow and Graphviz stay optional; `PIL` imports become lazy inside the graph
  panel code.
- README TUI section updated to `pip install -e ".[tui]"` and `jiminy tui`.
- `docs/project/JIMINY_CLI.md` documents the new `tui` subcommand.
- `AGENTS.md` layout note mentions `jiminy/interfaces/` and the compatibility
  shims.

## 8. Tests

New/additive tests:

- Layout/import compatibility: `cli.main`, `cli.aspic_cli`, `cli.causal_cli`,
  `cli.jiminy_cli`, `tui.app`, `tui.app.aspic_causal_render`,
  `tui.app.aspic_causal_panels`, and the `jiminy.interfaces.*` modules import;
  entry-point callables resolve; `jiminy tui --help` works without launching.
- Scenario discovery: legacy/versioned classification, invalid marking, causal
  model listing, description extraction.
- Pickers (headless Textual pilot): picker shows discovered scenarios; selecting a
  versioned scenario shows the notice and reaches the main screen; selecting a
  legacy scenario goes through the causal picker; `--scenario` skips pickers.
- Versioned flow: `scenarios/phase_v/emergency_stop.yaml` evaluates to the expected
  decision (`brake`), populates decision/argumentation/explanation panels, and the
  explanation panel contains argumentative, causal and decision sections.
- Legacy flow: existing TUI smoke behavior still works; evaluation works without
  Graphviz/Pillow present (simulate absence).
- Baseline: `tests/test_cli_main.py`, `test_aspic_cli.py`, `test_causal_cli.py`,
  `test_tui_aspic_causal.py` keep passing unchanged.

## 9. Staged delivery

- Stage A (this change set): consolidation, packaging, launch (`jiminy tui` +
  pickers + notices), dual-mode flow through explanations, no graphs, tests, docs.
- Stage B (later, explicitly out of scope now): explanation verification display,
  JSON export from the TUI, counterfactual/accountability panels.

## 10. Acceptance criteria

- `pip install -e ".[tui]"` then `jiminy tui` opens the picker; choosing
  `scenarios/agrobot.yaml` (legacy) leads to the causal-model picker and then the
  main screen; toggling facts, changing semantics, evaluating and pressing `x`
  populate all panels.
- Choosing `scenarios/phase_v/emergency_stop.yaml` shows the v1.0 notice and opens
  the versioned flow: read-only facts, semantics selector, decision `brake`,
  ASPIC+ panel, causal panel, and explanations (argumentative + causal + decision).
- Invalid files produce a notice, not a crash.
- `jiminy tui --scenario ... [--causal-model ...]` skips the pickers.
- `jiminy`, `jiminy-aspic`, `jiminy-causal`, and `python -m tui.run_tui` behave as
  before; the full test suite passes.
- The flow works with Graphviz and Pillow absent.
