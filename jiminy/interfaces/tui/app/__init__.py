"""Textual TUI application package.

``JiminyTUI`` is loaded lazily so importing optional-independent submodules
such as ``scenario_loader`` does not require the optional ``textual`` extra.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from .app import JiminyTUI

__all__ = ["JiminyTUI"]


def __getattr__(name: str):
    if name == "JiminyTUI":
        from .app import JiminyTUI

        return JiminyTUI
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
