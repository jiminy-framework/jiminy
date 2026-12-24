"""Tests for the TUI launch command, pickers and scenario loading."""

from __future__ import annotations

import asyncio

import pytest

pytest.importorskip("textual")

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
            index = next(
                i
                for i, label in enumerate(labels)
                if "emergency_stop" in label
            )
            options.highlighted = index
            await pilot.press("enter")
            await pilot.pause()
            assert app.controller.mode == "v1.0"
            assert app.controller.scenario_id == "emergency_stop"
            assert list(app.screen.query(Checkbox)) == []
            assert app.screen.query_one("#decision_panel").display is True
            assert app.screen.query_one("#actions_panel").display is False

    asyncio.run(run())


def test_legacy_picker_goes_through_causal_picker():
    async def run():
        app = JiminyTUI()
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            options = app.screen.query_one(OptionList)
            labels = [str(option.prompt) for option in options.options]
            index = next(
                i for i, label in enumerate(labels) if "agrobot" in label
            )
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
            assert app.screen is app.screen_stack[-1]
            assert type(app.screen).__name__ == "MainScreen"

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


def test_provided_causal_model_without_scenario_skips_causal_picker():
    async def run():
        app = JiminyTUI(
            causal_model_path="scenarios/causal/hri_handover.json"
        )
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            assert isinstance(app.screen, ScenarioPickerScreen)
            options = app.screen.query_one(OptionList)
            labels = [str(option.prompt) for option in options.options]
            index = next(
                i for i, label in enumerate(labels) if "agrobot" in label
            )
            options.highlighted = index
            await pilot.press("enter")
            await pilot.pause()
            assert app.controller.mode == "legacy"
            assert app.controller.causal_model is not None
            assert type(app.screen).__name__ == "MainScreen"

    asyncio.run(run())


def test_invalid_provided_causal_model_notifies_and_stays_usable():
    async def run():
        app = JiminyTUI(
            causal_model_path="scenarios/causal/does_not_exist.json"
        )
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            assert app.controller is None
            assert isinstance(app.screen, ScenarioPickerScreen)
            assert "Invalid causal model" in (app.startup_notice or "")

    asyncio.run(run())


def test_provided_causal_model_ignored_for_versioned():
    async def run():
        app = JiminyTUI(
            causal_model_path="scenarios/causal/hri_handover.json"
        )
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause()
            options = app.screen.query_one(OptionList)
            labels = [str(option.prompt) for option in options.options]
            index = next(
                i
                for i, label in enumerate(labels)
                if "emergency_stop" in label
            )
            options.highlighted = index
            await pilot.press("enter")
            await pilot.pause()
            assert app.controller.mode == "v1.0"
            assert (
                app.controller.causal_model_ignored
                == "scenarios/causal/hri_handover.json"
            )

    asyncio.run(run())
