"""Textual panels for the ASPIC+ framework, causal model and explanations."""

from __future__ import annotations

from typing import Any, Mapping, Optional

from textual.containers import VerticalScroll
from textual.widgets import Static

from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.model import CausalModel

from .aspic_causal_render import (
    render_argumentative_explanation,
    render_aspic_framework,
    render_causal_explanation,
    render_causal_model,
    render_decision_explanation,
    render_explanation_comparison,
    render_versioned_argumentative_explanation,
    render_versioned_causal_explanation,
)


class AspicGraphPanel(VerticalScroll):
    """Scrollable panel showing the ASPIC+ framework as text."""

    def on_mount(self) -> None:
        self.content = Static("(press 'a' to show the ASPIC+ framework)")
        self.mount(self.content)

    def show(
        self, theory: ArgumentationTheory, semantics: str = "preferred"
    ) -> None:
        self.content.update(render_aspic_framework(theory, semantics))

    def clear(self) -> None:
        self.content.update("[b]ASPIC+[/b]\n\n(cleared)")


class CausalModelPanel(VerticalScroll):
    """Scrollable panel showing a causal model as text."""

    def on_mount(self) -> None:
        self.content = Static("(no causal model loaded)")
        self.mount(self.content)

    def show(
        self,
        model: CausalModel,
        exogenous: Optional[Mapping[str, Any]] = None,
    ) -> None:
        self.content.update(render_causal_model(model, exogenous))

    def clear(self) -> None:
        self.content.update("[b]CAUSAL MODEL[/b]\n\n(cleared)")


class ExplanationPanel(VerticalScroll):
    """Scrollable panel distinguishing argumentative and causal explanations."""

    def on_mount(self) -> None:
        self.content = Static("(no explanations)")
        self.mount(self.content)

    def show(
        self,
        argumentative: Mapping[str, Any],
        causal: Mapping[str, Any],
    ) -> None:
        self.content.update(
            render_explanation_comparison(argumentative, causal)
        )

    def show_argumentative(self, explanation: Mapping[str, Any]) -> None:
        self.content.update(render_argumentative_explanation(explanation))

    def show_causal(self, explanation: Mapping[str, Any]) -> None:
        self.content.update(render_causal_explanation(explanation))

    def show_versioned(
        self,
        argumentative: Mapping[str, Any],
        causal: Mapping[str, Any],
        decision: Mapping[str, Any],
    ) -> None:
        """Render the versioned argumentative + causal + decision sections."""
        text = (
            render_versioned_argumentative_explanation(argumentative)
            + "\n\n"
            + "-" * 40
            + "\n\n"
            + render_versioned_causal_explanation(causal)
            + "\n\n"
            + "-" * 40
            + "\n\n"
            + render_decision_explanation(decision)
            + "\n\n"
            + "Note: argumentative, causal and decision explanations answer "
            "different questions and are not interchangeable."
        )
        self.content.update(text)

    def clear(self) -> None:
        self.content.update("[b]EXPLANATIONS[/b]\n\n(cleared)")
