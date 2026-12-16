# ==============================================================================
# TUI APPLICATION FOR JIMINY — DUAL-MODE (LEGACY / SCHEMA 1.0)
# ==============================================================================

from __future__ import annotations

import json

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Footer, Select, Static
from textual.binding import Binding

from .dung_ascii import ascii_graph
from .dung_storyboard import build_dung_storyboard

from .scenario_loader import (
    discover_scenarios,
    load_controller,
)
from .screens import ScenarioPickerScreen
from .panels import (
    FactsPanel,
    ArgumentationPanel,
    ActionsPanel,
    DecisionPanel,
    NarrativePanel,
    GraphPanel,
    HelpPanel,
    DungGraphPanel,
)
from .aspic_causal_panels import (
    AspicGraphPanel,
    CausalModelPanel,
    ExplanationPanel,
)
from .messages import ShowEvaluation
from jiminy.causal.model import CausalModel


class MainScreen(Screen):
    """The main reasoning screen, composed with the active controller."""

    def compose(self) -> ComposeResult:
        controller = self.app.controller
        facts_dict = controller.get_possible_facts()
        readonly = controller.mode == "v1.0"

        facts = FactsPanel(
            facts_dict, readonly=readonly, id="facts_panel"
        )
        argumentation = ArgumentationPanel(id="argumentation_panel")
        actions = ActionsPanel(id="actions_panel")
        decision = DecisionPanel(id="decision_panel")
        narrative = NarrativePanel(id="narrative_panel")
        graph = GraphPanel(id="graph_panel")
        dung = DungGraphPanel(id="dung_panel")
        aspic = AspicGraphPanel(id="aspic_panel")
        causal = CausalModelPanel(id="causal_panel")
        explanations = ExplanationPanel(id="explanation_panel")

        semantics = Select(
            [
                (name, name)
                for name in controller.semantics_options()
            ],
            value=self.app.current_semantics,
            allow_blank=True,
            id="semantics_select",
        )

        yield Static(id="status_panel")
        yield semantics
        yield Horizontal(
            facts,
            Vertical(
                argumentation,
                actions,
                decision,
                narrative,
                graph,
                dung,
                aspic,
                causal,
                explanations,
                id="right-side",
            ),
        )
        yield HelpPanel()
        yield Footer()

    def on_mount(self) -> None:
        self._update_status()
        self._update_mode()

    def _update_status(self) -> None:
        controller = self.app.controller
        status = self.query_one("#status_panel", Static)
        status.update(
            f"[b]{controller.scenario_id}[/b] "
            f"[{controller.schema_badge}] — "
            f"semantics: {self.app.current_semantics}"
        )

    def _update_mode(self) -> None:
        controller = self.app.controller
        decision = self.query_one("#decision_panel", DecisionPanel)
        actions = self.query_one("#actions_panel", ActionsPanel)
        decision.display = controller.mode == "v1.0"
        actions.display = controller.mode == "legacy"

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id != "semantics_select":
            return
        if self.app.controller is None:
            return
        value = event.value
        if value is Select.NULL or value is None:
            return
        self.app.current_semantics = str(value)
        self._update_status()


class JiminyTUI(App):

    CSS_PATH = "jiminy_ui.tcss"

    BINDINGS = [
        Binding("space", "evaluate", "Evaluate"),
        Binding("e", "evaluate", "Evaluate"),
        Binding("g", "graph_png", "Graph PNG→ASCII"),
        Binding("d", "dung_ascii", "Dung - ASCII Mode "),
        Binding("s", "dung_storyboard", "Dung - Storyboard Mode"),
        Binding("n", "set_semantics_naive", "Semantics: NAIVE"),
        Binding("p", "set_semantics_priority", "Semantics: PRIORITY"),
        Binding("a", "aspic_graph", "ASPIC+ Framework"),
        Binding("c", "causal_model", "Causal Model"),
        Binding("x", "explanations", "Explanations"),
        Binding("r", "reset", "Reset"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(
        self,
        scenario_path=None,
        causal_model_path=None,
        scenarios_dir="scenarios",
        causal_dir="scenarios/causal",
    ):
        super().__init__()
        self.scenarios_dir = scenarios_dir
        self.causal_dir = causal_dir
        self.startup_notice = None
        self.controller = None
        self.current_semantics = "priority"
        self.provided_causal_model_path = None

        if scenario_path is not None:
            try:
                controller = load_controller(
                    scenario_path, causal_model_path
                )
            except Exception as exc:  # noqa: BLE001 - UI boundary
                self.startup_notice = f"Invalid scenario: {exc}"
            else:
                self.controller = controller
                self.current_semantics = controller.default_semantics
                if controller.mode == "v1.0":
                    self.startup_notice = (
                        "schema v1.0 — flujo decisión/explicaciones; "
                        "hechos de solo lectura"
                    )
                    if causal_model_path:
                        self.startup_notice += (
                            " Causal model ignored: versioned scenarios "
                            "embed their causal model."
                        )
        elif causal_model_path:
            try:
                with open(causal_model_path, encoding="utf-8") as handle:
                    data = json.load(handle)
                CausalModel.from_dict(data)
            except Exception as exc:  # noqa: BLE001 - UI boundary
                self.startup_notice = f"Invalid causal model: {exc}"
            else:
                self.provided_causal_model_path = causal_model_path

    def get_default_screen(self) -> Screen:
        if self.controller is not None:
            return MainScreen()
        return ScenarioPickerScreen(
            discover_scenarios(self.scenarios_dir),
            notice=self.startup_notice,
            scenarios_dir=self.scenarios_dir,
            causal_dir=self.causal_dir,
            causal_model_path=self.provided_causal_model_path,
        )

    def on_mount(self) -> None:
        if self.controller is not None and self.startup_notice:
            self.notify(self.startup_notice)

    # ------------------------------------------------------------------
    # Controller / state helpers
    # ------------------------------------------------------------------
    async def load_scenario(self, scenario_path, causal_model_path=None):
        """Load a scenario and reveal the main screen."""
        controller = load_controller(scenario_path, causal_model_path)
        self.controller = controller
        self.current_semantics = controller.default_semantics
        await self.push_screen(MainScreen())
        if controller.mode == "v1.0":
            self.notify(
                "schema v1.0 — flujo decisión/explicaciones; "
                "hechos de solo lectura"
            )
            if causal_model_path:
                self.notify(
                    "Causal model ignored: versioned scenarios embed "
                    "their causal model."
                )

    def _refresh_status(self) -> None:
        screen = self.screen
        if hasattr(screen, "_update_status"):
            screen._update_status()

    def _refresh_mode(self) -> None:
        screen = self.screen
        if hasattr(screen, "_update_mode"):
            screen._update_mode()

    def _set_semantics(self, semantics: str) -> None:
        self.current_semantics = semantics
        if self.controller is None:
            return
        select = self.screen.query_one("#semantics_select", Select)
        if semantics in self.controller.semantics_options():
            select.value = semantics
        self._refresh_status()

    # ----------------------------------------------------------------------
    # ACTION: Evaluate (SPACE)
    # ----------------------------------------------------------------------
    async def action_evaluate(self):
        if self.controller is None:
            self.notify("Choose a scenario first")
            return

        facts_panel = self.screen.query_one("#facts_panel", FactsPanel)
        active = facts_panel.active_facts()
        result = self.controller.evaluate(
            active, semantics=self.current_semantics
        )

        self.post_message(
            ShowEvaluation(
                accepted=result.accepted,
                rejected=result.rejected,
                args=result.arguments,
                narrative=result.narrative,
                actions=result.actions,
                graph_path=result.graph_path,
                args_description=result.args_description,
                ascii_graph=None,
                decision=result.decision,
            )
        )
        if result.decision is not None:
            self.screen.query_one("#decision_panel", DecisionPanel).show(
                result.decision
            )
        elif self.controller.mode == "v1.0":
            self.screen.query_one(
                "#decision_panel", DecisionPanel
            ).clear()
        self._refresh_status()

    # ----------------------------------------------------------------------
    # ACTION: Show ASCII of Graphviz PNG (G)
    # ----------------------------------------------------------------------
    async def action_graph_png(self):
        result = (
            self.controller.last_result
            if self.controller is not None
            else None
        )
        if result is None:
            self.notify("Evaluate first")
            return

        self.post_message(
            ShowEvaluation(
                accepted=result.accepted,
                rejected=result.rejected,
                args=result.arguments,
                narrative=result.narrative,
                actions=result.actions,
                graph_path=result.graph_path,
                args_description=result.args_description,
                ascii_graph=None,
                decision=result.decision,
            )
        )

    # ----------------------------------------------------------------------
    # ACTION: Set semantics NAIVE
    # ----------------------------------------------------------------------
    async def action_set_semantics_naive(self):
        self._set_semantics("naive")
        self.notify("Semantics set to NAIVE")
        await self.action_evaluate()

    # ----------------------------------------------------------------------
    # ACTION: Set semantics PRIORITY
    # ----------------------------------------------------------------------
    async def action_set_semantics_priority(self):
        if (
            self.controller is not None
            and self.controller.mode == "v1.0"
        ):
            self._set_semantics("preferred")
            self.notify("priority is legacy-only; using PREFERRED")
        else:
            self._set_semantics("priority")
            self.notify("Semantics set to PRIORITY")
        await self.action_evaluate()

    # ----------------------------------------------------------------------
    # ACTION: Dung ASCII graph (D)
    # ----------------------------------------------------------------------
    async def action_dung_ascii(self):
        if (
            self.controller is None
            or self.controller.mode != "legacy"
        ):
            self.notify("Dung ASCII is available for legacy scenarios only")
            return

        result = self.controller.last_result
        if result is None:
            self.notify("Evaluate first")
            return

        if not result.arguments:
            ascii_txt = "(No arguments available)"
        else:
            attacks = []
            for argument in result.arguments:
                for target in result.arguments:
                    if target.hd in self.controller.contrariness.get(
                        argument.hd, []
                    ):
                        attacks.append((argument.hd, target.hd))
            ascii_txt = ascii_graph(result.arguments, attacks)

        self.post_message(
            ShowEvaluation(
                accepted=result.accepted,
                rejected=result.rejected,
                args=result.arguments,
                narrative=result.narrative,
                actions=result.actions,
                graph_path=result.graph_path,
                args_description=result.args_description,
                ascii_graph=ascii_txt,
                decision=result.decision,
            )
        )

    # ----------------------------------------------------------------------
    # ACTION: Reset UI (R)
    # ----------------------------------------------------------------------
    async def action_reset(self):
        facts_panel = self.screen.query_one("#facts_panel", FactsPanel)

        for cb in facts_panel.checkboxes.values():
            cb.value = False

        self.screen.query_one("#argumentation_panel").update("(cleared)")
        self.screen.query_one("#actions_panel").update("(cleared)")
        self.screen.query_one("#narrative_panel").clear()
        self.screen.query_one("#graph_panel").update("[Graph will appear here]")
        self.screen.query_one("#dung_panel").clear()
        self.screen.query_one("#decision_panel", DecisionPanel).clear()
        self._refresh_status()

    async def action_dung_storyboard(self):
        if (
            self.controller is None
            or self.controller.mode != "legacy"
        ):
            self.notify(
                "Dung storyboard is available for legacy scenarios only"
            )
            return

        result = self.controller.last_result
        if result is None:
            self.notify("Evaluate first")
            return

        if not result.arguments:
            storyboard = "(No arguments available)"
        else:
            attacks = []
            for argument in result.arguments:
                for target in result.arguments:
                    if target.hd in self.controller.contrariness.get(
                        argument.hd, []
                    ):
                        attacks.append((argument.hd, target.hd))
            storyboard = build_dung_storyboard(
                args=result.arguments,
                accepted=result.accepted,
                rejected=result.rejected,
                attacks=attacks,
                priorities=self.controller.priorities,
                contrariness_desc=self.controller.contrariness_desc,
            )

        self.post_message(
            ShowEvaluation(
                accepted=result.accepted,
                rejected=result.rejected,
                args=result.arguments,
                narrative=result.narrative,
                actions=result.actions,
                graph_path=result.graph_path,
                args_description=result.args_description,
                ascii_graph=storyboard,
                decision=result.decision,
            )
        )

    # ----------------------------------------------------------------------
    # ACTION: ASPIC+ framework (A)
    # ----------------------------------------------------------------------
    async def action_aspic_graph(self):
        if self.controller is None:
            self.notify("Choose a scenario first")
            return
        try:
            facts_panel = self.screen.query_one(
                "#facts_panel", FactsPanel
            )
            active = facts_panel.active_facts()
            theory = self.controller.build_aspic_theory(active)
            semantics = self.controller.aspic_semantics(
                self.current_semantics
            )
            self.screen.query_one("#aspic_panel").show(
                theory, semantics
            )
        except Exception as exc:  # noqa: BLE001 - UI boundary
            self.notify(
                f"ASPIC+ unavailable: {exc}", severity="error"
            )

    # ----------------------------------------------------------------------
    # ACTION: Causal model (C)
    # ----------------------------------------------------------------------
    async def action_causal_model(self):
        if self.controller is None:
            self.notify("Choose a scenario first")
            return
        panel = self.screen.query_one("#causal_panel")
        model = self.controller.causal_model
        if model is None:
            self.notify(
                "No causal model loaded; pass a causal JSON path to run_tui"
            )
            panel.clear()
            return
        panel.show(model, self.controller.causal_exogenous())

    # ----------------------------------------------------------------------
    # ACTION: Explanations (X)
    # ----------------------------------------------------------------------
    async def action_explanations(self):
        if self.controller is None:
            self.notify("Choose a scenario first")
            return
        facts_panel = self.screen.query_one("#facts_panel", FactsPanel)
        active = facts_panel.active_facts()
        try:
            explanations = self.controller.build_explanations(
                active, self.current_semantics
            )
        except Exception as exc:  # noqa: BLE001 - UI boundary
            self.notify(
                f"Explanations unavailable: {exc}", severity="error"
            )
            self.screen.query_one("#explanation_panel").clear()
            return
        panel = self.screen.query_one("#explanation_panel")

        error = explanations.get("error")
        if error:
            self.notify(
                f"Explanations unavailable: {error}", severity="error"
            )
            panel.clear()
            return

        argumentative = explanations.get("argumentative")
        if argumentative is None:
            self.notify("No ASPIC+ conclusion available")
            panel.clear()
            return

        if self.controller.mode == "v1.0":
            panel.show_versioned(
                argumentative,
                explanations["causal"],
                explanations["decision"],
            )
            return

        causal = explanations.get("causal")
        if causal is None:
            panel.show_argumentative(argumentative)
            self.notify(
                "Causal model not loaded; showing argumentative "
                "explanation only"
            )
            return
        panel.show(argumentative, causal)

    # ----------------------------------------------------------------------
    # ACTION: Quit
    # ----------------------------------------------------------------------
    async def action_quit(self):
        self.exit()

    # ----------------------------------------------------------------------
    # MESSAGE ROUTING
    # ----------------------------------------------------------------------
    async def on_show_evaluation(self, message: ShowEvaluation):
        self.screen.query_one("#argumentation_panel").post_message(message)
        self.screen.query_one("#actions_panel").post_message(message)
        self.screen.query_one("#narrative_panel").post_message(message)
        self.screen.query_one("#graph_panel").post_message(message)
        self.screen.query_one("#dung_panel").post_message(message)
