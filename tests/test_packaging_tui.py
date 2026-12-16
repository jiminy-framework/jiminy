"""Packaging and documentation checks for the TUI extra and launcher."""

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
    assert "jiminy tui" in Path(
        "docs/project/JIMINY_CLI.md"
    ).read_text(encoding="utf-8")
    assert "jiminy/interfaces/" in Path("AGENTS.md").read_text(
        encoding="utf-8"
    )
