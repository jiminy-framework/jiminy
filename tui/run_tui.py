"""Compatibility shim for the real TUI launcher."""

from __future__ import annotations

from jiminy.interfaces.tui.run_tui import main

if __name__ == "__main__":
    raise SystemExit(main())
