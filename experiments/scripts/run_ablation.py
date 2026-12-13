#!/usr/bin/env python3
"""Run the C0-C5 ablation study on the parameterised benchmark.

The ablation uses the production evaluation harness for timing, memory and
stage metrics.  Capabilities that a configuration does not enable are recorded
as ``not_applicable`` rather than as an arbitrary zero.  Decision-correctness
metrics are therefore reported only for configurations that include the
decision stage.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import yaml

from jiminy.decision import DecisionEngine
from jiminy.engine import Jiminy
from jiminy.evaluation import (
    CONFIGURATION_STAGES,
    EvaluationHarness,
    ExperimentConfig,
)
from jiminy.scenario import load_scenario_file

PERTURBATION_VARIANTS = {
    "missing_observation",
    "contradictory_observation",
    "uncertain_observation",
    "incorrect_mechanism",
    "preference_shift",
    "policy_change",
}


def _jiminy(scenario: Any) -> Jiminy:
    return Jiminy(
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


def _selected_scenarios(scenario_dir: Path) -> List[Path]:
    paths = []
    for path in sorted(scenario_dir.glob("*.yaml")):
        variant = path.stem.split("__", 1)[-1]
        if variant not in PERTURBATION_VARIANTS:
            paths.append(path)
    return paths


def _expected_match(path: Path, record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    expected = raw.get("expected")
    if not expected:
        return None
    decision = expected.get("decision") or {}
    checks = {}
    errors = []
    if "selected" in decision:
        actual = record.get("decision_selected")
        checks["selected"] = actual == decision["selected"]
        if not checks["selected"]:
            errors.append(f"expected {decision['selected']!r}, got {actual!r}")
    if "abstained" in decision:
        actual = bool(record.get("decision_abstained"))
        checks["abstained"] = actual == bool(decision["abstained"])
        if not checks["abstained"]:
            errors.append(
                f"expected abstained {decision['abstained']!r}, got {actual!r}"
            )
    return {"match": not errors, "checks": checks, "errors": errors}


def _decision_metrics(path: Path, record: Dict[str, Any]) -> Dict[str, Any]:
    scenario = load_scenario_file(path)
    jim = _jiminy(scenario)
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    baseline_world = scenario.model.evaluate(
        exogenous=dict(scenario.exogenous)
    )
    decision = engine.decide(
        list(scenario.candidate_actions),
        policy=scenario.policy,
        baseline_outcome=baseline_world[scenario.outcome_variable],
        outcome_variable=scenario.outcome_variable,
    )
    selected_result = decision.selected_result
    return {
        "decision_violations": (
            len(selected_result.violations) if selected_result is not None else None
        ),
        "decision_activated": (
            len(selected_result.activated) if selected_result is not None else None
        ),
        "decision_obligations": (
            sorted(selected_result.obligations) if selected_result is not None else []
        ),
        "decision_permissions": (
            sorted(selected_result.permissions) if selected_result is not None else []
        ),
    }


def _explanation_coverage(stages: frozenset) -> List[str]:
    kinds = []
    if "normative" in stages:
        kinds.extend(["normative", "logical"])
    if "aspic" in stages:
        kinds.append("argumentative")
    if "causal" in stages:
        kinds.extend(["causal", "counterfactual"])
    if "decision" in stages:
        kinds.extend(["decision", "contrastive", "accountability"])
    return sorted(set(kinds))


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios")
    parser.add_argument("--output-dir", default="experiments/raw_results")
    parser.add_argument("--seed", type=int, default=20261213)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument(
        "--configs", nargs="+", choices=sorted(CONFIGURATION_STAGES),
        default=sorted(CONFIGURATION_STAGES),
    )
    args = parser.parse_args(argv)

    scenario_dir = Path(args.scenario_dir)
    paths = _selected_scenarios(scenario_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    all_rows: List[Dict[str, Any]] = []
    summaries: Dict[str, Any] = {}
    generated_at = datetime.now(timezone.utc).isoformat()

    for config_name in args.configs:
        stages = CONFIGURATION_STAGES[config_name]
        config = ExperimentConfig(
            experiment_id=f"ablation-{config_name}-seed{args.seed}",
            configuration=config_name,
            scenario_dir=str(scenario_dir),
            output_dir=str(output_dir / "harness"),
            seed=args.seed,
            repeat=args.repeat,
        )
        harness = EvaluationHarness(config)
        rows = []
        for path in paths:
            for run_index in range(args.repeat):
                record = harness._run_one(path, run_index)
                record["config"] = config_name
                record["stages"] = sorted(stages)
                record["capabilities"] = {
                    stage: (stage in stages) for stage in CONFIGURATION_STAGES["C5"]
                }
                record["explanation_kinds_available"] = _explanation_coverage(stages)
                if "decision" in stages:
                    expected = _expected_match(path, record)
                    record["expected_match"] = (
                        expected["match"] if expected else None
                    )
                    record["expected_checks"] = (
                        expected["checks"] if expected else None
                    )
                    try:
                        record.update(_decision_metrics(path, record))
                    except Exception as exc:  # noqa: BLE001 - record failure
                        record["errors"].append(
                            f"decision metrics: {type(exc).__name__}: {exc}"
                        )
                else:
                    record["expected_match"] = "not_applicable"
                    record["decision_violations"] = "not_applicable"
                    record["decision_activated"] = "not_applicable"
                rows.append(record)
                all_rows.append(record)

        config_summary = _summarize(rows, config_name, stages)
        summaries[config_name] = config_summary
        (output_dir / f"ablation_{config_name}.json").write_text(
            json.dumps(
                {
                    "experiment_id": config.experiment_id,
                    "generated_at_utc": generated_at,
                    "seed": args.seed,
                    "repeat": args.repeat,
                    "configuration": config_name,
                    "stages": sorted(stages),
                    "summary": config_summary,
                    "records": rows,
                },
                indent=2,
                sort_keys=True,
                default=str,
            ),
            encoding="utf-8",
        )
        print(f"{config_name}: {len(rows)} runs, errors={config_summary['errors']}")

    _write_csv(all_rows, output_dir / "ablation_raw.csv")
    (output_dir / "ablation_summary.json").write_text(
        json.dumps(
            {
                "experiment_id": "ablation-C0-C5",
                "generated_at_utc": generated_at,
                "seed": args.seed,
                "repeat": args.repeat,
                "scenario_count": len(paths),
                "summaries": summaries,
            },
            indent=2,
            sort_keys=True,
            default=str,
        ),
        encoding="utf-8",
    )
    return 0


def _summarize(rows: List[Dict[str, Any]], config: str, stages: frozenset) -> Dict[str, Any]:
    def values(key: str) -> List[float]:
        return [
            float(row[key])
            for row in rows
            if isinstance(row.get(key), (int, float))
        ]

    durations = values("duration_seconds")
    memories = values("peak_memory_bytes")
    errors = sum(1 for row in rows if row.get("errors"))
    matches = [
        row["expected_match"]
        for row in rows
        if row.get("expected_match") is not None
        and row.get("expected_match") != "not_applicable"
    ]
    violations = values("decision_violations")
    norm_compliance = values("norm_compliance")
    verification = [
        row.get("explanation_verification_valid")
        for row in rows
        if isinstance(row.get("explanation_verification_valid"), bool)
    ]
    return {
        "configuration": config,
        "stages": sorted(stages),
        "runs": len(rows),
        "scenarios": len({row["scenario_id"] for row in rows}),
        "errors": errors,
        "timeouts": sum(1 for row in rows if row.get("timeout")),
        "mean_duration_seconds": sum(durations) / len(durations) if durations else None,
        "median_duration_seconds": (
            sorted(durations)[len(durations) // 2] if durations else None
        ),
        "max_duration_seconds": max(durations) if durations else None,
        "max_peak_memory_bytes": max(memories) if memories else None,
        "mean_norm_compliance": (
            sum(norm_compliance) / len(norm_compliance) if norm_compliance else None
        ),
        "expected_match_rate": (
            sum(1 for value in matches if value) / len(matches) if matches else None
        ),
        "mean_decision_violations": (
            sum(violations) / len(violations) if violations else None
        ),
        "explanation_verification_success_rate": (
            sum(1 for value in verification if value) / len(verification)
            if verification
            else None
        ),
        "explanation_kinds_available": sorted(
            {
                kind
                for row in rows
                for kind in row.get("explanation_kinds_available", [])
            }
        ),
        "applicable": {
            stage: (stage in stages) for stage in CONFIGURATION_STAGES["C5"]
        },
    }


def _write_csv(rows: List[Dict[str, Any]], path: Path) -> None:
    flattened = []
    for row in rows:
        flat = {}
        for key, value in row.items():
            if isinstance(value, (dict, list)):
                flat[key] = json.dumps(value, sort_keys=True, default=str)
            else:
                flat[key] = value
        flattened.append(flat)
    fieldnames = sorted({key for row in flattened for key in row})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flattened)


if __name__ == "__main__":
    raise SystemExit(main())
