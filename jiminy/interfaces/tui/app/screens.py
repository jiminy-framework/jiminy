"""Picker screens for choosing a scenario and an optional causal model."""

from __future__ import annotations

from pathlib import Path
from typing import Any, List, Optional

from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import Header, OptionList, Static
from textual.widgets.option_list import Option

from .scenario_loader import (
    CausalModelEntry,
    ScenarioEntry,
    discover_causal_models,
)


class ScenarioPickerScreen(Screen):
    """List discovered scenarios, grouped by directory, with schema badges."""

    BINDINGS = [Binding("escape", "cancel", "Cancel")]

    def __init__(
        self,
        entries: List[ScenarioEntry],
        notice: Optional[str] = None,
        scenarios_dir: str = "scenarios",
        causal_dir: str = "scenarios/causal",
        causal_model_path: Optional[str] = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.entries = list(entries)
        self.notice = notice
        self.scenarios_dir = scenarios_dir
        self.causal_dir = causal_dir
        self.causal_model_path = causal_model_path

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static("Select a scenario", id="picker_title")
        if self.notice:
            yield Static(self.notice, id="picker_notice")
        options = [
            Option(self._label(entry), id=str(index))
            for index, entry in enumerate(self.entries)
        ]
        yield Static("Enter: select — Esc: cancel", id="picker_hint")
        yield OptionList(*options, id="scenario_options")

    def on_mount(self) -> None:
        if self.notice:
            self.notify(self.notice)
        options = self.query_one("#scenario_options", OptionList)
        options.focus()
        if self.entries:
            options.highlighted = 0

    def _label(self, entry: ScenarioEntry) -> str:
        badge = "invalid" if entry.schema == "invalid" else entry.schema
        location = (
            entry.path.name
            if entry.group == "."
            else f"{entry.group}/{entry.path.name}"
        )
        return f"[{badge}] {location} — {entry.label}"

    async def on_option_list_option_selected(
        self, event: OptionList.OptionSelected
    ) -> None:
        entry = self.entries[int(event.option.id)]
        if entry.schema == "invalid":
            self.notify(
                f"Invalid scenario: {entry.error}", severity="error"
            )
            return
        if entry.schema == "v1.0":
            self._start_load(
                str(entry.path), self.causal_model_path
            )
            return
        if self.causal_model_path:
            self._start_load(
                str(entry.path), self.causal_model_path
            )
            return
        self._open_causal_picker(entry)

    def _open_causal_picker(self, entry: ScenarioEntry) -> None:
        async def open_picker() -> None:
            models = discover_causal_models(self.causal_dir)
            await self.app.push_screen(
                CausalModelPickerScreen(
                    models, scenario_path=entry.path
                )
            )

        self.app.run_worker(
            open_picker(),
            group="scenario-load",
            exclusive=True,
            exit_on_error=False,
        )

    def _start_load(
        self, scenario_path, causal_model_path=None
    ) -> None:
        async def load() -> None:
            try:
                await self.app.load_scenario(
                    scenario_path, causal_model_path
                )
            except Exception as exc:  # noqa: BLE001 - UI boundary
                self.app.notify(
                    f"Invalid scenario: {exc}", severity="error"
                )

        self.app.run_worker(
            load(),
            group="scenario-load",
            exclusive=True,
            exit_on_error=False,
        )

    def action_cancel(self) -> None:
        self.app.exit(0)


class CausalModelPickerScreen(Screen):
    """List discovered causal models plus a ``(none)`` option."""

    BINDINGS = [Binding("escape", "cancel", "Cancel")]

    def __init__(
        self,
        models: List[CausalModelEntry],
        scenario_path: Path,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self.models = list(models)
        self.scenario_path = Path(scenario_path)

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(
            f"Causal model for {self.scenario_path.name} (optional)",
            id="causal_title",
        )
        options = [Option("(none)", id="none")]
        for index, entry in enumerate(self.models):
            badge = "model" if entry.valid else "invalid"
            options.append(
                Option(
                    f"[{badge}] {entry.path.name} — {entry.label}",
                    id=f"model-{index}",
                )
            )
        yield Static("Enter: select — Esc: cancel", id="picker_hint")
        yield OptionList(*options, id="causal_options")

    def on_mount(self) -> None:
        options = self.query_one("#causal_options", OptionList)
        options.focus()
        options.highlighted = 0

    async def on_option_list_option_selected(
        self, event: OptionList.OptionSelected
    ) -> None:
        option_id = event.option.id or ""
        if option_id == "none":
            self._start_load(str(self.scenario_path), None)
            return

        index = int(option_id.split("-", 1)[1])
        entry = self.models[index]
        if not entry.valid:
            self.notify(
                f"Invalid causal model: {entry.error}", severity="error"
            )
            return
        self._start_load(str(self.scenario_path), str(entry.path))

    def _start_load(
        self, scenario_path, causal_model_path=None
    ) -> None:
        async def load() -> None:
            try:
                await self.app.load_scenario(
                    scenario_path, causal_model_path
                )
            except Exception as exc:  # noqa: BLE001 - UI boundary
                self.app.notify(
                    f"Invalid scenario: {exc}", severity="error"
                )

        self.app.run_worker(
            load(),
            group="scenario-load",
            exclusive=True,
            exit_on_error=False,
        )

    def action_cancel(self) -> None:
        self.app.exit(0)
