#!/usr/bin/env python3
"""Reproducible benchmark for the JIMINY ASPIC+ subsystem.

Examples::

    .venv/bin/python scripts/benchmark_aspic.py
    .venv/bin/python scripts/benchmark_aspic.py --families mutual_attack chain_strict \
        --sizes 5 10 20 --repeat 3 --semantics grounded --backend native
    .venv/bin/python scripts/benchmark_aspic.py --output results.json --csv results.csv

The script records hardware/software metadata, random seeds and the exact
configuration so that runs can be reproduced.  Timeouts and semantics limits
are recorded explicitly; incomplete results are never presented as complete.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import random
import signal
import socket
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.aspic.arguments import ArgumentConstructionLimit, CyclicArgumentError
from jiminy.aspic.backends import BackendLimit, BackendUnavailable
from jiminy.aspic.explanations import explain_conclusion, verify_explanation
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, StrictRule
from jiminy.aspic.semantics import SemanticsLimit
from jiminy.aspic.theory import ArgumentationTheory


FAMILIES = (
    "mutual_attack",
    "chain_strict",
    "chain_defeasible",
    "branching",
    "density",
    "preferences",
    "cyclic",
)


def build_theory(family: str, n: int, seed: int) -> ArgumentationTheory:
    rng = random.Random(seed)
    if family == "mutual_attack":
        axioms = {f"p{i}" for i in range(n)}
        rules = []
        contraries = []
        for i in range(n):
            rules.append(DefeasibleRule(f"d{i}", [f"p{i}"], f"q{i}"))
            rules.append(DefeasibleRule(f"e{i}", [f"p{i}"], f"-q{i}"))
            contraries.extend([(f"q{i}", f"-q{i}"), (f"-q{i}", f"q{i}")])
        return ArgumentationTheory(
            KnowledgeBase(axioms=axioms),
            rules,
            contrariness=Contrariness(contraries),
        )

    if family == "chain_strict":
        axioms = {"p0"}
        rules = [StrictRule(f"s{i}", [f"p{i}"], f"p{i + 1}") for i in range(n)]
        return ArgumentationTheory(KnowledgeBase(axioms=axioms), rules)

    if family == "chain_defeasible":
        axioms = {"p0"}
        rules = [DefeasibleRule(f"d{i}", [f"p{i}"], f"p{i + 1}") for i in range(n)]
        contraries = [(f"p{i}", f"-p{i}") for i in range(1, n + 1)]
        return ArgumentationTheory(
            KnowledgeBase(axioms=axioms),
            rules,
            contrariness=Contrariness(contraries),
        )

    if family == "branching":
        axioms = {"p"}
        rules = []
        contraries = []
        for i in range(n):
            rules.append(DefeasibleRule(f"d{i}", ["p"], f"q{i}"))
            rules.append(DefeasibleRule(f"e{i}", ["p"], f"-q{i}"))
            contraries.extend([(f"q{i}", f"-q{i}"), (f"-q{i}", f"q{i}")])
        return ArgumentationTheory(
            KnowledgeBase(axioms=axioms),
            rules,
            contrariness=Contrariness(contraries),
        )

    if family in ("density", "preferences"):
        axioms = {f"p{i}" for i in range(n)}
        rules = []
        conclusions = []
        for i in range(n):
            rules.append(DefeasibleRule(f"d{i}", [f"p{i}"], f"q{i}"))
            conclusions.append(f"q{i}")
        # Random asymmetric contrary edges.
        contraries = set()
        for a in conclusions:
            for b in conclusions:
                if a != b and rng.random() < 0.35:
                    contraries.add((a, b))
        preferences = []
        if family == "preferences":
            for _ in range(max(1, n // 2)):
                a, b = rng.sample([r.name for r in rules], 2)
                preferences.append((a, b))
        return ArgumentationTheory(
            KnowledgeBase(axioms=axioms),
            rules,
            contrariness=Contrariness(contraries),
            rule_preferences=preferences,
        )

    if family == "cyclic":
        axioms = {"p"}
        rules = []
        for i in range(n):
            rules.append(DefeasibleRule(f"d{i}", [f"p{i}"], f"p{i + 1}"))
        rules.append(DefeasibleRule(f"d{n}", [f"p{n}"], "p"))
        return ArgumentationTheory(KnowledgeBase(axioms=axioms), rules)

    raise ValueError(f"unknown family {family!r}")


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


def _timed(fn):
    start = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - start


def measure(
    family: str,
    n: int,
    seed: int,
    semantics: str,
    backend: str,
    repeat: int,
    timeout: float,
    verify_max_arguments: int,
) -> Dict[str, Any]:
    theory = build_theory(family, n, seed)
    builder = None
    try:
        builder = theory.build_arguments  # type: ignore[assignment]
    except Exception:
        builder = None

    records = {
        "family": family,
        "size": n,
        "seed": seed,
        "semantics": semantics,
        "backend": backend,
        "repeat": repeat,
        "status": "ok",
        "timeout": False,
        "complete": True,
        "arguments": None,
        "construction_s": None,
        "attacks_s": None,
        "defeats_s": None,
        "extensions_s": None,
        "explanation_s": None,
        "verification_s": None,
        "peak_memory_bytes": None,
    }
    samples: Dict[str, List[float]] = {
        "construction": [],
        "attacks": [],
        "defeats": [],
        "extensions": [],
        "explanation": [],
        "verification": [],
    }
    peak = 0
    arguments = None
    defeats = None
    for _ in range(repeat):
        try:
            with time_limit(timeout):
                tracemalloc.start()
                argument_builder = theory.build_arguments(
                    cycle_policy="quotient" if family == "cyclic" else "reject"
                )
                arguments = argument_builder
                if family == "cyclic":
                    # Quotient mode is an explicit approximation.
                    records["complete"] = False
                attacks = theory.attacks(arguments)
                defeats = theory.defeats(arguments, attacks=attacks)
                extensions = theory.extensions(
                    semantics,
                    arguments=arguments,
                    defeats=defeats,
                    backend=backend,
                )
                _, peak_run = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                peak = max(peak, peak_run)

                conclusion = None
                if arguments:
                    conclusion = str(arguments[0].conclusion)
                if conclusion is not None:
                    explanation = explain_conclusion(
                        theory,
                        conclusion,
                        semantics=semantics,
                        arguments=arguments,
                        defeats=defeats,
                    )
                    if len(arguments) <= verify_max_arguments:
                        verify_explanation(
                            theory,
                            explanation,
                            semantics=semantics,
                            arguments=arguments,
                            defeats=defeats,
                        )
        except Timeout:
            records["status"] = "timeout"
            records["timeout"] = True
            records["complete"] = False
            tracemalloc.stop()
            break
        except (
            CyclicArgumentError,
            ArgumentConstructionLimit,
            SemanticsLimit,
            BackendLimit,
            BackendUnavailable,
        ) as exc:
            records["status"] = type(exc).__name__
            records["complete"] = False
            records["error"] = str(exc)
            tracemalloc.stop()
            break
        except Exception as exc:  # pragma: no cover - defensive
            records["status"] = type(exc).__name__
            records["complete"] = False
            records["error"] = str(exc)
            tracemalloc.stop()
            break
        else:
            records["arguments"] = len(arguments)
            records["peak_memory_bytes"] = peak
            # Timings are measured on a fresh run to avoid overlapping tracemalloc.
            theory2 = build_theory(family, n, seed)
            with time_limit(timeout):
                args2, t_construct = _timed(
                    lambda: theory2.build_arguments(
                        cycle_policy="quotient" if family == "cyclic" else "reject"
                    )
                )
                atk, t_attacks = _timed(lambda: theory2.attacks(args2))
                dfs, t_defeats = _timed(
                    lambda: theory2.defeats(args2, attacks=atk)
                )
                _, t_extensions = _timed(
                    lambda: theory2.extensions(
                        semantics,
                        arguments=args2,
                        defeats=dfs,
                        backend=backend,
                    )
                )
                samples["construction"].append(t_construct)
                samples["attacks"].append(t_attacks)
                samples["defeats"].append(t_defeats)
                samples["extensions"].append(t_extensions)
                if args2:
                    _, t_explanation = _timed(
                        lambda: explain_conclusion(
                            theory2,
                            str(args2[0].conclusion),
                            semantics=semantics,
                            arguments=args2,
                            defeats=dfs,
                        )
                    )
                    samples["explanation"].append(t_explanation)
                    if len(args2) <= verify_max_arguments:
                        explanation = explain_conclusion(
                            theory2,
                            str(args2[0].conclusion),
                            semantics=semantics,
                            arguments=args2,
                            defeats=dfs,
                        )
                        _, t_verification = _timed(
                            lambda: verify_explanation(
                                theory2,
                                explanation,
                                semantics=semantics,
                                arguments=args2,
                                defeats=dfs,
                            )
                        )
                        samples["verification"].append(t_verification)
    if records["status"] == "ok":
        for key in ("construction", "attacks", "defeats", "extensions", "explanation", "verification"):
            values = samples[key]
            records[f"{key}_s"] = round(sum(values) / len(values), 6) if values else None
    return records


def environment() -> Dict[str, Any]:
    return {
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "machine": platform.machine(),
        "hostname": socket.gethostname(),
        "cpu_count": os.cpu_count(),
        "cwd": os.getcwd(),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--families", nargs="+", choices=FAMILIES, default=list(FAMILIES))
    parser.add_argument("--sizes", nargs="+", type=int, default=[5, 10, 15, 20])
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261211)
    parser.add_argument(
        "--semantics",
        default="grounded",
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
    parser.add_argument(
        "--backend", default="reference", choices=["reference", "native", "sat"]
    )
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--verify-max-arguments", type=int, default=12)
    parser.add_argument("--output", help="Write JSON results to this file")
    parser.add_argument("--csv", help="Write CSV results to this file")
    args = parser.parse_args()

    records = []
    for family in args.families:
        for size in args.sizes:
            records.append(
                measure(
                    family,
                    size,
                    args.seed,
                    args.semantics,
                    args.backend,
                    args.repeat,
                    args.timeout,
                    args.verify_max_arguments,
                )
            )
    payload = {
        "environment": environment(),
        "configuration": {
            "families": args.families,
            "sizes": args.sizes,
            "repeat": args.repeat,
            "seed": args.seed,
            "semantics": args.semantics,
            "backend": args.backend,
            "timeout_seconds": args.timeout,
            "verify_max_arguments": args.verify_max_arguments,
        },
        "results": records,
    }
    text = json.dumps(payload, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    print(text)
    if args.csv:
        fieldnames = sorted({key for record in records for key in record})
        with open(args.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main()
