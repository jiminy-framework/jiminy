"""Compatibility shim for the ASPIC+/causal Textual panels."""

from __future__ import annotations

from jiminy.interfaces.tui.app.aspic_causal_panels import (
    AspicGraphPanel,
    CausalModelPanel,
    ExplanationPanel,
)

__all__ = ["AspicGraphPanel", "CausalModelPanel", "ExplanationPanel"]
