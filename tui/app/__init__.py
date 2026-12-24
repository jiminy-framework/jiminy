"""Compatibility shim for the real TUI application package."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from jiminy.interfaces.tui.app import JiminyTUI

__all__ = ["JiminyTUI"]


def __getattr__(name: str):
    if name == "JiminyTUI":
        from jiminy.interfaces.tui.app import JiminyTUI

        return JiminyTUI
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
