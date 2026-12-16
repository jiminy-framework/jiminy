# Terminal interfaces consolidation and dual-mode TUI — implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Centralize the real CLI and TUI code under `jiminy/interfaces/`, add `jiminy tui` and `jiminy-tui` with scenario/causal pickers, and implement the dual-mode (legacy/v1.0) reasoning flow through explanations, without breaking any existing entry point or test.

**Architecture:** Root `cli/` and `tui/` become thin compatibility shims over new real packages `jiminy/interfaces/cli/` and `jiminy/interfaces/tui/`. Scenario discovery and classification live in `jiminy/interfaces/tui/app/scenario_loader.py`. Two controllers (`LegacyController`, `VersionedController`) share an `EvaluationResult` shape. The Textual app starts on the picker when no scenario is given and on the main screen otherwise. Versioned scenario preparation is extracted to `jiminy/scenario/preparation.py` and reused by both the CLI and the TUI.

**Tech Stack:** Python >= 3.9, Textual 8.x, PyYAML, existing JIMINY reasoning/ASPIC+/causal/decision/explanation modules.

**Spec:** `docs/development/superpowers/2026-12-16-terminal-interfaces-tui-design.md`

## Global Constraints

- Python >= 3.9; use `from __future__ import annotations`; no 3.10-only syntax (`X | Y` type unions, `match`).
- Textual 8.x; textual is an optional `[tui]` extra; Pillow and Graphviz stay optional and must not be required to start the TUI or complete the flow.
- No commits, tags or pushes (AGENTS.md and spec non-goals); the working tree is the deliverable.
- Do not delete root `cli/` or `tui/` files: they become compatibility shims re-exporting the real modules (user instruction "no borres").
- Entry points unchanged: `jiminy = cli.main:main`, `jiminy-aspic = cli.aspic_cli:main`, `jiminy-causal = cli.causal_cli:main`; add `jiminy-tui = jiminy.interfaces.tui.run_tui:main`.
- No changes to reasoning algorithms, semantics, or expected test outcomes; the existing `tests/` stay green.
- Scenario loading only through `jiminy.yaml_loader.load_scenario` (legacy) and `jiminy.scenario.load_scenario_file` (v1.0).
- `jiminy` import must not import textual; `cmd_tui` imports the TUI lazily.
- Existing imports `cli.main`, `cli.jiminy_cli`, `tui.app`, `tui.app.aspic_causal_render`, `tui.app.aspic_causal_panels`, and `python -m tui.run_tui` keep working.
- Do not delete or weaken existing tests; new tests are additive.

## Review Focus

- A missing or invalid `--scenario`/causal JSON must produce a notice and leave the app usable, never a traceback.
- Discovery must not silently drop invalid files and must suppress `yaml_loader` stdout diagnostics.
- A v1.0 scenario must never show togglable facts or the legacy Actions panel; a legacy scenario must never show the DecisionPanel.
- TUI start/evaluate/explain must work with `graphviz` and `PIL` absent (lazy imports only).
- `jiminy tui --help` must not import textual or launch the app; the `jiminy` CLI must stay import-safe.
- Admissible/conflict-free semantics can enumerate thousands of extensions; panels must cap displayed extensions so the TUI stays usable.

---

### Task 1: CLI consolidation and shims

**Files:**
- Create: `jiminy/interfaces/__init__.py`
- Create: `jiminy/interfaces/cli/__init__.py`
- Create: `jiminy/interfaces/cli/main.py` (real code moved from `cli/main.py`)
- Create: `jiminy/interfaces/cli/aspic_cli.py` (moved)
- Create: `jiminy/interfaces/cli/causal_cli.py` (moved)
- Create: `jiminy/interfaces/cli/jiminy_cli.py` (moved; lazy Graphviz imports, no `sys.path` hack)
- Modify: `cli/main.py`, `cli/aspic_cli.py`, `cli/causal_cli.py`, `cli/jiminy_cli.py` → compatibility shims
- Modify: `pyproject.toml` packages list
- Test: `tests/test_interfaces_cli.py`

**Interfaces:**
- Consumes: nothing new.
- Produces: `jiminy.interfaces.cli.main` with `main(argv=None) -> int`, `build_parser() -> argparse.ArgumentParser`, `EXIT_OK=0`, `EXIT_ERROR=1`, `EXIT_USAGE=2`, `EXIT_BACKEND=3`, `VIEWS`; `jiminy.interfaces.cli.aspic_cli.main`, `jiminy.interfaces.cli.causal_cli.main`, `jiminy.interfaces.cli.jiminy_cli.main`. Root shims re-export the same callables.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_interfaces_cli.py
from __future__ import annotations


def test_cli_shims_reexport_real_modules():
    import cli.main as root_main
    import jiminy.interfaces.cli.main as real_main

    assert root_main.main is real_main.main
    assert root_main.build_parser is real_main.build_parser
    assert root_main.EXIT_OK == real_main.EXIT_OK == 0
    assert root_main.EXIT_ERROR == real_main.EXIT_ERROR == 1
    assert root_main.EXIT_USAGE == real_main.EXIT_USAGE == 2
    assert root_main.EXIT_BACKEND == real_main.EXIT_BACKEND == 3
    assert root_main.VIEWS == real_main.VIEWS


def test_legacy_cli_shims_reexport_real_modules():
    import cli.aspic_cli as root_aspic
    import cli.causal_cli as root_causal
    import cli.jiminy_cli as root_legacy
    import jiminy.interfaces.cli.aspic_cli as real_aspic
    import jiminy.interfaces.cli.causal_cli as real_causal
    import jiminy.interfaces.cli.jiminy_cli as real_legacy

    assert root_aspic.main is real_aspic.main
    assert root_causal.main is real_causal.main
    assert root_legacy.main is real_legacy.main
    assert callable(root_aspic.main)
    assert callable(root_causal.main)
    assert callable(root_legacy.main)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_interfaces_cli.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'jiminy.interfaces'`.

- [ ] **Step 3: Create the real packages and move the code**

Create `jiminy/interfaces/__init__.py` and `jiminy/interfaces/cli/__init__.py` with module docstrings. Copy `cli/main.py`, `cli/aspic_cli.py`, and `cli/causal_cli.py` verbatim into `jiminy/interfaces/cli/`. Copy `cli/jiminy_cli.py` and remove the `ROOT = ...; sys.path.append(ROOT)` block; move `from graphviz import Digraph`, `GraphVisualizer`, and `ArgumentationVisualizer` imports inside `main()` (only the code paths that need them).

- [ ] **Step 4: Replace root `cli/` files with import-safe shims**

`cli/main.py`:

```python
"""Compatibility shim for the consolidated JIMINY CLI."""
from __future__ import annotations

from jiminy.interfaces.cli.main import (
    EXIT_BACKEND,
    EXIT_ERROR,
    EXIT_OK,
    EXIT_USAGE,
    VIEWS,
    build_parser,
    main,
)

__all__ = [
    "EXIT_BACKEND", "EXIT_ERROR", "EXIT_OK", "EXIT_USAGE", "VIEWS",
    "build_parser", "main",
]
```

`cli/aspic_cli.py` and `cli/causal_cli.py` re-export their `EXIT_*`, `build_parser`, `load_theory`/`load_model`, and `main` names from the real modules. `cli/jiminy_cli.py` re-exports `main`.

- [ ] **Step 5: Add the new packages to `pyproject.toml`**

Add `"jiminy.interfaces"` and `"jiminy.interfaces.cli"` to `[tool.setuptools].packages`, keeping `cli`, `tui`, `tui.app`.

- [ ] **Step 6: Run the new and baseline CLI tests**

Run: `.venv/bin/python -m pytest tests/test_interfaces_cli.py tests/test_cli_main.py tests/test_aspic_cli.py tests/test_causal_cli.py -q`
Expected: PASS.

---

### Task 2: TUI consolidation and shims

**Files:**
- Create: `jiminy/interfaces/tui/__init__.py`
- Create: `jiminy/interfaces/tui/app/__init__.py`
- Create: `jiminy/interfaces/tui/app/app.py`, `controller.py`, `panels.py`, `messages.py`, `results_panel.py`, `graph_panel.py`, `dung_ascii.py`, `dung_storyboard.py`, `aspic_causal_render.py`, `aspic_causal_panels.py`, `jiminy_ui.tcss` (moved)
- Create: `jiminy/interfaces/tui/run_tui.py` (moved; exposes `main(argv=None) -> int`)
- Modify: all existing `tui/app/*.py` and `tui/run_tui.py` → compatibility shims (files are preserved, not deleted)
- Modify: `pyproject.toml` packages and package-data
- Test: `tests/test_interfaces_tui.py`

**Interfaces:**
- Consumes: `jiminy.interfaces.cli.*` from Task 1 (not imported by TUI).
- Produces: `jiminy.interfaces.tui.app.JiminyTUI`; `jiminy.interfaces.tui.app.aspic_causal_render` render functions; `jiminy.interfaces.tui.app.aspic_causal_panels` panel classes; `jiminy.interfaces.tui.run_tui.main(argv=None) -> int`. Root `tui.app`, `tui.app.aspic_causal_render`, `tui.app.aspic_causal_panels`, and `tui.run_tui` re-export the same objects.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_interfaces_tui.py
from __future__ import annotations


def test_tui_shims_reexport_real_modules():
    import tui.app as root_app
    import jiminy.interfaces.tui.app as real_app

    assert root_app.JiminyTUI is real_app.JiminyTUI


def test_tui_render_and_panel_shims_reexport_real_modules():
    from tui.app.aspic_causal_render import render_aspic_framework as root_render
    from jiminy.interfaces.tui.app.aspic_causal_render import (
        render_aspic_framework as real_render,
    )
    from tui.app.aspic_causal_panels import AspicGraphPanel as root_panel
    from jiminy.interfaces.tui.app.aspic_causal_panels import (
        AspicGraphPanel as real_panel,
    )

    assert root_render is real_render
    assert root_panel is real_panel


def test_run_tui_shim_exposes_main():
    import tui.run_tui as root_run
    import jiminy.interfaces.tui.run_tui as real_run

    assert root_run.main is real_run.main
    assert callable(root_run.main)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_interfaces_tui.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'jiminy.interfaces.tui'`.

- [ ] **Step 3: Create the real TUI package**

Copy every file from `tui/app/` into `jiminy/interfaces/tui/app/`, preserving relative imports; copy `jiminy_ui.tcss` next to the real `app.py` so `CSS_PATH = "jiminy_ui.tcss"` resolves there. Create `jiminy/interfaces/tui/__init__.py` (docstring) and `jiminy/interfaces/tui/app/__init__.py` with `from .app import JiminyTUI`.

Make Pillow lazy: in `panels.py` and `graph_panel.py`, remove the top-level `from PIL import Image as PILImage`; import it inside `_png_to_ascii` and return `"[Pillow not installed: graph ASCII unavailable]"` on `ImportError`.

Make Graphviz lazy in the moved `controller.py`: remove the top-level `ArgumentationVisualizer` import and remove the automatic graph rendering from `evaluate`; return `graph_path=None` there. (Task 4 replaces this controller with `controllers.py`.)

Create `jiminy/interfaces/tui/run_tui.py` as a module with `main(argv=None) -> int`; for this task it keeps the historical positional form (`scenario [causal_model]`) and prints usage when no scenario is given (Task 5 replaces it with the picker).

- [ ] **Step 4: Replace root `tui/` files with import-safe shims**

`tui/app/__init__.py` re-exports `JiminyTUI`; `tui/app/aspic_causal_render.py` re-exports the five render functions; `tui/app/aspic_causal_panels.py` re-exports `AspicGraphPanel`, `CausalModelPanel`, `ExplanationPanel`. Preserve the remaining `tui/app/*.py` files as shims re-exporting their real counterparts (`app.py` → `JiminyTUI`; `controller.py` → `JiminyController`; `panels.py`, `messages.py`, `results_panel.py`, `graph_panel.py`, `dung_ascii.py`, `dung_storyboard.py` → their names). `tui/run_tui.py`:

```python
"""Compatibility shim for the real TUI launcher."""
from __future__ import annotations

from jiminy.interfaces.tui.run_tui import main

if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 5: Update packaging**

Add `"jiminy.interfaces.tui"` and `"jiminy.interfaces.tui.app"` to `[tool.setuptools].packages`; add:

```toml
[tool.setuptools.package-data]
"jiminy.interfaces.tui.app" = ["*.tcss"]
```

- [ ] **Step 6: Run the new and baseline TUI tests**

Run: `.venv/bin/python -m pytest tests/test_interfaces_tui.py tests/test_tui_aspic_causal.py -q`
Expected: PASS.

---

### Task 3: Scenario discovery and classification

**Files:**
- Create: `jiminy/interfaces/tui/app/scenario_loader.py`
- Test: `tests/test_scenario_discovery.py`

**Interfaces:**
- Consumes: `jiminy.yaml_loader.load_scenario`, `jiminy.scenario.load_scenario_file`, `jiminy.causal.model.CausalModel.from_dict`.
- Produces:
  - `ScenarioEntry(path: Path, label: str, schema: str, group: str, error: Optional[str])` where `schema` is `"legacy"`, `"v1.0"` or `"invalid"`.
  - `CausalModelEntry(path: Path, label: str, valid: bool, error: Optional[str])`.
  - `discover_scenarios(directory: Union[str, Path]) -> List[ScenarioEntry]` (recursive `.yaml`/`.yml`, sorted, grouped by relative directory).
  - `discover_causal_models(directory: Union[str, Path]) -> List[CausalModelEntry]` (recursive `.json`).
  - `detect_schema(path: Union[str, Path]) -> str` → `"v1.0"` when the YAML mapping has `schema_version`, else `"legacy"`.
  - `load_controller(path, causal_model_path=None)` → `LegacyController` or `VersionedController` (lazy import from `.controllers`; Task 4 provides the classes).

- [ ] **Step 1: Write the failing test**

```python
# tests/test_scenario_discovery.py
from __future__ import annotations

import shutil
from pathlib import Path

import yaml

from jiminy.interfaces.tui.app.scenario_loader import (
    detect_schema,
    discover_causal_models,
    discover_scenarios,
)


def test_detect_schema_distinguishes_legacy_and_versioned():
    assert detect_schema("scenarios/agrobot.yaml") == "legacy"
    assert detect_schema("scenarios/phase_v/emergency_stop.yaml") == "v1.0"


def test_discover_scenarios_classifies_and_groups(tmp_path):
    legacy = tmp_path / "legacy.yaml"
    legacy.write_text(
        yaml.safe_dump(
            {
                "description": "legacy demo",
                "context": [{"id": "w1", "description": "fact"}],
                "norms": [
                    {
                        "id": "n1",
                        "body": ["w1"],
                        "conclusion": "d1",
                        "type": "r",
                        "stakeholder": "S",
                    }
                ],
                "contrariness": {},
                "priorities": {},
            }
        ),
        encoding="utf-8",
    )
    versioned_dir = tmp_path / "v"
    versioned_dir.mkdir()
    shutil.copy("scenarios/phase_v/emergency_stop.yaml", versioned_dir / "emergency_stop.yaml")
    invalid = tmp_path / "broken.yaml"
    invalid.write_text("schema_version: '1.0'\nscenario_id: broken\n", encoding="utf-8")

    entries = discover_scenarios(tmp_path)
    by_name = {entry.path.name: entry for entry in entries}

    assert by_name["legacy.yaml"].schema == "legacy"
    assert by_name["legacy.yaml"].label == "legacy demo"
    assert by_name["emergency_stop.yaml"].schema == "v1.0"
    assert by_name["emergency_stop.yaml"].group == "v"
    assert by_name["broken.yaml"].schema == "invalid"
    assert by_name["broken.yaml"].error


def test_discovery_suppresses_legacy_loader_stdout(capsys):
    entries = discover_scenarios("scenarios")
    captured = capsys.readouterr()
    assert "[INFO]" not in captured.out
    assert any(entry.path.name == "agrobot.yaml" and entry.schema == "legacy" for entry in entries)
    assert any(
        entry.path.name == "emergency_stop.yaml" and entry.schema == "v1.0"
        for entry in entries
    )


def test_discover_causal_models_marks_invalid(tmp_path):
    shutil.copy("scenarios/causal/forest_fire.json", tmp_path / "forest_fire.json")
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")

    entries = discover_causal_models(tmp_path)
    by_name = {entry.path.name: entry for entry in entries}

    assert by_name["forest_fire.json"].valid is True
    assert by_name["forest_fire.json"].label == "forest_fire"
    assert by_name["broken.json"].valid is False
    assert by_name["broken.json"].error
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_scenario_discovery.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'jiminy.interfaces.tui.app.scenario_loader'`.

- [ ] **Step 3: Implement `scenario_loader.py`**

Walk the directory recursively, skipping hidden directories; sort files by path. For each scenario file: read YAML with `yaml.safe_load`; on read/YAML errors create an invalid entry. If the mapping contains `schema_version`, set schema `"v1.0"` and validate with `load_scenario_file(path)`; otherwise set `"legacy"` and validate with `load_scenario(path)` inside `contextlib.redirect_stdout(io.StringIO())` so `[INFO]` diagnostics never reach the TUI. Use `data.get("description")` when it is a non-empty string, else the file stem, as the label; group is `path.parent.relative_to(root).as_posix()` or `"."`. Invalid entries carry the exception text in `error` and are returned, never dropped.

For causal models: read JSON, build with `CausalModel.from_dict`, label from `data.get("name")` or the stem; invalid files are returned with `valid=False` and `error`.

`detect_schema` reads the YAML mapping and returns `"v1.0"` iff `"schema_version" in mapping`, else `"legacy"`.

- [ ] **Step 4: Run the discovery tests**

Run: `.venv/bin/python -m pytest tests/test_scenario_discovery.py -q`
Expected: PASS.

---

### Task 4: Preparation extraction and controllers

**Files:**
- Create: `jiminy/scenario/preparation.py`
- Modify: `jiminy/interfaces/cli/main.py` (import `prepare_scenario`, delete local `_jiminy`/`_prepare`)
- Create: `jiminy/interfaces/tui/app/controllers.py`
- Modify: `jiminy/interfaces/tui/app/controller.py` (compatibility aliases)
- Test: `tests/test_tui_controllers.py`

**Interfaces:**
- Consumes: `jiminy.scenario.load_scenario_file`, `jiminy.yaml_loader.load_scenario`, `jiminy.scenario.preparation.prepare_scenario`.
- Produces:
  - `jiminy.scenario.preparation.prepare_scenario(scenario) -> SimpleNamespace` with the existing CLI fields (`scenario`, `jim`, `world`, `context_facts`, `decision`, `selected_interventions`, `merged_theory`, `arguments`, `attacks`, `defeats`, `acceptance`, `causal_claims`).
  - `EvaluationResult` dataclass with `accepted`, `rejected`, `arguments`, `narrative`, `actions`, `graph_path`, `args_description`, `decision`, `theory`, `acceptance`, `attacks`, `defeats`.
  - `LegacyController(scenario_path, causal_model_path=None)` with `mode="legacy"`, `schema_badge="legacy"`, `default_semantics="priority"`, `semantics_options()`, `get_possible_facts()`, `evaluate(active_facts, semantics="priority") -> EvaluationResult`, `build_aspic_theory(active_facts)`, `aspic_semantics(semantics)`, `causal_exogenous()`, `build_explanations(active_facts, semantics)`.
  - `VersionedController(scenario_path, causal_model_path=None)` with `mode="v1.0"`, `schema_badge="v1.0"`, `default_semantics="grounded"`, the same methods; `evaluate` ignores toggled facts and returns the decision plus ASPIC acceptance for the chosen semantics.
  - `JiminyController = LegacyController` alias in `controllers.py`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_tui_controllers.py
from __future__ import annotations

import contextlib
import io
import sys


def test_prepare_scenario_matches_cli_decision():
    from jiminy.scenario import load_scenario_file
    from jiminy.scenario.preparation import prepare_scenario

    with contextlib.redirect_stdout(io.StringIO()):
        prep = prepare_scenario(load_scenario_file("scenarios/phase_v/emergency_stop.yaml"))

    assert prep.decision.selected.action_id == "brake"
    assert prep.world["collision"] == 1
    assert prep.context_facts == ["brake=0", "collision=1", "emergency=1"]


def test_legacy_controller_facts_and_evaluation():
    from jiminy.interfaces.tui.app.controllers import LegacyController

    controller = LegacyController("scenarios/agrobot.yaml")
    assert controller.mode == "legacy"
    assert controller.default_semantics == "priority"
    assert "w1" in controller.get_possible_facts()

    result = controller.evaluate(["w1", "w2"], "priority")
    assert result.accepted
    assert result.arguments
    assert result.graph_path is None
    assert "w1" in result.args_description


def test_legacy_controller_naive_semantics_uses_active_facts():
    from jiminy.interfaces.tui.app.controllers import LegacyController

    controller = LegacyController("scenarios/agrobot.yaml")
    result = controller.evaluate(["w1"], "naive")
    assert result.accepted is not None


def test_versioned_controller_read_only_facts_and_decision():
    from jiminy.interfaces.tui.app.controllers import VersionedController

    controller = VersionedController("scenarios/phase_v/emergency_stop.yaml")
    assert controller.mode == "v1.0"
    assert controller.default_semantics == "grounded"
    facts = controller.get_possible_facts()
    assert "emergency=1" in facts
    assert controller.evaluate([], "grounded").decision.selected.action_id == "brake"


def test_versioned_controller_explanations_have_three_sections():
    from jiminy.interfaces.tui.app.controllers import VersionedController

    controller = VersionedController("scenarios/phase_v/emergency_stop.yaml")
    explanations = controller.build_explanations([], "grounded")
    assert explanations["argumentative"] is not None
    assert explanations["causal"] is not None
    assert explanations["decision"] is not None
    assert explanations["argumentative"]["payload"]["conclusion"] == "brake"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_tui_controllers.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'jiminy.scenario.preparation'`.

- [ ] **Step 3: Extract `prepare_scenario`**

Move `_jiminy` and `_prepare` from `jiminy/interfaces/cli/main.py` into `jiminy/scenario/preparation.py` unchanged (rename `_prepare` to `prepare_scenario`, keep `_jiminy` private). Import `prepare_scenario` in `jiminy/interfaces/cli/main.py` and replace `_prepare(` calls with `prepare_scenario(`. This is a pure refactor: CLI behavior and tests must not change.

- [ ] **Step 4: Implement the controllers**

`LegacyController` refactors the current `JiminyController`: load with `load_scenario` inside `redirect_stdout`, build `Jiminy`, load the optional causal model with `CausalModel.from_dict`, expose togglable facts from `context_desc`, and semantics `["priority", "naive", "grounded", "preferred", "stable", "preferred_head"]`. In `evaluate`, suppress engine stdout, generate arguments, pass `active_facts` (not the argument list) to `compute_extension` when semantics is `"naive"`, and pass the argument list otherwise; return `graph_path=None` (no automatic Graphviz rendering). `aspic_semantics` maps `priority` and `preferred_head` to `preferred`, and keeps `grounded`, `preferred`, `stable`, `naive`.

`VersionedController` loads with `load_scenario_file`, calls `prepare_scenario`, and uses the embedded causal model. `get_possible_facts` returns `{f"{name}={value}": variable.description}` for every baseline world variable. `evaluate` ignores `active_facts`, recomputes acceptance with `merged_theory.acceptance(semantics, arguments=prep.arguments, defeats=prep.defeats, backend="reference")`, and returns accepted/rejected ASPIC arguments, the decision, the merged theory, acceptance, attacks and defeats. Semantics options are `["grounded", "preferred", "stable", "naive", "complete", "admissible", "conflict_free"]`.

`build_explanations`:
- Legacy: build the theory from active facts, pick a conclusion from skeptical/credulous/any argument under the mapped ASPIC semantics, return `explain_conclusion(...)` plus `causal_explanation(...)` when an external model is loaded.
- Versioned: build `build_argumentative_explanation(...)` over the merged theory under the chosen semantics (arguments/attacks/defeats/acceptance as dicts, conclusion = selected action id or `"(abstain)"`, provenance `theory_hash`), `build_causal_explanation(...)` from the embedded model and baseline outcome, and `build_decision_explanation(...)`; return each `.to_dict()` under `argumentative`, `causal`, `decision`. Cap the acceptance `extensions` list at 20 entries in the argumentative payload to keep admissible/conflict-free rendering usable.

- [ ] **Step 5: Run the controller tests and baseline CLI tests**

Run: `.venv/bin/python -m pytest tests/test_tui_controllers.py tests/test_cli_main.py -q`
Expected: PASS.

---

### Task 5: Launch command, pickers, and run_tui flags

**Files:**
- Modify: `jiminy/interfaces/cli/main.py` (add `cmd_tui`, `tui` subparser, no stdout redirect for `tui`)
- Modify: `jiminy/interfaces/tui/run_tui.py` (flags + positional compatibility + picker)
- Create: `jiminy/interfaces/tui/app/screens.py`
- Modify: `jiminy/interfaces/tui/app/app.py` (picker startup, `load_scenario`, status/select/mode wiring)
- Modify: `jiminy/interfaces/tui/app/panels.py` (read-only facts, `set_facts`, `active_facts`, `DecisionPanel`)
- Test: `tests/test_tui_launch.py`

**Interfaces:**
- Consumes: `discover_scenarios`, `discover_causal_models`, `load_controller` (Tasks 3–4).
- Produces:
  - `jiminy.interfaces.cli.main.cmd_tui(args) -> int`; `jiminy tui [--scenario PATH] [--causal-model PATH] [--scenarios-dir DIR] [--causal-dir DIR]`.
  - `jiminy.interfaces.tui.run_tui.main(argv=None) -> int`; `build_parser() -> argparse.ArgumentParser`.
  - `ScenarioPickerScreen`, `CausalModelPickerScreen` in `screens.py`.
  - `JiminyTUI(scenario_path=None, causal_model_path=None, scenarios_dir="scenarios", causal_dir="scenarios/causal")`; `async load_scenario(scenario_path, causal_model_path=None)`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_tui_launch.py
from __future__ import annotations

import asyncio

from textual.widgets import Checkbox, OptionList

from jiminy.interfaces.tui.app import JiminyTUI
from jiminy.interfaces.tui.app.screens import (
    CausalModelPickerScreen,
    ScenarioPickerScreen,
)


def test_jiminy_tui_help_does_not_launch(capsys):
    from cli.main import main

    assert main(["tui", "--help"]) == 0
    captured = capsys.readouterr()
    assert "--scenario" in captured.out
    assert "--causal-model" in captured.out


def test_run_tui_help(capsys):
    from jiminy.interfaces.tui.run_tui import main

    assert main(["--help"]) == 0
    captured = capsys.readouterr()
    assert "--scenario" in captured.out


def test_versioned_picker_reaches_main_screen():
    async def run():
        app = JiminyTUI()
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            assert isinstance(app.screen, ScenarioPickerScreen)
            options = app.screen.query_one(OptionList)
            labels = [str(option.prompt) for option in options.options]
            index = next(i for i, label in enumerate(labels) if "emergency_stop" in label)
            options.highlighted = index
            await pilot.press("enter")
            await pilot.pause()
            assert app.controller.mode == "v1.0"
            assert app.controller.scenario_id == "emergency_stop"
            assert app.query(Checkbox) == []
            assert app.query_one("#decision_panel").display is True
            assert app.query_one("#actions_panel").display is False

    asyncio.run(run())


def test_legacy_picker_goes_through_causal_picker():
    async def run():
        app = JiminyTUI()
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            options = app.screen.query_one(OptionList)
            labels = [str(option.prompt) for option in options.options]
            index = next(i for i, label in enumerate(labels) if "agrobot" in label)
            options.highlighted = index
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CausalModelPickerScreen)
            causal_options = app.screen.query_one(OptionList)
            causal_options.highlighted = 0
            await pilot.press("enter")
            await pilot.pause()
            assert app.controller.mode == "legacy"
            assert app.controller.scenario_id == "agrobot"

    asyncio.run(run())


def test_scenario_argument_skips_pickers():
    async def run():
        app = JiminyTUI(scenario_path="scenarios/agrobot.yaml")
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            assert app.controller.mode == "legacy"
            assert app.screen is app.screen_stack[0]

    asyncio.run(run())


def test_invalid_scenario_argument_opens_picker_with_notice():
    async def run():
        app = JiminyTUI(scenario_path="scenarios/does_not_exist.yaml")
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            assert app.controller is None
            assert isinstance(app.screen, ScenarioPickerScreen)
            assert app.startup_notice

    asyncio.run(run())


def test_picker_escape_exits_cleanly():
    async def run():
        app = JiminyTUI()
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            await pilot.press("escape")
        assert app.return_code == 0

    asyncio.run(run())
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_tui_launch.py -q`
Expected: FAIL (no `tui` subcommand / no picker screens).

- [ ] **Step 3: Add the `tui` subcommand**

In `jiminy/interfaces/cli/main.py`, add `cmd_tui` that lazily imports `jiminy.interfaces.tui.run_tui.main`, prints a one-line install hint and returns `EXIT_BACKEND` on `ImportError`, and forwards `--scenario`, `--causal-model`, `--scenarios-dir`, `--causal-dir`. Add the `tui` subparser with those four flags. In `main()`, call the handler directly for `command == "tui"` (no `redirect_stdout`, which would break Textual's terminal driver).

- [ ] **Step 4: Implement `run_tui.py`**

`main(argv=None)` parses `--scenario`, `--causal-model`, `--scenarios-dir`, `--causal-dir` plus the historical positionals `scenario [causal_model]`; `--scenario`/`--causal-model` win over positionals. With no scenario it constructs `JiminyTUI()` (picker); with a scenario it constructs `JiminyTUI(scenario_path=..., causal_model_path=...)`. It imports `JiminyTUI` lazily inside `main`, prints the install hint and returns `EXIT_BACKEND` if textual is missing, runs the app, and returns `app.return_code` (0 for a clean Esc exit).

- [ ] **Step 5: Implement pickers and app loading**

`ScenarioPickerScreen` lists discovered scenarios grouped by directory with `legacy`/`v1.0`/`invalid` badges; selecting an invalid entry notifies and stays; selecting `v1.0` shows the informational notice and calls `await app.load_scenario(path)`; selecting legacy pushes `CausalModelPickerScreen` with discovered models plus `(none)`. `CausalModelPickerScreen` selects a model (invalid models notify and stay) or `(none)` and calls `await app.load_scenario(scenario_path, causal_model_path)`. Both bind `escape` to `self.app.exit(0)`.

`JiminyTUI.__init__` stores `startup_notice` and loads the controller when `scenario_path` is given; on load failure it leaves `controller=None` and the picker is pushed on mount with the notice. `async load_scenario` builds the controller via `load_controller`, sets `current_semantics` to its default, pops all picker screens, refreshes the facts panel/status/mode widgets, and notifies the v1.0 schema message (and the ignored-causal-model notice when a causal model was supplied for a versioned scenario).

- [ ] **Step 6: Implement read-only facts, status, semantics Select, and DecisionPanel**

`FactsPanel(facts_dict=None, readonly=False)` renders `Checkbox` rows for legacy and `Static` rows for versioned; add `set_facts(facts_dict, readonly=False)` (reset `checkboxes`, call `recompose()`) and `active_facts()` (returns checked ids, or `[]` when read-only). Add `DecisionPanel` (selected action, ranked candidates with criteria, reason, abstention, Pareto frontier, unresolved). The main screen adds `Static(id="status_panel")` (scenario id, schema badge, current semantics), `Select(id="semantics_select")`, and composes `DecisionPanel`; the Actions panel and Decision panel are shown/hidden by mode. `Select.Changed` only updates the header; `n`/`p` update the Select and re-evaluate (`p` maps to `preferred` for versioned with a notice).

- [ ] **Step 7: Run the launch tests and the TUI smoke test**

Run: `.venv/bin/python -m pytest tests/test_tui_launch.py tests/test_tui_aspic_causal.py -q`
Expected: PASS.

---

### Task 6: Dual-mode flow through explanations

**Files:**
- Modify: `jiminy/interfaces/tui/app/app.py` (evaluation, ASPIC, causal, explanations actions)
- Modify: `jiminy/interfaces/tui/app/aspic_causal_render.py` (versioned/decision renderers, extension cap)
- Modify: `jiminy/interfaces/tui/app/aspic_causal_panels.py` (`show_versioned`)
- Modify: `jiminy/interfaces/tui/app/messages.py` (`ShowEvaluation.decision`)
- Modify: `jiminy/interfaces/tui/app/jiminy_ui.tcss` (status/select/decision styling)
- Test: `tests/test_tui_versioned_flow.py`, `tests/test_tui_legacy_flow.py`

**Interfaces:**
- Consumes: controllers from Task 4, panels/launch from Task 5.
- Produces: `render_versioned_argumentative_explanation`, `render_versioned_causal_explanation`, `render_decision_explanation`; `ExplanationPanel.show_versioned(argumentative, causal, decision)`; `ShowEvaluation(..., decision=None)`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_tui_versioned_flow.py
from __future__ import annotations

import asyncio

from jiminy.interfaces.tui.app import JiminyTUI


def _panel_text(app, selector):
    panel = app.query_one(selector)
    content = getattr(panel, "content", None)
    renderable = getattr(content, "renderable", content)
    return str(renderable)


def test_versioned_flow_reaches_decision_and_all_explanations():
    async def run():
        app = JiminyTUI(scenario_path="scenarios/phase_v/emergency_stop.yaml")
        async with app.run_test(size=(140, 60)) as pilot:
            await pilot.pause()
            assert app.controller.mode == "v1.0"
            assert "v1.0" in _panel_text(app, "#status_panel")
            await pilot.press("e")
            await pilot.pause()
            assert "brake" in _panel_text(app, "#decision_panel")
            assert "ACCEPTED" in _panel_text(app, "#argumentation_panel")
            await pilot.press("a")
            await pilot.pause()
            assert "ASPIC+ ARGUMENTATION FRAMEWORK" in _panel_text(app, "#aspic_panel")
            await pilot.press("c")
            await pilot.pause()
            assert "CAUSAL MODEL" in _panel_text(app, "#causal_panel")
            await pilot.press("x")
            await pilot.pause()
            explanation_text = _panel_text(app, "#explanation_panel")
            assert "ARGUMENTATIVE EXPLANATION" in explanation_text
            assert "CAUSAL EXPLANATION" in explanation_text
            assert "DECISION EXPLANATION" in explanation_text

    asyncio.run(run())
```

```python
# tests/test_tui_legacy_flow.py
from __future__ import annotations

import asyncio
import sys


def test_legacy_evaluate_without_graphviz_or_pillow(monkeypatch):
    monkeypatch.setitem(sys.modules, "graphviz", None)
    monkeypatch.setitem(sys.modules, "PIL", None)
    monkeypatch.setitem(sys.modules, "PIL.Image", None)

    from jiminy.interfaces.tui.app.controllers import LegacyController

    controller = LegacyController("scenarios/agrobot.yaml")
    result = controller.evaluate(["w1", "w2"], "priority")
    assert result.accepted
    assert result.graph_path is None


def test_legacy_flow_shows_actions_not_decision():
    from jiminy.interfaces.tui.app import JiminyTUI

    async def run():
        app = JiminyTUI(scenario_path="scenarios/agrobot.yaml")
        async with app.run_test(size=(140, 60)) as pilot:
            await pilot.pause()
            facts = app.query_one("#facts_panel")
            for checkbox in facts.checkboxes.values():
                checkbox.value = True
            await pilot.press("e")
            await pilot.pause()
            assert app.query_one("#actions_panel").display is True
            assert app.query_one("#decision_panel").display is False
            assert "ACCEPTED" in str(app.query_one("#argumentation_panel").renderable)

    asyncio.run(run())
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_tui_versioned_flow.py tests/test_tui_legacy_flow.py -q`
Expected: FAIL (missing renderers/`show_versioned`/decision wiring).

- [ ] **Step 3: Wire evaluation and panels**

Extend `ShowEvaluation` with `decision=None`. In `action_evaluate`, read `facts_panel.active_facts()`, call `controller.evaluate(active, current_semantics)`, post the message, show the DecisionPanel when `result.decision` is set, and refresh the status header. In `action_aspic_graph`, use `controller.aspic_semantics(current_semantics)`; in `action_causal_model`, pass `controller.causal_exogenous()`; in `action_explanations`, call `controller.build_explanations(...)` and render argumentative-only for legacy without a causal model, `show` for legacy with causal, and `show_versioned` for v1.0.

- [ ] **Step 4: Add the versioned and decision renderers**

Add `render_versioned_argumentative_explanation(explanation)` (question, answer, conclusion, arguments, attacks, defeats, acceptance/extensions, provenance), `render_versioned_causal_explanation(explanation)` (question, answer, outcome, causes, responsibility), and `render_decision_explanation(explanation)` (policy, selected/abstained, reason, ranked criteria, Pareto frontier, unresolved) with **no** verification/completeness lines. Extend `render_aspic_framework` to print at most 20 extensions and a `(showing first 20 of N)` note. Add `ExplanationPanel.show_versioned(argumentative, causal, decision)` that separates the three sections with rules and the existing "not interchangeable" note.

- [ ] **Step 5: Run the flow tests**

Run: `.venv/bin/python -m pytest tests/test_tui_versioned_flow.py tests/test_tui_legacy_flow.py tests/test_tui_launch.py tests/test_tui_aspic_causal.py -q`
Expected: PASS.

---

### Task 7: Packaging extras and documentation

**Files:**
- Modify: `pyproject.toml` (`tui` extra, `all`, script `jiminy-tui`)
- Modify: `requirements.txt` (add `textual`)
- Modify: `README.md` (TUI section)
- Modify: `docs/project/JIMINY_CLI.md` (`tui` subcommand and exit code)
- Modify: `AGENTS.md` (layout note for `jiminy/interfaces/` and shims)
- Test: `tests/test_packaging_tui.py`

**Interfaces:**
- Consumes: everything from Tasks 1–6.
- Produces: declared optional dependency, console script, and user-facing docs.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_packaging_tui.py
from __future__ import annotations

from pathlib import Path


def test_pyproject_declares_tui_extra_and_script():
    text = Path("pyproject.toml").read_text(encoding="utf-8")
    assert 'tui = ["textual>=8.0"]' in text
    assert 'jiminy-tui = "jiminy.interfaces.tui.run_tui:main"' in text
    assert '"jiminy.interfaces.tui.app"' in text
    assert '"jiminy.interfaces.tui.app" = ["*.tcss"]' in text


def test_requirements_and_docs_mention_tui():
    assert "textual" in Path("requirements.txt").read_text(encoding="utf-8")
    assert "jiminy tui" in Path("README.md").read_text(encoding="utf-8")
    assert "jiminy tui" in Path("docs/project/JIMINY_CLI.md").read_text(encoding="utf-8")
    assert "jiminy/interfaces/" in Path("AGENTS.md").read_text(encoding="utf-8")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_packaging_tui.py -q`
Expected: FAIL on the missing `tui` extra/script/docs.

- [ ] **Step 3: Update packaging and docs**

Add `tui = ["textual>=8.0"]` to `[project.optional-dependencies]`, add `textual` to `all`, add `jiminy-tui = "jiminy.interfaces.tui.run_tui:main"` to `[project.scripts]`, and add `textual` to `requirements.txt`. Replace the README TUI section with `pip install -e ".[tui]"`, `jiminy tui`, the `--scenario`/`--causal-model` forms, and the preserved `python -m tui.run_tui` form. Add the `jiminy tui` line and a short TUI section to `docs/project/JIMINY_CLI.md` (including exit code 3 when textual is missing). Add a note to `AGENTS.md` that real terminal-interface code lives in `jiminy/interfaces/` and root `cli/`/`tui/` are compatibility shims.

- [ ] **Step 4: Run the packaging test**

Run: `.venv/bin/python -m pytest tests/test_packaging_tui.py -q`
Expected: PASS.

---

### Task 8: Full-suite verification and final review

**Files:** none new.

- [ ] **Step 1: Run the full suite**

Run: `.venv/bin/python -m pytest tests/ -q`
Expected: all tests pass (baseline 640 + the new tests).

- [ ] **Step 2: Verify the CLI entry points and help paths**

Run: `.venv/bin/python -m cli.main --help`, `.venv/bin/python -m cli.aspic_cli --help`, `.venv/bin/python -m cli.causal_cli --help`, `.venv/bin/python -m tui.run_tui --help`, and `.venv/bin/python -c "import cli.main, cli.aspic_cli, cli.causal_cli, cli.jiminy_cli, tui.app, tui.app.aspic_causal_render, tui.app.aspic_causal_panels"`.
Expected: each exits 0 / imports cleanly; `jiminy tui --help` lists the four flags.

- [ ] **Step 3: Confirm optional backends stay optional**

Run: `.venv/bin/python -c "import sys; sys.modules['graphviz']=None; sys.modules['PIL']=None; sys.modules['PIL.Image']=None; from jiminy.interfaces.tui.app import JiminyTUI; from jiminy.interfaces.tui.app.controllers import LegacyController; c=LegacyController('scenarios/agrobot.yaml'); r=c.evaluate(['w1','w2'],'priority'); print(bool(r.accepted), r.graph_path)"`.
Expected: `True None`.

- [ ] **Step 4: Final review**

Review the complete working-tree diff against the spec and this plan (fresh-context reviewer if available; otherwise a self-review pass recorded in the ledger), re-grade findings by user effect, fix Critical/Important with RED→GREEN tests, and report rulings/deferred minors. Do not commit (AGENTS.md).
