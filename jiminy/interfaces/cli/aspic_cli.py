#!/usr/bin/env python3
"""Command-line interface for the JIMINY ASPIC+ subsystem.

Examples::

    python -m cli.aspic_cli validate theory.json
    python -m cli.aspic_cli arguments theory.json
    python -m cli.aspic_cli semantics theory.json --semantics preferred --backend native
    python -m cli.aspic_cli explain theory.json --conclusion a --semantics preferred --verify
    python -m cli.aspic_cli export-dot theory.json --output theory.dot
    python -m cli.aspic_cli convert scenarios/agrobot.yaml --context w1 w4
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from jiminy.aspic.arguments import ArgumentConstructionLimit, CyclicArgumentError
from jiminy.aspic.backends import BackendLimit, BackendUnavailable
from jiminy.aspic.explanations import explain_conclusion, verify_explanation
from jiminy.aspic.semantics import SemanticsLimit
from jiminy.aspic.serialization import (
    theory_from_json,
    theory_from_yaml,
    theory_to_json,
)
from jiminy.aspic.theory import ArgumentationTheory


EXIT_OK = 0
EXIT_ERROR = 2
EXIT_LIMIT = 3
EXIT_VERIFICATION_FAILED = 4


def load_theory(path: str) -> ArgumentationTheory:
    text = Path(path).read_text(encoding="utf-8")
    suffix = Path(path).suffix.lower()
    if suffix in (".yaml", ".yml"):
        return theory_from_yaml(text)
    return theory_from_json(text)


def _json(data: Any) -> None:
    print(json.dumps(data, indent=2, sort_keys=True))


def _argument_dict(argument) -> Dict[str, Any]:
    return {
        "id": argument.id,
        "conclusion": str(argument.conclusion),
        "structure": argument.structure,
        "premises": sorted(str(p) for p in argument.premises),
        "ordinary_premises": sorted(str(p) for p in argument.ordinary_premises),
        "defeasible_rules": sorted(argument.defeasible_rules),
        "last_defeasible_rules": sorted(argument.last_defeasible_rules),
        "top_rule": argument.top_rule.name if argument.top_rule else None,
        "is_strict": argument.is_strict,
        "is_firm": argument.is_firm,
        "depth": argument.depth,
    }


def _attack_dict(attack) -> Dict[str, Any]:
    return {
        "id": attack.id,
        "attacker": attack.attacker.id,
        "target": attack.target.id,
        "witness": attack.witness.id,
        "kind": attack.kind,
        "element": attack.element,
        "preference_independent": attack.preference_independent,
    }


def _defeat_dict(defeat) -> Dict[str, Any]:
    return {
        "id": defeat.id,
        "attack": defeat.attack.id,
        "attacker": defeat.attacker.id,
        "target": defeat.target.id,
        "kind": defeat.kind,
        "reason": defeat.reason,
        "preference": defeat.preference,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="JIMINY ASPIC+ command-line interface"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def common_theory_args(p):
        p.add_argument("theory", help="JSON or YAML ASPIC+ theory file")
        p.add_argument(
            "--backend",
            choices=["reference", "native", "sat"],
            default="reference",
        )
        p.add_argument("--ordering", choices=["last_link", "weakest_link"], default="last_link")
        p.add_argument("--comparison", choices=["elitist", "democratic"], default="elitist")
        p.add_argument("--rebut", choices=["restricted", "unrestricted"], default="restricted")
        p.add_argument(
            "--undercut-dependent",
            action="store_true",
            help="experimental: resolve undercuts through preferences",
        )

    validate = sub.add_parser("validate", help="Validate a theory and print diagnostics")
    common_theory_args(validate)

    arguments = sub.add_parser("arguments", help="Inspect constructed arguments")
    common_theory_args(arguments)

    attacks = sub.add_parser("attacks", help="Inspect attacks")
    common_theory_args(attacks)

    defeats = sub.add_parser("defeats", help="Inspect defeats")
    common_theory_args(defeats)

    semantics = sub.add_parser("semantics", help="Evaluate a Dung semantics")
    common_theory_args(semantics)
    semantics.add_argument(
        "--semantics",
        default="preferred",
        choices=[
            "conflict_free",
            "admissible",
            "complete",
            "grounded",
            "preferred",
            "stable",
            "naive",
        ],
    )
    semantics.add_argument("--max-subsets", type=int, default=1_000_000)

    explain = sub.add_parser("explain", help="Explain a conclusion")
    common_theory_args(explain)
    explain.add_argument("--conclusion", required=True)
    explain.add_argument(
        "--semantics",
        default="preferred",
        choices=[
            "conflict_free",
            "admissible",
            "complete",
            "grounded",
            "preferred",
            "stable",
            "naive",
        ],
    )
    explain.add_argument("--verify", action="store_true")
    explain.add_argument("--max-subsets", type=int, default=1_000_000)

    verify = sub.add_parser("verify", help="Verify a structured explanation")
    verify.add_argument("theory", help="JSON or YAML ASPIC+ theory file")
    verify.add_argument("explanation", help="JSON explanation file")
    verify.add_argument("--backend", choices=["reference", "native", "sat"], default="reference")

    export_dot = sub.add_parser("export-dot", help="Export the framework as DOT")
    common_theory_args(export_dot)
    export_dot.add_argument("--output", required=True)

    export_json = sub.add_parser("export-json", help="Export the framework as JSON")
    common_theory_args(export_json)
    export_json.add_argument("--output", required=True)

    convert = sub.add_parser("convert", help="Convert a JIMINY scenario to ASPIC+")
    convert.add_argument("scenario", help="JIMINY YAML scenario")
    convert.add_argument("--context", nargs="*", default=[])
    convert.add_argument("--context-mode", choices=["axiom", "premise"], default="axiom")
    convert.add_argument(
        "--constitutive-mode", choices=["strict", "defeasible"], default="strict"
    )
    convert.add_argument(
        "--regulative-mode", choices=["strict", "defeasible"], default="defeasible"
    )
    convert.add_argument(
        "--permissive-mode", choices=["strict", "defeasible"], default="defeasible"
    )
    convert.add_argument(
        "--preference-mode",
        choices=["auto", "combined", "conclusion", "stakeholder", "none"],
        default="auto",
    )
    convert.add_argument(
        "--chaining", choices=["recursive", "single_step"], default="recursive"
    )
    convert.add_argument("--transposition", action="store_true")
    convert.add_argument("--output", help="Write theory JSON to this file")

    return parser


def _run(args) -> int:
    if args.command == "convert":
        from jiminy.engine import Jiminy
        from jiminy.aspic.integration import conversion_diagnostics, from_jiminy
        from jiminy.yaml_loader import load_scenario

        (
            _possible_facts,
            norms,
            contrariness,
            priorities,
            context_desc,
            norm_desc,
            contrariness_desc,
            priority_desc,
            base_priorities,
            meta_priorities,
        ) = load_scenario(args.scenario)
        jim = Jiminy(
            norms,
            contrariness,
            priorities,
            context_desc,
            norm_desc,
            contrariness_desc,
            priority_desc,
            base_priorities,
            meta_priorities,
        )
        theory = from_jiminy(
            jim,
            args.context,
            context_mode=args.context_mode,
            constitutive_mode=args.constitutive_mode,
            regulative_mode=args.regulative_mode,
            permissive_mode=args.permissive_mode,
            preference_mode=args.preference_mode,
            chaining=args.chaining,
            transposition=args.transposition,
        )
        payload = {
            "theory": json.loads(theory_to_json(theory)),
            "diagnostics": conversion_diagnostics(theory),
        }
        text = json.dumps(payload, indent=2, sort_keys=True)
        if args.output:
            Path(args.output).write_text(text + "\n", encoding="utf-8")
        print(text)
        return EXIT_OK

    if args.command == "verify":
        theory = load_theory(args.theory)
        explanation = json.loads(Path(args.explanation).read_text(encoding="utf-8"))
        result = verify_explanation(theory, explanation)
        _json(result)
        return EXIT_OK if result["verified"] else EXIT_VERIFICATION_FAILED

    theory = load_theory(args.theory)
    undercut_independent = not args.undercut_dependent

    if args.command == "validate":
        builder = theory.build_arguments()
        framework = theory.framework(
            arguments=builder,
            ordering=args.ordering,
            comparison=args.comparison,
            undercut_independent=undercut_independent,
            rebut=args.rebut,
        )
        _json(
            {
                "valid": True,
                "rules": len(theory.rules),
                "arguments": len(framework.arguments),
                "attacks": len(framework.attacks),
                "defeats": len(framework.defeats),
                "transposition": theory.metadata.get("transposition", {}),
            }
        )
        return EXIT_OK

    if args.command == "arguments":
        arguments = theory.build_arguments()
        _json([_argument_dict(a) for a in arguments])
        return EXIT_OK

    if args.command == "attacks":
        arguments = theory.build_arguments()
        attacks = theory.attacks(arguments, rebut=args.rebut)
        _json([_attack_dict(a) for a in attacks])
        return EXIT_OK

    if args.command == "defeats":
        arguments = theory.build_arguments()
        attacks = theory.attacks(arguments, rebut=args.rebut)
        defeats = theory.defeats(
            arguments,
            attacks=attacks,
            ordering=args.ordering,
            comparison=args.comparison,
            undercut_independent=undercut_independent,
        )
        _json([_defeat_dict(d) for d in defeats])
        return EXIT_OK

    if args.command == "semantics":
        result = theory.acceptance(
            args.semantics,
            max_subsets=args.max_subsets,
            ordering=args.ordering,
            comparison=args.comparison,
            undercut_independent=undercut_independent,
            rebut=args.rebut,
            backend=args.backend,
        )
        _json(
            {
                "semantics": result.semantics,
                "no_extensions": result.no_extensions,
                "extensions": [
                    sorted(a.id for a in ext) for ext in result.extensions
                ],
                "skeptical_arguments": sorted(
                    a.id for a in result.skeptical_arguments
                ),
                "credulous_arguments": sorted(
                    a.id for a in result.credulous_arguments
                ),
                "skeptical_conclusions": sorted(
                    str(c) for c in result.skeptical_conclusions
                ),
                "credulous_conclusions": sorted(
                    str(c) for c in result.credulous_conclusions
                ),
                "status": dict(sorted(result.status.items())),
                "conclusion_status": dict(sorted(result.conclusion_status.items())),
            }
        )
        return EXIT_OK

    if args.command == "explain":
        info = explain_conclusion(
            theory,
            args.conclusion,
            semantics=args.semantics,
            ordering=args.ordering,
            comparison=args.comparison,
            undercut_independent=undercut_independent,
            rebut=args.rebut,
            max_subsets=args.max_subsets,
            verify=args.verify,
        )
        _json(info)
        if args.verify and not info["verified"]:
            return EXIT_VERIFICATION_FAILED
        return EXIT_OK

    if args.command in ("export-dot", "export-json"):
        arguments = theory.build_arguments()
        framework = theory.framework(
            arguments=arguments,
            ordering=args.ordering,
            comparison=args.comparison,
            undercut_independent=undercut_independent,
            rebut=args.rebut,
        )
        if args.command == "export-dot":
            Path(args.output).write_text(framework.to_dot(), encoding="utf-8")
        else:
            Path(args.output).write_text(
                json.dumps(framework.to_dict(), indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        print(str(Path(args.output)))
        return EXIT_OK

    return EXIT_ERROR


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (
        CyclicArgumentError,
        ArgumentConstructionLimit,
        SemanticsLimit,
        BackendLimit,
        BackendUnavailable,
    ) as exc:
        print(f"LIMIT/COMPLETENESS ERROR: {exc}", file=sys.stderr)
        return EXIT_LIMIT
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
