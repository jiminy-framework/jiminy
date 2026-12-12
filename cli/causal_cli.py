#!/usr/bin/env python3
"""Command-line interface for the JIMINY causal reasoning subsystem.

Examples::

    python -m cli.causal_cli validate model.json
    python -m cli.causal_cli evaluate model.json --exogenous L=1 M=1
    python -m cli.causal_cli do model.json --exogenous L=1 M=1 --intervention L=0
    python -m cli.causal_cli counterfactual model.json --observation F=1 \
        --intervention L=0 --query F
    python -m cli.causal_cli causes model.json --exogenous L=1 M=1 \
        --outcome F --value 1
    python -m cli.causal_cli verify model.json explanation.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from jiminy.causal.causes import (
    causal_explanation,
    intervention_sensitivity,
    responsibility_report,
)
from jiminy.causal.model import CausalLimit, CausalModel, CausalModelError
from jiminy.causal.verification import verify_causal_explanation, verify_model


EXIT_OK = 0
EXIT_ERROR = 2
EXIT_LIMIT = 3
EXIT_VERIFICATION_FAILED = 4


def parse_assignments(items: Optional[List[str]]) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"assignment {item!r} must be name=value")
        name, raw = item.split("=", 1)
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            value = raw
        result[name] = value
    return result


def load_model(path: str) -> CausalModel:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return CausalModel.from_dict(data)


def _json(data: Any) -> None:
    print(json.dumps(data, indent=2, sort_keys=True, default=repr))


def parse_value(raw: Optional[str]) -> Any:
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="JIMINY causal reasoning CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate a causal model")
    validate.add_argument("model")

    evaluate = sub.add_parser("evaluate", help="Evaluate the model")
    evaluate.add_argument("model")
    evaluate.add_argument("--exogenous", nargs="*", default=[])

    do = sub.add_parser("do", help="Evaluate under an intervention")
    do.add_argument("model")
    do.add_argument("--exogenous", nargs="*", default=[])
    do.add_argument("--intervention", nargs="+", required=True)

    counterfactual = sub.add_parser("counterfactual", help="Counterfactual query")
    counterfactual.add_argument("model")
    counterfactual.add_argument("--observation", nargs="+", required=True)
    counterfactual.add_argument("--intervention", nargs="+", required=True)
    counterfactual.add_argument("--query", required=True)
    counterfactual.add_argument("--limit", type=int, default=1_000_000)

    causes = sub.add_parser("causes", help="Actual causes and responsibility")
    causes.add_argument("model")
    causes.add_argument("--exogenous", nargs="*", default=[])
    causes.add_argument("--outcome", required=True)
    causes.add_argument("--value")
    causes.add_argument("--max-worlds", type=int, default=200_000)

    explain = sub.add_parser("explain", help="Build a verifiable causal explanation")
    explain.add_argument("model")
    explain.add_argument("--exogenous", nargs="*", default=[])
    explain.add_argument("--outcome", required=True)
    explain.add_argument("--value")
    explain.add_argument("--max-worlds", type=int, default=200_000)

    sensitivity = sub.add_parser(
        "sensitivity", help="Single-variable intervention sensitivity"
    )
    sensitivity.add_argument("model")
    sensitivity.add_argument("--exogenous", nargs="*", default=[])
    sensitivity.add_argument("--outcome", required=True)
    sensitivity.add_argument("--variables", nargs="*")

    verify = sub.add_parser("verify", help="Verify a causal explanation")
    verify.add_argument("model")
    verify.add_argument("explanation")

    export_dot = sub.add_parser("export-dot", help="Export the causal graph as DOT")
    export_dot.add_argument("model")
    export_dot.add_argument("--output", required=True)

    export_json = sub.add_parser("export-json", help="Export the model as JSON")
    export_json.add_argument("model")
    export_json.add_argument("--output", required=True)

    return parser


def _run(args) -> int:
    model = load_model(args.model)

    if args.command == "validate":
        _json(verify_model(model))
        return EXIT_OK

    if args.command == "evaluate":
        _json(model.evaluate(exogenous=parse_assignments(args.exogenous)))
        return EXIT_OK

    if args.command == "do":
        _json(
            model.evaluate(
                exogenous=parse_assignments(args.exogenous),
                interventions=parse_assignments(args.intervention),
            )
        )
        return EXIT_OK

    if args.command == "counterfactual":
        result = model.counterfactual(
            observations=parse_assignments(args.observation),
            interventions=parse_assignments(args.intervention),
            query=args.query,
            limit=args.limit,
        )
        _json(result)
        return EXIT_OK

    if args.command == "causes":
        exogenous = parse_assignments(args.exogenous)
        report = responsibility_report(
            model,
            exogenous,
            args.outcome,
            parse_value(args.value),
            max_worlds=args.max_worlds,
        )
        _json(report)
        return EXIT_OK

    if args.command == "explain":
        exogenous = parse_assignments(args.exogenous)
        explanation = causal_explanation(
            model,
            exogenous,
            args.outcome,
            parse_value(args.value),
            max_worlds=args.max_worlds,
        )
        _json(explanation)
        return EXIT_OK

    if args.command == "sensitivity":
        exogenous = parse_assignments(args.exogenous)
        _json(
            intervention_sensitivity(
                model, exogenous, args.outcome, args.variables
            )
        )
        return EXIT_OK

    if args.command == "verify":
        explanation = json.loads(
            Path(args.explanation).read_text(encoding="utf-8")
        )
        result = verify_causal_explanation(model, explanation)
        _json(result)
        return EXIT_OK if result["verified"] else EXIT_VERIFICATION_FAILED

    if args.command == "export-dot":
        Path(args.output).write_text(model.to_dot(), encoding="utf-8")
        print(str(Path(args.output)))
        return EXIT_OK

    if args.command == "export-json":
        Path(args.output).write_text(model.to_json() + "\n", encoding="utf-8")
        print(str(Path(args.output)))
        return EXIT_OK

    return EXIT_ERROR


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (CausalLimit,) as exc:
        print(f"LIMIT ERROR: {exc}", file=sys.stderr)
        return EXIT_LIMIT
    except (CausalModelError, ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
