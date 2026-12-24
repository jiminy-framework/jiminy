"""Tests for the legacy TUI flow without optional backends."""

from __future__ import annotations

import asyncio
import sys

import pytest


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
    pytest.importorskip("textual")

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
            assert "ACCEPTED" in str(
                app.query_one("#argumentation_panel").content
            )

    asyncio.run(run())


def _panel_text(app, selector):
    panel = app.query_one(selector)
    content = getattr(panel, "content", None)
    if hasattr(content, "content"):
        return str(content.content)
    return str(content)


def test_legacy_aspic_and_explanations_survive_enumeration_limit():
    pytest.importorskip("textual")

    from jiminy.interfaces.tui.app import JiminyTUI

    async def run():
        app = JiminyTUI(
            scenario_path="scenarios/turtlebot3_obstacle.yaml"
        )
        async with app.run_test(size=(140, 60)) as pilot:
            await pilot.pause()
            facts = app.query_one("#facts_panel")
            for checkbox in facts.checkboxes.values():
                checkbox.value = True
            await pilot.press("a")
            await pilot.pause()
            text = _panel_text(app, "#aspic_panel")
            assert "ASPIC+ ARGUMENTATION FRAMEWORK" in text
            assert "unavailable" in text.lower() or "limit" in text.lower()
            await pilot.press("x")
            await pilot.pause()
            assert "EXPLANATIONS" in _panel_text(
                app, "#explanation_panel"
            )

    asyncio.run(run())
