"""Tests for the versioned schema 1.0 TUI flow."""

from __future__ import annotations

import asyncio

import pytest

pytest.importorskip("textual")

from jiminy.interfaces.tui.app import JiminyTUI


def _panel_text(app, selector):
    panel = app.query_one(selector)
    content = getattr(panel, "content", None)
    if hasattr(content, "content"):
        return str(content.content)
    return str(content)


def test_versioned_flow_reaches_decision_and_all_explanations():
    async def run():
        app = JiminyTUI(
            scenario_path="scenarios/phase_v/emergency_stop.yaml"
        )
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
            assert "ASPIC+ ARGUMENTATION FRAMEWORK" in _panel_text(
                app, "#aspic_panel"
            )
            await pilot.press("c")
            await pilot.pause()
            assert "CAUSAL MODEL" in _panel_text(app, "#causal_panel")
            await pilot.press("x")
            await pilot.pause()
            explanation_text = _panel_text(app, "#explanation_panel")
            assert "ARGUMENTATIVE EXPLANATION" in explanation_text
            assert "CAUSAL EXPLANATION" in explanation_text
            assert "DECISION EXPLANATION" in explanation_text
            assert "not interchangeable" in explanation_text.lower()

    asyncio.run(run())


def test_versioned_non_grounded_enumeration_limit_is_reported():
    async def run():
        app = JiminyTUI(
            scenario_path=(
                "scenarios/phase_v/conflicting_stakeholders.yaml"
            )
        )
        async with app.run_test(size=(140, 60)) as pilot:
            await pilot.pause()
            app.query_one("#semantics_select").value = "preferred"
            await pilot.pause()
            await pilot.press("e")
            await pilot.pause()
            narrative = _panel_text(app, "#narrative_panel")
            assert "ERROR" in narrative or "limit" in narrative.lower()
            decision = _panel_text(app, "#decision_panel")
            assert "(cleared)" in decision or "no decision" in decision.lower()
            await pilot.press("x")
            await pilot.pause()
            assert "EXPLANATIONS" in _panel_text(
                app, "#explanation_panel"
            )

    asyncio.run(run())
