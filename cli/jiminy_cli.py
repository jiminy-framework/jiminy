"""Compatibility shim for the legacy JIMINY scenario CLI.

The real implementation lives in :mod:`jiminy.interfaces.cli.jiminy_cli`.
Importing this module does no work and does not require Graphviz.
"""

from __future__ import annotations

from jiminy.interfaces.cli.jiminy_cli import main

__all__ = ["main"]

if __name__ == "__main__":
    raise SystemExit(main())
