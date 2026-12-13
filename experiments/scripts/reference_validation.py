#!/usr/bin/env python3
"""Independent reference-case validation for the Phase VI experiments.

Ground truth is produced by implementations written directly from the
definitions (``tests/reference_semantics.py`` and
``tests/reference_causation.py``), never by the production reasoning engines.
Where independent ground truth is unavailable, the result is classified as
consistency-based rather than reference-based.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

import reference_causation  # noqa: E402
import reference_semantics  # noqa: E402

from jiminy.aspic import semantics as production_semantics  # noqa: E402
from jiminy.causal.causes import actual_causes  # noqa: E402
from jiminy.causal.model import (  # noqa: E402
    CausalModel,
    StructuralEquation,
    Variable,
)
from jiminy.scenario import load_scenario_file  # noqa: E402
from jiminy.scenario.runner import compare_to_expected, run_scenario_object  # noqa: E402


class _Argument:
    def __init__(self, identifier: str) -> None:
        self.id = identifier


class _Defeat:
    def __init__(self, attacker: _Argument, target: _Argument) -> None:
        self.attacker = attacker
        self.target = target


def _semantics_agreement(max_nodes: int = 3) -> Dict[str, Any]:
    semantics = (
        "conflict_free",
        "naive",
        "admissible",
        "complete",
        "grounded",
        "preferred",
        "stable",
    )
    nodes = [chr(ord("a") + index) for index in range(max_nodes)]
    arguments = {name: _Argument(name) for name in nodes}
    cases = 0
    agreements = 0
    mismatches: List[Dict[str, Any]] = []
    for edges in reference_semantics.all_directed_graphs(nodes):
        defeats = [
            _Defeat(arguments[source], arguments[target])
            for source, target in sorted(edges)
        ]
        for sem in semantics:
            cases += 1
            reference = reference_semantics.reference_extensions(
                sem, nodes, edges
            )
            reference_ids = sorted(
                sorted(extension) for extension in reference
            )
            production = production_semantics.extensions(
                sem, list(arguments.values()), defeats
            )
            production_ids = sorted(
                sorted(argument.id for argument in extension)
                for extension in production
            )
            if production_ids == reference_ids:
                agreements += 1
            elif len(mismatches) < 20:
                mismatches.append(
                    {
                        "semantics": sem,
                        "edges": sorted(edges),
                        "production": production_ids,
                        "reference": reference_ids,
                    }
                )
    return {
        "kind": "independent_reference",
        "nodes": max_nodes,
        "cases": cases,
        "agreements": agreements,
        "agreement_rate": agreements / cases if cases else None,
        "mismatches": mismatches,
    }


def _causal_models() -> List[Tuple[str, CausalModel, Dict[str, Any]]]:
    collision = CausalModel(
        [
            Variable("brake", (0, 1), exogenous=False),
            Variable("danger", (0, 1), exogenous=False),
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("sensor_ok", (0, 1), exogenous=True),
            Variable("collision", (0, 1), exogenous=False),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation(
                "danger", ("obstacle", "sensor_ok"), expression="obstacle and sensor_ok"
            ),
            StructuralEquation(
                "collision", ("danger", "brake"), expression="danger and (1 - brake)"
            ),
        ],
        name="collision",
    )
    multiple = CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1), exogenous=False),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L or M")],
        name="multiple_causes",
    )
    chain = CausalModel(
        [
            Variable("X", (0, 1), exogenous=True),
            Variable("Y", (0, 1), exogenous=False),
            Variable("Z", (0, 1), exogenous=False),
        ],
        [
            StructuralEquation("Y", ("X",), expression="X"),
            StructuralEquation("Z", ("Y",), expression="Y"),
        ],
        name="chain",
    )
    return [
        ("collision", collision, {"obstacle": 1, "sensor_ok": 1}),
        ("collision_sensor_failure", collision, {"obstacle": 1, "sensor_ok": 0}),
        ("multiple_causes", multiple, {"L": 1, "M": 1}),
        ("multiple_causes_one", multiple, {"L": 1, "M": 0}),
        ("chain", chain, {"X": 1}),
        ("chain_off", chain, {"X": 0}),
    ]


def _causal_agreement() -> Dict[str, Any]:
    records = []
    for name, model, exogenous in _causal_models():
        actual = model.evaluate(exogenous=exogenous)
        outcome = "collision" if "collision" in model.variables else (
            "F" if "F" in model.variables else "Z"
        )
        for variant, reference_function in (
            ("original", reference_causation.reference_actual_causes),
            ("updated", reference_causation.reference_updated_causes),
        ):
            reference = reference_function(
                model, exogenous, outcome, actual[outcome]
            )
            production = actual_causes(
                model, exogenous, outcome, actual[outcome], variant=variant
            )
            reference_keys = sorted(
                (tuple(cause["variables"]), tuple(cause["values"]))
                for cause in reference
            )
            production_keys = sorted(
                (tuple(cause.variables), tuple(cause.values))
                for cause in production.causes
            )
            records.append(
                {
                    "model": name,
                    "outcome_variable": outcome,
                    "outcome_value": actual[outcome],
                    "exogenous": dict(exogenous),
                    "variant": variant,
                    "reference_causes": reference_keys,
                    "production_causes": production_keys,
                    "agree": reference_keys == production_keys,
                }
            )
    return {
        "kind": "independent_reference",
        "cases": len(records),
        "agreements": sum(1 for record in records if record["agree"]),
        "agreement_rate": (
            sum(1 for record in records if record["agree"]) / len(records)
            if records
            else None
        ),
        "records": records,
    }


def _scenario_reference_cases() -> Dict[str, Any]:
    scenario_dir = ROOT / "experiments" / "scenarios"
    records = []
    for path in sorted(scenario_dir.glob("*__base.yaml")):
        scenario = load_scenario_file(path)
        raw = path.read_text(encoding="utf-8")
        import yaml

        expected = (yaml.safe_load(raw) or {}).get("expected")
        if not expected:
            continue
        record = run_scenario_object(scenario)
        comparison = compare_to_expected(record, expected)
        records.append(
            {
                "scenario_id": scenario.scenario_id,
                "expected": expected,
                "actual_selected": record["decision"]["selected"],
                "actual_abstained": record["decision"]["abstained"],
                "match": comparison["match"],
                "checks": comparison["checks"],
                "errors": comparison["errors"],
                "classification": "manually_justified_expectation",
            }
        )
    return {
        "kind": "manually_justified_expectation",
        "cases": len(records),
        "agreements": sum(1 for record in records if record["match"]),
        "records": records,
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default="experiments/reference_results/reference_validation.json",
    )
    parser.add_argument("--max-nodes", type=int, default=3)
    args = parser.parse_args(argv)

    payload = {
        "experiment_id": "reference-validation",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "semantics": _semantics_agreement(args.max_nodes),
        "causation": _causal_agreement(),
        "scenario_expectations": _scenario_reference_cases(),
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "semantics_agreement": payload["semantics"]["agreement_rate"],
                "causation_agreement": payload["causation"]["agreement_rate"],
                "scenario_match": payload["scenario_expectations"]["agreements"],
                "output": str(output),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
