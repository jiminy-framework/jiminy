#!/usr/bin/env python3
"""Launcher for the JIMINY Textual user interface.

The TUI is imported lazily so this module stays import-safe when ``textual``
is not installed.  Both the new flags and the historical positional form
``scenario [causal_model]`` are accepted.
"""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_BACKEND = 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jiminy-tui",
        description="Interactive JIMINY terminal user interface",
    )
    parser.add_argument(
        "scenario_pos",
        nargs="?",
        metavar="scenario",
        help="scenario file (historical positional form)",
    )
    parser.add_argument(
        "causal_model_pos",
        nargs="?",
        metavar="causal_model",
        help="optional causal model JSON (historical positional form)",
    )
    parser.add_argument(
        "--scenario",
        dest="scenario_opt",
        help="scenario file (legacy YAML or versioned schema 1.0)",
    )
    parser.add_argument(
        "--causal-model",
        dest="causal_model_opt",
        help="optional causal model JSON for legacy scenarios",
    )
    parser.add_argument(
        "--scenarios-dir",
        default="scenarios",
        help="directory searched by the scenario picker",
    )
    parser.add_argument(
        "--causal-dir",
        default="scenarios/causal",
        help="directory searched by the causal-model picker",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else EXIT_USAGE

    scenario = args.scenario_opt or args.scenario_pos
    causal_model = args.causal_model_opt or args.causal_model_pos

    try:
        from .app import JiminyTUI
    except ImportError:
        print(
            'error: the TUI requires textual; install with: '
            'pip install "jiminy-engine[tui]"',
            file=sys.stderr,
        )
        return EXIT_BACKEND

    app = JiminyTUI(
        scenario_path=scenario,
        causal_model_path=causal_model,
        scenarios_dir=args.scenarios_dir,
        causal_dir=args.causal_dir,
    )
    app.run()
    return app.return_code if app.return_code is not None else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
