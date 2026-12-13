#!/usr/bin/env python3
"""Scalability experiments with explicit resource limits.

Each measurement records wall-clock time, traced peak memory, produced objects
and explicit failure/timeout status.  Failed or timed-out measurements are kept
in the raw output; they are never silently discarded.
"""

from __future__ import annotations

import argparse
import csv
import json
import signal
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import benchmark_aspic  # noqa: E402

from jiminy.aspic.certificates import (  # noqa: E402
    build_acceptance_certificate,
    build_argument_certificate,
    build_attack_certificate,
    build_extension_certificate,
    verify_acceptance_certificate,
    verify_argument_certificate,
    verify_attack_certificate,
    verify_extension_certificate,
)
from jiminy.aspic.semantics import SemanticsLimit  # noqa: E402
from jiminy.causal.causes import actual_causes, responsibility_report  # noqa: E402
from jiminy.causal.certificates import (  # noqa: E402
    build_cause_certificate,
    verify_cause_certificate,
)
from jiminy.causal.model import (  # noqa: E402
    CausalLimit,
    CausalModel,
    StructuralEquation,
    Variable,
)
from jiminy.decision import DecisionEngine  # noqa: E402
from jiminy.engine import Jiminy  # noqa: E402
from jiminy.scenario import load_scenario_file  # noqa: E402


class Timeout(Exception):
    pass


class time_limit:
    def __init__(self, seconds: Optional[float]) -> None:
        self.seconds = seconds

    def __enter__(self):
        if self.seconds:
            signal.signal(signal.SIGALRM, self._raise)
            signal.setitimer(signal.ITIMER_REAL, self.seconds)

    def _raise(self, signum, frame):
        raise Timeout()

    def __exit__(self, exc_type, exc, tb):
        if self.seconds:
            signal.setitimer(signal.ITIMER_REAL, 0)
        return False


def _measure(
    label: str,
    size: int,
    function: Callable[[], Dict[str, Any]],
    timeout_seconds: float,
) -> Dict[str, Any]:
    record: Dict[str, Any] = {
        "label": label,
        "size": size,
        "status": "ok",
        "timeout": False,
        "error": None,
        "duration_seconds": None,
        "peak_memory_bytes": None,
    }
    tracemalloc.start()
    started = time.perf_counter()
    try:
        with time_limit(timeout_seconds):
            details = function()
    except Timeout:
        record["status"] = "timeout"
        record["timeout"] = True
    except (SemanticsLimit, CausalLimit) as exc:
        record["status"] = type(exc).__name__
        record["error"] = str(exc)
    except Exception as exc:  # noqa: BLE001 - record, do not hide
        record["status"] = type(exc).__name__
        record["error"] = str(exc)
    else:
        record.update(details)
    finally:
        record["duration_seconds"] = time.perf_counter() - started
        _, peak = tracemalloc.get_traced_memory()
        record["peak_memory_bytes"] = peak
        tracemalloc.stop()
    return record


def _aspic_scalability(timeout_seconds: float) -> List[Dict[str, Any]]:
    records = []
    for family in ("chain_strict", "branching", "density", "preferences"):
        for size in (5, 10, 15, 20):
            def run(family=family, size=size):
                theory = benchmark_aspic.build_theory(family, size, seed=20261213)
                arguments = theory.build_arguments()
                attacks = theory.attacks(arguments)
                defeats = theory.defeats(arguments, attacks=attacks)
                extensions = theory.extensions(
                    "grounded", arguments=arguments, defeats=defeats,
                    backend="reference",
                )
                return {
                    "family": family,
                    "arguments": len(arguments),
                    "attacks": len(attacks),
                    "defeats": len(defeats),
                    "extensions": len(extensions),
                }

            records.append(
                _measure(f"aspic:{family}", size, run, timeout_seconds)
            )
    return records


def _normative_scalability(timeout_seconds: float) -> List[Dict[str, Any]]:
    records = []
    for norms in (2, 4, 8, 16, 32):
        def run(norms=norms):
            scenario = load_scenario_file(
                ROOT / "experiments" / "scenarios" / "obstacle_avoidance__norms_4.yaml"
            )
            from jiminy.norms import Norm

            generated = [
                Norm(
                    ["obstacle=1"],
                    f"extra_{index}=1",
                    "r",
                    "Safety",
                    norm_id=f"extra_{index}",
                )
                for index in range(norms)
            ]
            jim = Jiminy(
                list(scenario.norms) + generated,
                dict(scenario.contrariness),
                {},
                context_desc={},
                norm_desc={},
                contrariness_desc={},
                priority_desc={},
                base_priorities=dict(scenario.base_priorities),
                meta_priorities=[],
            )
            world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
            context = [f"{name}={world[name]}" for name in sorted(world)]
            arguments = jim.generate_arguments(context)
            E, P, O = jim.compute_jiminy(context)
            return {
                "norms": len(jim.norms),
                "arguments": len(arguments),
                "obligations": len(O),
                "permissions": len(P),
            }

        records.append(
            _measure("normative", norms, run, timeout_seconds)
        )
    return records


def _chain_model(size: int) -> CausalModel:
    variables = [Variable("X0", (0, 1), exogenous=True)]
    for index in range(1, size + 1):
        variables.append(Variable(f"X{index}", (0, 1), exogenous=False))
    equations = [
        StructuralEquation(f"X{index}", (f"X{index - 1}",), expression=f"X{index - 1}")
        for index in range(1, size + 1)
    ]
    return CausalModel(variables, equations, name=f"chain_{size}")


def _causal_scalability(timeout_seconds: float) -> List[Dict[str, Any]]:
    records = []
    for size in (2, 4, 6, 8):
        def run(size=size):
            model = _chain_model(size)
            exogenous = {"X0": 1}
            world = model.evaluate(exogenous=exogenous)
            outcome = f"X{size}"
            causes = actual_causes(
                model, exogenous, outcome, world[outcome], max_worlds=20_000
            )
            counterfactual = model.counterfactual(
                observations=world, interventions={"X0": 0}, query=outcome
            )
            return {
                "variables": len(model.variables),
                "causes": len(causes.causes),
                "evaluations": causes.evaluations,
                "limit_reached": causes.limit_reached,
                "counterfactual_values": list(counterfactual["values"]),
                "counterfactual_unique": counterfactual["unique"],
            }

        records.append(
            _measure("causal:chain", size, run, timeout_seconds)
        )
    return records


def _certificate_scalability(timeout_seconds: float) -> List[Dict[str, Any]]:
    records = []
    for size in (3, 5, 8, 12):
        def run(size=size):
            theory = benchmark_aspic.build_theory("branching", size, seed=20261213)
            arguments = theory.build_arguments()
            attacks = theory.attacks(arguments)
            defeats = theory.defeats(arguments, attacks=attacks)
            certificates = {}
            if arguments:
                certificate = build_argument_certificate(arguments[0])
                certificates["argument"] = verify_argument_certificate(
                    theory, certificate
                )["verified"]
            if attacks:
                certificate = build_attack_certificate(theory, attacks[0])
                certificates["attack"] = verify_attack_certificate(
                    theory, certificate
                )["verified"]
            extensions = theory.extensions(
                "grounded", arguments=arguments, defeats=defeats,
                backend="reference",
            )
            if extensions:
                certificate = build_extension_certificate(
                    theory, extensions[0], "grounded"
                )
                certificates["extension"] = verify_extension_certificate(
                    theory, certificate
                )["verified"]
                value = next(
                    (
                        str(argument.conclusion)
                        for argument in extensions[0]
                    ),
                    None,
                )
                if value is not None:
                    certificate = build_acceptance_certificate(
                        theory, value, "grounded", mode="credulous"
                    )
                    certificates["acceptance"] = verify_acceptance_certificate(
                        theory, certificate
                    )["verified"]
            return {
                "arguments": len(arguments),
                "attacks": len(attacks),
                "defeats": len(defeats),
                "certificate_verifications": certificates,
            }

        records.append(
            _measure("certificates:aspic", size, run, timeout_seconds)
        )

    for size in (2, 4, 6):
        def run(size=size):
            model = _chain_model(size)
            exogenous = {"X0": 1}
            world = model.evaluate(exogenous=exogenous)
            outcome = f"X{size}"
            result = actual_causes(
                model, exogenous, outcome, world[outcome], max_worlds=20_000
            )
            if not result.causes:
                return {"causes": 0, "certificate_verified": None}
            cause = result.causes[0]
            certificate = build_cause_certificate(
                model,
                exogenous,
                outcome,
                world[outcome],
                cause.variables,
                cause.alternative_values,
                cause.witness_variables,
                cause.witness_values,
            )
            verification = verify_cause_certificate(model, certificate)
            return {
                "causes": len(result.causes),
                "certificate_size_bytes": len(json.dumps(certificate)),
                "certificate_verified": verification["verified"],
            }

        records.append(
            _measure("certificates:causal", size, run, timeout_seconds)
        )
    return records


def _decision_scalability(timeout_seconds: float) -> List[Dict[str, Any]]:
    records = []
    for actions in (2, 4, 6, 8):
        def run(actions=actions):
            scenario = load_scenario_file(
                ROOT / "experiments" / "scenarios" / "obstacle_avoidance__actions_6.yaml"
            )
            from jiminy.decision import CandidateAction

            candidates = [
                CandidateAction(
                    f"action_{index}",
                    {"brake": index % 2},
                )
                for index in range(actions)
            ]
            jim = Jiminy(
                list(scenario.norms),
                dict(scenario.contrariness),
                {},
                context_desc={},
                norm_desc={},
                contrariness_desc={},
                priority_desc={},
                base_priorities=dict(scenario.base_priorities),
                meta_priorities=[],
            )
            engine = DecisionEngine(
                jim,
                scenario.model,
                dict(scenario.exogenous),
                stakeholder_authority=dict(scenario.stakeholder_authority),
                risk=dict(scenario.risk),
            )
            decision = engine.decide(candidates, policy="lexicographic")
            return {
                "actions": len(candidates),
                "selected": (
                    decision.selected.action_id if decision.selected else None
                ),
                "ranked": len(decision.ranked),
            }

        records.append(
            _measure("decision", actions, run, timeout_seconds)
        )
    return records


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="experiments/raw_results")
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    records.extend(_aspic_scalability(args.timeout))
    records.extend(_normative_scalability(args.timeout))
    records.extend(_causal_scalability(args.timeout))
    records.extend(_certificate_scalability(args.timeout))
    records.extend(_decision_scalability(args.timeout))

    payload = {
        "experiment_id": "scalability",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "timeout_seconds": args.timeout,
        "records": records,
        "summary": _summarize(records),
    }
    (output_dir / "scalability.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    _write_csv(records, output_dir / "scalability_raw.csv")
    print(json.dumps(payload["summary"], sort_keys=True))
    return 0


def _summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "count": len(records),
        "ok": sum(1 for record in records if record["status"] == "ok"),
        "timeouts": sum(1 for record in records if record["timeout"]),
        "failures": sum(
            1 for record in records if record["status"] not in {"ok", "timeout"}
        ),
        "by_label": sorted({record["label"] for record in records}),
        "max_duration_seconds": max(
            (record["duration_seconds"] for record in records), default=None
        ),
        "max_peak_memory_bytes": max(
            (record["peak_memory_bytes"] for record in records), default=None
        ),
    }


def _write_csv(records: List[Dict[str, Any]], path: Path) -> None:
    rows = []
    for record in records:
        row = {}
        for key, value in record.items():
            if isinstance(value, (dict, list)):
                row[key] = json.dumps(value, sort_keys=True, default=str)
            else:
                row[key] = value
        rows.append(row)
    fieldnames = sorted({key for row in rows for key in row})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    raise SystemExit(main())
