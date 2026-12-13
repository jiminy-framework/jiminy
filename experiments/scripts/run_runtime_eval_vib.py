#!/usr/bin/env python3
"""Phase VI-B runtime evaluation.

Compares historical full reasoning, fast reasoning, deep reasoning,
budget-limited reasoning and reasoning under incomplete observations.  Measures
decision latency, explanation latency, retrospective latency, deadline misses,
resource-limit events, decision quality, abstention, reasoning completeness and
certificate availability.

Timing methodology: one warm-up run per (scenario, mode), then a fixed number of
measured repetitions.  Median, mean, sample standard deviation, p95 and maximum
are reported.  Observed execution times are not hard real-time guarantees.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.causal.observation import (
    ObservationQuality,
    observation_set_from_mapping,
)
from jiminy.end_to_end import run_scenario
from jiminy.reasoning import (
    ReasoningBudget,
    ReasoningCoordinator,
    ReasoningStatus,
)
from jiminy.scenario import load_scenario_file


def _stats(values: List[float]) -> Dict[str, Any]:
    if not values:
        return {
            "count": 0,
            "median": None,
            "mean": None,
            "stdev": None,
            "p95": None,
            "max": None,
        }
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return {
        "count": len(values),
        "median": statistics.median(values),
        "mean": statistics.mean(values),
        "stdev": statistics.stdev(values) if len(values) > 1 else 0.0,
        "p95": ordered[index],
        "max": max(values),
    }


def _expected(path: Path) -> Optional[Dict[str, Any]]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return (data.get("expected") or {}).get("decision")


def _run_mode(
    mode: str,
    path: Path,
    repetitions: int,
) -> Dict[str, Any]:
    scenario = load_scenario_file(path)
    expected = _expected(path)
    latencies: List[float] = []
    explanation_latencies: List[float] = []
    retrospective_latencies: List[float] = []
    statuses: List[str] = []
    selections: List[Optional[str]] = []
    abstentions = 0
    deadline_misses = 0
    resource_limits = 0
    certificate_available = 0
    completeness: List[str] = []
    errors: List[str] = []

    def once() -> Dict[str, Any]:
        nonlocal abstentions, deadline_misses, resource_limits
        nonlocal certificate_available
        started = time.perf_counter()
        if mode == "historical_full":
            record = run_scenario(scenario)
            latency = time.perf_counter() - started
            decision = record.get("decision", {})
            selected = decision.get("selected")
            abstained = bool(decision.get("abstained"))
            status = "COMPLETE"
            explanation_latency = 0.0
            retrospective_latency = 0.0
            cert = bool(record.get("certificates"))
            comp = record.get("explanation", {}).get(
                "completeness_status", "UNKNOWN"
            )
            errs: List[str] = []
        else:
            if mode == "budget_limited":
                budget = ReasoningBudget(
                    deadline_seconds=0.5,
                    max_causal_worlds=1_000,
                    max_interventions=8,
                )
            else:
                budget = ReasoningBudget()
            coordinator = ReasoningCoordinator(scenario, budget=budget)
            observations = None
            if mode == "incomplete":
                observations = observation_set_from_mapping(
                    {
                        key: value
                        for key, value in scenario.exogenous.items()
                        if key != "obstacle"
                    },
                    qualities={"obstacle": ObservationQuality.UNKNOWN},
                )
            fast_started = time.perf_counter()
            fast = coordinator.fast_decide(
                observations=observations,
                include_explanation=True,
                conservative=(mode == "incomplete"),
                fallback_policy=(
                    "conservative" if mode == "incomplete" else None
                ),
            )
            latency = time.perf_counter() - fast_started
            selected = (
                fast.decision.selected.action_id
                if fast.decision is not None
                and fast.decision.selected is not None
                else None
            )
            abstained = (
                bool(fast.decision.abstained)
                if fast.decision is not None
                else False
            )
            status = fast.status.value
            explanation_latency = (
                fast.stages["explanation"].elapsed_seconds
                if "explanation" in fast.stages
                else 0.0
            )
            retrospective_latency = 0.0
            cert = False
            comp = fast.status.value
            errs = list(fast.errors)
            if mode == "deep":
                deep_started = time.perf_counter()
                deep = coordinator.deep_analyze(
                    fast.decision,
                    stages=(
                        "actual_causes",
                        "responsibility",
                        "certificate",
                        "completeness",
                    ),
                )
                retrospective_latency = time.perf_counter() - deep_started
                cert = bool(
                    deep.stages.get("certificate")
                    and deep.stages["certificate"].status
                    is ReasoningStatus.COMPLETE
                    and deep.stages["certificate"].value
                )
                comp = deep.status.value
                errs.extend(deep.errors)
        if abstained:
            abstentions += 1
        if status == ReasoningStatus.TIMEOUT.value:
            deadline_misses += 1
        if status in (
            ReasoningStatus.RESOURCE_LIMIT.value,
            ReasoningStatus.PARTIAL.value,
        ):
            resource_limits += 1
        if cert:
            certificate_available += 1
        return {
            "latency": latency,
            "explanation_latency": explanation_latency,
            "retrospective_latency": retrospective_latency,
            "status": status,
            "selected": selected,
            "abstained": abstained,
            "certificate": cert,
            "completeness": comp,
            "errors": errs,
        }

    # Warm-up (not measured).  Reset every counter so the warm-up cannot
    # inflate the measured rates.
    once()
    abstentions = 0
    deadline_misses = 0
    resource_limits = 0
    certificate_available = 0
    errors.clear()
    for _ in range(repetitions):
        record = once()
        latencies.append(record["latency"])
        explanation_latencies.append(record["explanation_latency"])
        retrospective_latencies.append(record["retrospective_latency"])
        statuses.append(record["status"])
        selections.append(record["selected"])
        completeness.append(record["completeness"])
        errors.extend(record["errors"])

    expected_selected = (expected or {}).get("selected")
    expected_abstained = (expected or {}).get("abstained")
    quality = None
    if expected_selected is not None:
        quality = selections[-1] == expected_selected if selections else None
    elif expected_abstained is not None:
        quality = (
            abstentions > 0
            if expected_abstained
            else abstentions == 0
        )
    return {
        "mode": mode,
        "scenario_id": scenario.scenario_id,
        "repetitions": repetitions,
        "latency": _stats(latencies),
        "explanation_latency": _stats(explanation_latencies),
        "retrospective_latency": _stats(retrospective_latencies),
        "statuses": statuses,
        "selection": selections[-1] if selections else None,
        "expected_selected": expected_selected,
        "expected_abstained": expected_abstained,
        "decision_quality": quality,
        "abstention_rate": abstentions / repetitions if repetitions else None,
        "deadline_misses": deadline_misses,
        "resource_limit_events": resource_limits,
        "certificate_availability": (
            certificate_available / repetitions if repetitions else None
        ),
        "completeness": completeness[-1] if completeness else None,
        "errors": sorted(set(errors)),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios/base")
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument(
        "--output-dir", default="experiments/raw_results/phase_vib"
    )
    args = parser.parse_args(argv)
    scenario_dir = Path(args.scenario_dir)
    modes = (
        "historical_full",
        "fast",
        "deep",
        "budget_limited",
        "incomplete",
    )
    rows: List[Dict[str, Any]] = []
    for path in sorted(scenario_dir.glob("*__base.yaml")):
        for mode in modes:
            rows.append(_run_mode(mode, path, args.repetitions))

    by_mode: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        by_mode.setdefault(row["mode"], []).append(row)
    summary = {}
    for mode, mode_rows in by_mode.items():
        summary[mode] = {
            "scenarios": len(mode_rows),
            "decision_latency": _stats(
                [row["latency"]["median"] for row in mode_rows]
            ),
            "explanation_latency": _stats(
                [row["explanation_latency"]["median"] for row in mode_rows]
            ),
            "retrospective_latency": _stats(
                [row["retrospective_latency"]["median"] for row in mode_rows]
            ),
            "deadline_misses": sum(row["deadline_misses"] for row in mode_rows),
            "resource_limit_events": sum(
                row["resource_limit_events"] for row in mode_rows
            ),
            "decision_quality_rate": _rate(
                [row["decision_quality"] for row in mode_rows]
            ),
            "mean_abstention_rate": statistics.mean(
                row["abstention_rate"] for row in mode_rows
            ),
            "certificate_availability": statistics.mean(
                row["certificate_availability"] for row in mode_rows
            ),
        }
    payload = {
        "experiment_id": "phase-vib-runtime-evaluation",
        "methodology": {
            "warm_up": "one unmeasured run per (scenario, mode)",
            "repetitions": args.repetitions,
            "statistics": ["median", "mean", "stdev", "p95", "max"],
            "hard_real_time_guarantees": False,
            "machine_scope": "single machine; descriptive only",
        },
        "summary": summary,
        "records": rows,
    }
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "runtime_eval.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    flat_rows = []
    for row in rows:
        flat = {
            "mode": row["mode"],
            "scenario_id": row["scenario_id"],
            "status": row["statuses"][-1],
            "selection": row["selection"],
            "decision_quality": row["decision_quality"],
            "abstention_rate": row["abstention_rate"],
            "deadline_misses": row["deadline_misses"],
            "resource_limit_events": row["resource_limit_events"],
            "certificate_availability": row["certificate_availability"],
            "completeness": row["completeness"],
        }
        for key in (
            "latency",
            "explanation_latency",
            "retrospective_latency",
        ):
            for stat, value in row[key].items():
                flat[f"{key}_{stat}"] = value
        flat_rows.append(flat)
    with (output_dir / "runtime_eval_raw.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        fieldnames = sorted({key for row in flat_rows for key in row})
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat_rows)
    print(json.dumps(summary, indent=2, sort_keys=True, default=str))
    return 0


def _rate(values: List[Any]) -> Optional[float]:
    filtered = [value for value in values if value is not None]
    if not filtered:
        return None
    return sum(1 for value in filtered if value) / len(filtered)


if __name__ == "__main__":
    raise SystemExit(main())
