"""Compatibility shim for the pure ASPIC+/causal text renderers."""

from __future__ import annotations

from jiminy.interfaces.tui.app.aspic_causal_render import (
    render_argumentative_explanation,
    render_aspic_framework,
    render_causal_explanation,
    render_causal_model,
    render_decision_explanation,
    render_explanation_comparison,
    render_versioned_argumentative_explanation,
    render_versioned_causal_explanation,
)

__all__ = [
    "render_argumentative_explanation",
    "render_aspic_framework",
    "render_causal_explanation",
    "render_causal_model",
    "render_decision_explanation",
    "render_explanation_comparison",
    "render_versioned_argumentative_explanation",
    "render_versioned_causal_explanation",
]
