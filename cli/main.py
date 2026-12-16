"""Compatibility shim for the consolidated JIMINY CLI.

The real implementation lives in :mod:`jiminy.interfaces.cli.main`.  This
module re-exports the public names so existing imports and the ``jiminy``
console script keep working unchanged.
"""

from __future__ import annotations

from jiminy.interfaces.cli.main import (
    EXIT_BACKEND,
    EXIT_ERROR,
    EXIT_OK,
    EXIT_USAGE,
    VIEWS,
    build_parser,
    main,
)

__all__ = [
    "EXIT_BACKEND",
    "EXIT_ERROR",
    "EXIT_OK",
    "EXIT_USAGE",
    "VIEWS",
    "build_parser",
    "main",
]

if __name__ == "__main__":
    raise SystemExit(main())
