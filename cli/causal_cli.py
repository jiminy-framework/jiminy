"""Compatibility shim for the JIMINY causal CLI.

The real implementation lives in :mod:`jiminy.interfaces.cli.causal_cli`.
"""

from __future__ import annotations

from jiminy.interfaces.cli.causal_cli import (
    EXIT_ERROR,
    EXIT_LIMIT,
    EXIT_OK,
    EXIT_VERIFICATION_FAILED,
    build_parser,
    load_model,
    main,
)

__all__ = [
    "EXIT_ERROR",
    "EXIT_LIMIT",
    "EXIT_OK",
    "EXIT_VERIFICATION_FAILED",
    "build_parser",
    "load_model",
    "main",
]

if __name__ == "__main__":
    raise SystemExit(main())
