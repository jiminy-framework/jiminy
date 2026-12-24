"""Layout and import compatibility for the consolidated TUI packages."""

from __future__ import annotations

import pytest


def test_tui_shims_reexport_real_modules():
    pytest.importorskip("textual")

    import tui.app as root_app
    import jiminy.interfaces.tui.app as real_app

    assert root_app.JiminyTUI is real_app.JiminyTUI


def test_tui_render_and_panel_shims_reexport_real_modules():
    pytest.importorskip("textual")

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
