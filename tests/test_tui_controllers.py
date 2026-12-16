"""Tests for the legacy and versioned TUI controllers."""

from __future__ import annotations

import contextlib
import io


def test_prepare_scenario_matches_cli_decision():
    from jiminy.scenario import load_scenario_file
    from jiminy.scenario.preparation import prepare_scenario

    with contextlib.redirect_stdout(io.StringIO()):
        prep = prepare_scenario(
            load_scenario_file("scenarios/phase_v/emergency_stop.yaml")
        )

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
    assert "d_close_gate" in result.args_description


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
    result = controller.evaluate([], "grounded")
    assert result.decision.selected.action_id == "brake"


def test_versioned_controller_explanations_have_three_sections():
    from jiminy.interfaces.tui.app.controllers import VersionedController

    controller = VersionedController("scenarios/phase_v/emergency_stop.yaml")
    explanations = controller.build_explanations([], "grounded")
    assert explanations["argumentative"] is not None
    assert explanations["causal"] is not None
    assert explanations["decision"] is not None
    assert (
        explanations["argumentative"]["payload"]["conclusion"] == "brake"
    )


def test_legacy_explanations_report_enumeration_limit():
    from jiminy.interfaces.tui.app.controllers import LegacyController

    controller = LegacyController("scenarios/turtlebot3_obstacle.yaml")
    active = list(controller.get_possible_facts())
    explanations = controller.build_explanations(active, "priority")
    assert explanations["argumentative"] is None
    assert "limit" in explanations["error"].lower()


def test_versioned_explanations_report_enumeration_limit():
    from jiminy.interfaces.tui.app.controllers import VersionedController

    controller = VersionedController(
        "scenarios/phase_v/conflicting_stakeholders.yaml"
    )
    explanations = controller.build_explanations([], "preferred")
    assert explanations["argumentative"] is None
    assert "limit" in explanations["error"].lower()
