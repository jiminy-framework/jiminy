## @file harness.py
## @brief Reproducible evaluation harness for the C0-C5 ablation study.

"""Evaluation harness (Phase V §12).

The harness runs the persisted scenarios under each configuration, records
environment, timing and peak memory, computes reasoning-completeness,
explanation-verification and decision metrics, and exports raw JSON and CSV.
It does not fabricate results: every recorded value comes from an actual run.
Simulated outcomes are labelled ``simulated``.
"""

from __future__ import annotations

import csv
import json
import random
import time
import tracemalloc
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

from ..aspic.integration import from_jiminy
from ..causal.causes import responsibility_report
from ..decision import DecisionEngine
from ..engine import Jiminy
from ..explanation import build_causal_explanation, verify_explanation_record
from ..scenario.schema import Scenario, load_scenario_file
from .config import (
    CONFIGURATION_STAGES,
    EvaluationError,
    ExperimentConfig,
    capture_environment,
)


def _seed_everything(seed: int) -> None:
    random.seed(seed)
    try:
        import numpy  # optional

        numpy.random.seed(seed)
    except Exception:  # pragma: no cover - numpy is optional
        pass


def _jiminy(scenario: Scenario) -> Jiminy:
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


def _flatten(value: Any, prefix: str = "", output: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    output = output if output is not None else {}
    if isinstance(value, Mapping):
        for key, item in value.items():
            _flatten(item, f"{prefix}.{key}" if prefix else str(key), output)
    elif isinstance(value, (list, tuple)):
        output[prefix] = json.dumps(list(value), sort_keys=True, default=str)
    else:
        output[prefix] = value
    return output


class EvaluationHarness:
    """Run a scenario set under a declared ablation configuration."""

    def __init__(self, config: ExperimentConfig) -> None:
        self.config = config
        self.scenario_dir = Path(config.scenario_dir)
        if not self.scenario_dir.exists():
            raise EvaluationError(
                f"scenario directory does not exist: {self.scenario_dir}"
            )

    def scenario_paths(self) -> List[Path]:
        return sorted(self.scenario_dir.glob("*.yaml")) + sorted(
            self.scenario_dir.glob("*.yml")
        )

    def run(self) -> Dict[str, Any]:
        _seed_everything(self.config.seed)
        environment = capture_environment()
        records: List[Dict[str, Any]] = []
        for path in self.scenario_paths():
            for run_index in range(self.config.repeat):
                records.append(self._run_one(path, run_index))
        summary = self._summarize(records)
        files = self._export(records, environment, summary)
        return {
            "experiment_id": self.config.experiment_id,
            "configuration": self.config.configuration,
            "stages": sorted(self.config.stages),
            "seed": self.config.seed,
            "repeat": self.config.repeat,
            "config": asdict(self.config),
            "environment": environment,
            "records": records,
            "summary": summary,
            "files": files,
        }

    # -- single run -------------------------------------------------------
    def _run_one(self, path: Path, run_index: int) -> Dict[str, Any]:
        scenario = load_scenario_file(path)
        stages = set(self.config.stages)
        metrics: Dict[str, Any] = {}
        errors: List[str] = []
        world: Optional[Dict[str, Any]] = None
        decision = None

        tracemalloc.start()
        started = time.perf_counter()
        try:
            if "causal" in stages:
                world = scenario.model.evaluate(
                    exogenous=dict(scenario.exogenous)
                )
            facts_source = world if world is not None else dict(scenario.exogenous)
            context_facts = [
                f"{name}={facts_source[name]}" for name in sorted(facts_source)
            ]
            jim = _jiminy(scenario)

            if "normative" in stages:
                E, P, O = jim.compute_jiminy(context_facts)
                arguments = jim.generate_arguments(context_facts)
                applicable_regulative = [
                    argument for argument in arguments if argument.tau == "r"
                ]
                satisfied = [
                    argument
                    for argument in applicable_regulative
                    if argument.hd in O
                ]
                metrics["norm_compliance"] = (
                    len(satisfied) / len(applicable_regulative)
                    if applicable_regulative
                    else 1.0
                )
                metrics["applicable_regulative_norms"] = len(
                    applicable_regulative
                )
                metrics["obligations"] = sorted(O)
                metrics["permissions"] = sorted(P)

            if "aspic" in stages:
                theory = from_jiminy(
                    jim, context_facts, preference_mode="stakeholder"
                )
                arguments = theory.build_arguments()
                attacks = theory.attacks(arguments)
                defeats = theory.defeats(arguments, attacks=attacks)
                acceptance = theory.acceptance(
                    "grounded",
                    arguments=arguments,
                    defeats=defeats,
                    backend="reference",
                )
                metrics["aspic_arguments"] = len(arguments)
                metrics["aspic_attacks"] = len(attacks)
                metrics["aspic_defeats"] = len(defeats)
                metrics["aspic_skeptical_conclusions"] = sorted(
                    str(conclusion)
                    for conclusion in acceptance.skeptical_conclusions
                )

            if "causal" in stages and world is not None:
                outcome_value = world[scenario.outcome_variable]
                causal = responsibility_report(
                    scenario.model,
                    scenario.exogenous,
                    scenario.outcome_variable,
                    outcome_value,
                )
                metrics["causal_causes"] = len(causal.get("causes", []))
                metrics["causal_responsibility"] = dict(
                    causal.get("responsibility", {})
                )
                metrics["causal_outcome_value"] = outcome_value

            if "decision" in stages:
                engine = DecisionEngine(
                    jim,
                    scenario.model,
                    dict(scenario.exogenous),
                    stakeholder_authority=dict(scenario.stakeholder_authority),
                    risk=dict(scenario.risk),
                )
                decision = engine.decide(
                    list(scenario.candidate_actions),
                    policy=scenario.policy,
                    baseline_outcome=(
                        world[scenario.outcome_variable]
                        if world is not None
                        else None
                    ),
                    outcome_variable=scenario.outcome_variable,
                )
                metrics["decision_policy"] = decision.policy
                metrics["decision_selected"] = (
                    decision.selected.action_id
                    if decision.selected is not None
                    else None
                )
                metrics["decision_abstained"] = decision.abstained
                metrics["decision_pareto_frontier"] = list(
                    decision.pareto_frontier
                )
                metrics["decision_unresolved"] = list(decision.unresolved)

            if "causal" in stages and world is not None:
                explanation = build_causal_explanation(
                    scenario.model,
                    scenario.exogenous,
                    scenario.outcome_variable,
                    world[scenario.outcome_variable],
                )
                verification = verify_explanation_record(
                    explanation, model=scenario.model
                )
                metrics["explanation_verification_status"] = verification["status"]
                metrics["explanation_verification_valid"] = verification["valid"]
                metrics["explanation_completeness"] = (
                    explanation.completeness_status
                )
                metrics["explanation_id"] = explanation.explanation_id
        except Exception as exc:  # noqa: BLE001 - record failures, do not hide
            errors.append(f"{type(exc).__name__}: {exc}")
        finally:
            duration = time.perf_counter() - started
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()

        produced = {
            "normative": "norm_compliance" in metrics,
            "aspic": "aspic_arguments" in metrics,
            "causal": "causal_causes" in metrics,
            "decision": "decision_policy" in metrics,
        }
        completeness = (
            sum(1 for stage in stages if produced[stage]) / len(stages)
            if stages
            else 0.0
        )

        record: Dict[str, Any] = {
            "experiment_id": self.config.experiment_id,
            "configuration": self.config.configuration,
            "seed": self.config.seed,
            "run_index": run_index,
            "scenario_id": scenario.scenario_id,
            "scenario_source": str(path),
            "simulated": True,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": duration,
            "peak_memory_bytes": peak,
            "reasoning_completeness": completeness,
            "errors": errors,
        }
        record.update(metrics)
        return record

    # -- summary ----------------------------------------------------------
    def _summarize(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not records:
            return {"count": 0}
        durations = [record["duration_seconds"] for record in records]
        memories = [record["peak_memory_bytes"] for record in records]
        verification = [
            record.get("explanation_verification_valid")
            for record in records
            if "explanation_verification_valid" in record
        ]
        decisions = [
            record.get("decision_selected")
            for record in records
            if "decision_selected" in record
        ]
        completions = [record["reasoning_completeness"] for record in records]
        return {
            "count": len(records),
            "scenarios": len({record["scenario_id"] for record in records}),
            "errors": sum(1 for record in records if record["errors"]),
            "mean_duration_seconds": sum(durations) / len(durations),
            "median_duration_seconds": sorted(durations)[len(durations) // 2],
            "max_duration_seconds": max(durations),
            "max_peak_memory_bytes": max(memories),
            "mean_reasoning_completeness": sum(completions) / len(completions),
            "explanation_verification_success_rate": (
                sum(1 for value in verification if value) / len(verification)
                if verification
                else None
            ),
            "decision_selected_count": sum(
                1 for value in decisions if value is not None
            ),
            "decision_abstention_count": sum(
                1
                for record in records
                if record.get("decision_abstained")
            ),
        }

    # -- export -----------------------------------------------------------
    def _export(
        self,
        records: List[Dict[str, Any]],
        environment: Mapping[str, Any],
        summary: Mapping[str, Any],
    ) -> Dict[str, str]:
        output_dir = Path(self.config.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        json_path = output_dir / f"{self.config.experiment_id}.json"
        csv_path = output_dir / f"{self.config.experiment_id}.csv"
        payload = {
            "experiment_id": self.config.experiment_id,
            "configuration": self.config.configuration,
            "stages": sorted(self.config.stages),
            "seed": self.config.seed,
            "repeat": self.config.repeat,
            "config": asdict(self.config),
            "environment": environment,
            "summary": summary,
            "records": records,
            "simulated": True,
        }
        json_path.write_text(
            json.dumps(payload, indent=2, sort_keys=True, default=str),
            encoding="utf-8",
        )
        flattened = [_flatten(record) for record in records]
        fieldnames = sorted(
            {key for row in flattened for key in row}
        )
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for row in flattened:
                writer.writerow(row)
        return {"json": str(json_path), "csv": str(csv_path)}
