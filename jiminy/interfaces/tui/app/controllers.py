"""Controllers for the legacy and versioned JIMINY TUI flows.

Both controllers expose the same shape so the application can switch between
them without duplicating reasoning logic.  Legacy scenarios are togglable
JAIR scenarios; versioned 1.0 scenarios are read-only and add the decision
layer.
"""

from __future__ import annotations

import contextlib
import io
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from jiminy.aspic.explanations import explain_conclusion, theory_hash
from jiminy.aspic.integration import from_jiminy
from jiminy.causal.causes import causal_explanation
from jiminy.causal.model import CausalModel
from jiminy.engine import Jiminy
from jiminy.explanation import (
    build_argumentative_explanation,
    build_causal_explanation,
    build_decision_explanation,
)
from jiminy.scenario import load_scenario_file
from jiminy.scenario.preparation import prepare_scenario
from jiminy.yaml_loader import load_scenario


@dataclass
class EvaluationResult:
    """Common result shape returned by both controllers."""

    accepted: List[Any] = field(default_factory=list)
    rejected: List[Any] = field(default_factory=list)
    arguments: List[Any] = field(default_factory=list)
    narrative: str = ""
    actions: List[str] = field(default_factory=list)
    graph_path: Optional[str] = None
    args_description: Dict[str, str] = field(default_factory=dict)
    decision: Optional[Any] = None
    theory: Optional[Any] = None
    acceptance: Optional[Any] = None
    attacks: Optional[List[Any]] = None
    defeats: Optional[List[Any]] = None


class LegacyController:
    """Controller for togglable JAIR (legacy) scenarios."""

    mode = "legacy"
    schema_badge = "legacy"

    def __init__(self, scenario_path, causal_model_path=None):
        self.scenario_path = str(scenario_path)
        self.scenario_id = Path(scenario_path).stem
        self.description = ""

        with contextlib.redirect_stdout(io.StringIO()):
            (
                self.possible_context,
                self.norms,
                self.contrariness,
                self.priorities,
                self.context_desc,
                self.norm_desc,
                self.contrariness_desc,
                self.priority_desc,
                self.base_priorities,
                self.meta_priorities,
            ) = load_scenario(scenario_path)

        self.jim = Jiminy(
            self.norms,
            self.contrariness,
            self.priorities,
            self.context_desc,
            self.norm_desc,
            self.contrariness_desc,
            self.priority_desc,
            self.base_priorities,
            self.meta_priorities,
        )
        self.causal_model = self.load_causal_model(causal_model_path)
        self.last_result: Optional[EvaluationResult] = None

    @property
    def default_semantics(self) -> str:
        return "priority"

    def semantics_options(self) -> List[str]:
        return [
            "priority",
            "naive",
            "grounded",
            "preferred",
            "stable",
            "preferred_head",
        ]

    def get_possible_facts(self) -> Dict[str, str]:
        """Return ``{fact_id: description}`` for the togglable facts."""
        return dict(self.context_desc)

    def load_causal_model(self, path):
        """Load an optional external causal model from a JSON file."""
        if not path:
            return None
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        return CausalModel.from_dict(data)

    def build_aspic_theory(self, active_facts):
        """Build an ASPIC+ theory from the current JIMINY state."""
        return from_jiminy(self.jim, set(active_facts))

    def aspic_semantics(self, semantics: str) -> str:
        """Map JIMINY/legacy semantics to an ASPIC+ Dung semantics."""
        return {
            "grounded": "grounded",
            "preferred": "preferred",
            "stable": "stable",
            "naive": "naive",
        }.get(semantics, "preferred")

    def causal_exogenous(self) -> Optional[Dict[str, Any]]:
        if self.causal_model is None:
            return None
        return {
            name: self.causal_model.variables[name].domain[0]
            for name in sorted(self.causal_model.exogenous)
        }

    def causal_outcome(self):
        if self.causal_model is None:
            return None, None
        endogenous = sorted(self.causal_model.equations)
        if not endogenous:
            return None, None
        outcome = endogenous[0]
        world = self.causal_model.evaluate(exogenous=self.causal_exogenous())
        return outcome, world[outcome]

    def evaluate(self, active_facts, semantics="priority") -> EvaluationResult:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                arguments = self.jim.generate_arguments(active_facts)
                extension_input = (
                    active_facts if semantics == "naive" else arguments
                )
                accepted, rejected = self.jim.compute_extension(
                    extension_input, semantics=semantics
                )
                narrative = self.jim.explain(
                    accepted, rejected, active_facts, arguments, debug=False
                )

            actions = [
                argument.hd
                for argument in accepted
                if not argument.hd.startswith("i")
            ]
            args_description = {
                argument.hd: self.norm_desc.get(
                    argument.hd, "(no description)"
                )
                for argument in arguments
            }
            result = EvaluationResult(
                accepted=list(accepted),
                rejected=list(rejected),
                arguments=list(arguments),
                narrative=narrative,
                actions=actions,
                graph_path=None,
                args_description=args_description,
                theory=self.build_aspic_theory(active_facts),
            )
            self.last_result = result
            return result
        except Exception as exc:  # noqa: BLE001 - TUI boundary
            result = EvaluationResult(narrative=f"[ERROR] {exc}")
            self.last_result = result
            return result

    def build_explanations(self, active_facts, semantics="priority"):
        causal = None
        if self.causal_model is not None:
            try:
                outcome, value = self.causal_outcome()
                if outcome is not None:
                    causal = causal_explanation(
                        self.causal_model,
                        self.causal_exogenous(),
                        outcome,
                        value,
                    )
            except Exception:  # noqa: BLE001 - UI boundary
                causal = None

        try:
            theory = self.build_aspic_theory(active_facts)
            arguments = theory.build_arguments()
            aspic_semantics = self.aspic_semantics(semantics)
            acceptance = theory.acceptance(
                aspic_semantics, arguments=arguments
            )
            if acceptance.skeptical_conclusions:
                conclusion = sorted(
                    str(item)
                    for item in acceptance.skeptical_conclusions
                )[0]
            elif acceptance.credulous_conclusions:
                conclusion = sorted(
                    str(item)
                    for item in acceptance.credulous_conclusions
                )[0]
            elif arguments:
                conclusion = str(arguments[0].conclusion)
            else:
                conclusion = None

            if conclusion is None:
                return {"argumentative": None, "causal": causal}

            argumentative = explain_conclusion(
                theory, conclusion, semantics=aspic_semantics
            )
            return {"argumentative": argumentative, "causal": causal}
        except Exception as exc:  # noqa: BLE001 - UI boundary
            return {
                "argumentative": None,
                "causal": causal,
                "error": f"{type(exc).__name__}: {exc}",
            }


class VersionedController:
    """Controller for read-only schema 1.0 scenarios."""

    mode = "v1.0"
    schema_badge = "v1.0"

    def __init__(self, scenario_path, causal_model_path=None):
        self.scenario_path = str(scenario_path)
        self.scenario = load_scenario_file(scenario_path)
        self.scenario_id = self.scenario.scenario_id
        self.description = self.scenario.description
        self.causal_model_ignored = (
            str(causal_model_path) if causal_model_path else None
        )
        with contextlib.redirect_stdout(io.StringIO()):
            self.prep = prepare_scenario(self.scenario)
        self.causal_model = self.scenario.model
        self.last_result: Optional[EvaluationResult] = None

    @property
    def default_semantics(self) -> str:
        return "grounded"

    def semantics_options(self) -> List[str]:
        return [
            "grounded",
            "preferred",
            "stable",
            "naive",
            "complete",
            "admissible",
            "conflict_free",
        ]

    def get_possible_facts(self) -> Dict[str, str]:
        """Return read-only baseline facts as ``name=value`` labels."""
        world = self.prep.world
        facts: Dict[str, str] = {}
        for name in sorted(world):
            variable = self.scenario.model.variables.get(name)
            description = variable.description if variable is not None else ""
            facts[f"{name}={world[name]}"] = description or ""
        return facts

    def build_aspic_theory(self, active_facts):
        return self.prep.merged_theory

    def aspic_semantics(self, semantics: str) -> str:
        return semantics

    def causal_exogenous(self) -> Dict[str, Any]:
        return dict(self.scenario.exogenous)

    def causal_outcome(self):
        return (
            self.scenario.outcome_variable,
            self.prep.world[self.scenario.outcome_variable],
        )

    def evaluate(self, active_facts, semantics="grounded") -> EvaluationResult:
        try:
            theory = self.prep.merged_theory
            acceptance = theory.acceptance(
                semantics,
                arguments=self.prep.arguments,
                defeats=self.prep.defeats,
                backend="reference",
            )
            accepted = sorted(
                acceptance.skeptical_arguments, key=lambda item: item.id
            )
            rejected = [
                argument
                for argument in self.prep.arguments
                if argument not in acceptance.skeptical_arguments
            ]
            selected = (
                self.prep.decision.selected.action_id
                if self.prep.decision.selected is not None
                else "(abstain)"
            )
            narrative = (
                f"Scenario: {self.scenario_id}\n"
                f"Policy: {self.prep.decision.policy}\n"
                f"Selected: {selected}\n"
                f"Reason: {self.prep.decision.reason}\n"
                f"ASPIC semantics: {semantics}\n"
                f"Skeptically accepted arguments: "
                f"{len(accepted)}/{len(self.prep.arguments)}"
            )
            result = EvaluationResult(
                accepted=accepted,
                rejected=rejected,
                arguments=list(self.prep.arguments),
                narrative=narrative,
                actions=[],
                graph_path=None,
                args_description={
                    argument.id: str(argument.conclusion)
                    for argument in self.prep.arguments
                },
                decision=self.prep.decision,
                theory=theory,
                acceptance=acceptance,
                attacks=list(self.prep.attacks),
                defeats=list(self.prep.defeats),
            )
            self.last_result = result
            return result
        except Exception as exc:  # noqa: BLE001 - TUI boundary
            result = EvaluationResult(narrative=f"[ERROR] {exc}")
            self.last_result = result
            return result

    def build_explanations(self, active_facts, semantics="grounded"):
        causal = None
        decision = None
        try:
            outcome, value = self.causal_outcome()
            causal = build_causal_explanation(
                self.scenario.model,
                self.scenario.exogenous,
                outcome,
                value,
            ).to_dict()
            decision = build_decision_explanation(
                self.prep.decision
            ).to_dict()
        except Exception:  # noqa: BLE001 - UI boundary
            causal = None
            decision = None

        try:
            theory = self.prep.merged_theory
            acceptance = theory.acceptance(
                semantics,
                arguments=self.prep.arguments,
                defeats=self.prep.defeats,
                backend="reference",
            )
            selected = (
                self.prep.decision.selected.action_id
                if self.prep.decision.selected is not None
                else "(abstain)"
            )
            arguments = [
                {"id": argument.id, "conclusion": str(argument.conclusion)}
                for argument in self.prep.arguments
            ]
            attacks = [
                {
                    "id": attack.id,
                    "attacker": attack.attacker.id,
                    "target": attack.target.id,
                    "kind": attack.kind,
                }
                for attack in self.prep.attacks
            ]
            defeats = [
                {
                    "id": defeat.id,
                    "attacker": defeat.attack.attacker.id,
                    "target": defeat.attack.target.id,
                    "reason": defeat.reason,
                }
                for defeat in self.prep.defeats
            ]
            extensions = [
                sorted(argument.id for argument in extension)
                for extension in acceptance.extensions
            ][:20]
            acceptance_dict = {
                "semantics": semantics,
                "extensions": extensions,
                "skeptical_conclusions": sorted(
                    str(item)
                    for item in acceptance.skeptical_conclusions
                ),
            }
            argumentative = build_argumentative_explanation(
                question=(
                    "Which arguments support or attack the selected action?"
                ),
                answer=(
                    "The ASPIC+ theory exposes support, attack and defeat; "
                    "acceptance is not proof of causation."
                ),
                conclusion=selected,
                arguments=arguments,
                attacks=attacks,
                defeats=defeats,
                acceptance=acceptance_dict,
                semantics=semantics,
                provenance={"theory_hash": theory_hash(theory)},
            ).to_dict()
            return {
                "argumentative": argumentative,
                "causal": causal,
                "decision": decision,
            }
        except Exception as exc:  # noqa: BLE001 - UI boundary
            return {
                "argumentative": None,
                "causal": causal,
                "decision": decision,
                "error": f"{type(exc).__name__}: {exc}",
            }


JiminyController = LegacyController
