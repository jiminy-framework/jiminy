#!/usr/bin/env python3
"""Controlled robustness experiments for the Phase VI evaluation.

Each perturbation changes exactly one documented element of a base scenario:
observations, norms, preferences, causal mechanisms, exogenous context,
interventions, evidence provenance or explanation certificates.  Failures and
counterexamples are recorded, not discarded.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import yaml

from jiminy.causal.certificates import (
    build_cause_certificate,
    verify_cause_certificate,
)
from jiminy.causal.normative import AuditTrail
from jiminy.scenario import scenario_from_dict
from jiminy.scenario.runner import run_scenario_object


def _load(path: Path) -> Dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _run(data: Dict[str, Any]) -> Dict[str, Any]:
    scenario = scenario_from_dict(data)
    return run_scenario_object(scenario)


def _metrics(record: Dict[str, Any], outcome_variable: str) -> Dict[str, Any]:
    decision = record.get("decision") or {}
    selected = decision.get("selected")
    ranked = decision.get("ranked") or []
    selected_entry = next(
        (entry for entry in ranked if entry.get("action_id") == selected), {}
    )
    causal = record.get("causal_analysis") or {}
    return {
        "selected": selected,
        "abstained": decision.get("abstained"),
        "violations": list(selected_entry.get("violations", [])),
        "activated": list(selected_entry.get("activated", [])),
        "skeptical_conclusions": list(
            (record.get("aspic") or {}).get("acceptance", {}).get(
                "skeptical_conclusions", []
            )
        ),
        "causes": len(causal.get("causes", [])),
        "responsibility": dict(causal.get("responsibility", {})),
        "predicted_outcome": (record.get("simulated_observed_outcome") or {}).get(
            outcome_variable
        ),
        "explanation_verified": bool(
            (record.get("causal_explanation_verification") or {}).get("verified")
        ),
        "replay_verified": bool(
            (record.get("verification") or {}).get("all_verified")
        ),
    }


def _perturb(data: Dict[str, Any], name: str) -> Dict[str, Any]:
    perturbed = copy.deepcopy(data)
    if name == "missing_observation":
        perturbed["context"]["exogenous"].pop("sensor_ok", None)
        perturbed["context"]["observations"].pop("sensor_ok", None)
    elif name == "contradictory_norm":
        perturbed["norms"].append(
            {
                "id": "n_contradiction",
                "body": ["obstacle=1"],
                "head": "brake=0",
                "tau": "r",
                "stakeholder": "Safety",
            }
        )
    elif name == "uncertain_observation":
        perturbed["context"]["exogenous"]["sensor_ok"] = 0
        perturbed["context"]["observations"]["sensor_ok"] = 0
    elif name == "incorrect_mechanism":
        model_variables = {
            variable["name"]
            for variable in perturbed["causal_model"]["variables"]
        }
        for equation in perturbed["causal_model"]["equations"]:
            if equation["target"] == "danger":
                equation["expression"] = "obstacle"
            if equation["target"] == "harm":
                if "brake" in model_variables:
                    equation["parents"] = ["brake"]
                    equation["expression"] = "brake"
                elif "handover" in model_variables:
                    equation["parents"] = ["handover"]
                    equation["expression"] = "handover"
                else:
                    equation["parents"] = ["danger"]
                    equation["expression"] = "danger"
    elif name == "preference_shift":
        stakeholders = perturbed.get("stakeholders", {})
        if "Safety" in stakeholders and "Navigation" in stakeholders:
            safety = stakeholders["Safety"].get("authority", 0)
            navigation = stakeholders["Navigation"].get("authority", 0)
            stakeholders["Safety"]["authority"] = navigation
            stakeholders["Navigation"]["authority"] = safety
            perturbed["preferences"]["base_priorities"] = {
                key: value.get("authority", 0)
                for key, value in stakeholders.items()
            }
    elif name == "policy_change":
        perturbed["policy"] = "lexicographic"
    elif name == "norm_removal":
        if perturbed.get("norms"):
            perturbed["norms"] = perturbed["norms"][1:]
    elif name == "intervention_change":
        actions = perturbed.get("candidate_actions") or []
        if actions:
            first = actions[0]
            first["interventions"] = {
                key: 1 - value if isinstance(value, int) else value
                for key, value in first["interventions"].items()
            }
    elif name == "exogenous_change":
        for key in ("obstacle", "human_present"):
            if key in perturbed["context"]["exogenous"]:
                perturbed["context"]["exogenous"][key] = (
                    1 - perturbed["context"]["exogenous"][key]
                )
                perturbed["context"]["observations"][key] = (
                    1 - perturbed["context"]["observations"][key]
                )
    else:
        raise ValueError(f"unknown perturbation {name!r}")
    return perturbed


PERTURBATIONS = (
    "missing_observation",
    "contradictory_norm",
    "uncertain_observation",
    "incorrect_mechanism",
    "preference_shift",
    "policy_change",
    "norm_removal",
    "intervention_change",
    "exogenous_change",
)


def _certificate_tamper(data: Dict[str, Any]) -> Dict[str, Any]:
    scenario = scenario_from_dict(data)
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    outcome_value = world[scenario.outcome_variable]
    from jiminy.causal.causes import responsibility_report

    report = responsibility_report(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        outcome_value,
    )
    causes = report.get("causes", [])
    if not causes:
        return {
            "perturbation": "certificate_tamper",
            "applicable": False,
            "reason": "no cause certificate available",
        }
    cause = causes[0]
    certificate = build_cause_certificate(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        outcome_value,
        cause.get("variables", []),
        cause.get("alternative_values", []),
        cause.get("witness_variables", []),
        cause.get("witness_values", []),
    )
    baseline = verify_cause_certificate(scenario.model, certificate)
    tampered = copy.deepcopy(certificate)
    tampered["responsibility"] = 0.123456
    tampered_result = verify_cause_certificate(scenario.model, tampered)
    return {
        "perturbation": "certificate_tamper",
        "applicable": True,
        "baseline_verified": baseline["verified"],
        "tampered_verified": tampered_result["verified"],
        "detected": (not tampered_result["verified"]),
        "errors": tampered_result["errors"],
    }


def _provenance_tamper(data: Dict[str, Any]) -> Dict[str, Any]:
    scenario = scenario_from_dict(data)
    record = run_scenario_object(scenario)
    accountability = record.get("accountability_record")
    if not accountability:
        return {
            "perturbation": "provenance_tamper",
            "applicable": False,
            "reason": "no accountability record",
        }
    trail = AuditTrail()
    trail.append(accountability)
    baseline = trail.verify_chain()
    trail._records[0]["action"] = {"brake": 1 - trail._records[0]["action"].get("brake", 0)}
    tampered = trail.verify_chain()
    return {
        "perturbation": "provenance_tamper",
        "applicable": True,
        "baseline_valid": baseline["valid"],
        "tampered_valid": tampered["valid"],
        "detected": not tampered["valid"],
        "chain_error": tampered.get("error"),
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios/base")
    parser.add_argument("--output-dir", default="experiments/raw_results")
    parser.add_argument("--seed", type=int, default=20261213)
    args = parser.parse_args(argv)

    scenario_dir = Path(args.scenario_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    for path in sorted(scenario_dir.glob("*__base.yaml")):
        data = _load(path)
        outcome_variable = data["outcome_variable"]
        baseline_error = None
        try:
            baseline_record = _run(data)
            baseline_metrics = _metrics(baseline_record, outcome_variable)
        except Exception as exc:  # noqa: BLE001 - record failure
            baseline_metrics = None
            baseline_error = f"{type(exc).__name__}: {exc}"
        for perturbation in PERTURBATIONS:
            record: Dict[str, Any] = {
                "scenario_id": data["scenario_id"],
                "seed": args.seed,
                "perturbation": perturbation,
                "baseline_error": baseline_error,
                "baseline": baseline_metrics,
            }
            try:
                perturbed = _perturb(data, perturbation)
                perturbed_record = _run(perturbed)
                perturbed_metrics = _metrics(perturbed_record, outcome_variable)
                record["perturbed"] = perturbed_metrics
                record["error"] = None
                record["changed"] = {
                    key: baseline_metrics.get(key) != perturbed_metrics.get(key)
                    for key in (
                        "selected",
                        "abstained",
                        "violations",
                        "activated",
                        "causes",
                        "predicted_outcome",
                        "explanation_verified",
                    )
                }
                record["abstention_changed"] = (
                    baseline_metrics.get("abstained")
                    != perturbed_metrics.get("abstained")
                )
                record["selection_changed"] = (
                    baseline_metrics.get("selected")
                    != perturbed_metrics.get("selected")
                )
            except Exception as exc:  # noqa: BLE001 - record failure mode
                record["error"] = f"{type(exc).__name__}: {exc}"
                record["perturbed"] = None
                record["changed"] = {}
            records.append(record)
        certificate = _certificate_tamper(data)
        certificate["scenario_id"] = data["scenario_id"]
        records.append(certificate)
        provenance = _provenance_tamper(data)
        provenance["scenario_id"] = data["scenario_id"]
        records.append(provenance)

    summary = _summarize(records)
    payload = {
        "experiment_id": "robustness",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "scenarios": len({record["scenario_id"] for record in records}),
        "records": records,
        "summary": summary,
    }
    (output_dir / "robustness.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    _write_csv(records, output_dir / "robustness_raw.csv")
    print(json.dumps(summary, sort_keys=True))
    return 0


def _summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_perturbation: Dict[str, Dict[str, Any]] = {}
    for record in records:
        name = record.get("perturbation")
        entry = by_perturbation.setdefault(
            name,
            {
                "count": 0,
                "errors": 0,
                "selection_changes": 0,
                "abstention_changes": 0,
                "detected": 0,
                "applicable": 0,
            },
        )
        entry["count"] += 1
        if record.get("error"):
            entry["errors"] += 1
        if record.get("selection_changed"):
            entry["selection_changes"] += 1
        if record.get("abstention_changed"):
            entry["abstention_changes"] += 1
        if record.get("applicable"):
            entry["applicable"] += 1
            if record.get("detected"):
                entry["detected"] += 1
    return {
        "count": len(records),
        "errors": sum(1 for record in records if record.get("error")),
        "by_perturbation": by_perturbation,
    }


def _write_csv(records: List[Dict[str, Any]], path: Path) -> None:
    rows = []
    for record in records:
        rows.append(
            {
                "scenario_id": record.get("scenario_id"),
                "perturbation": record.get("perturbation"),
                "baseline_selected": (record.get("baseline") or {}).get("selected"),
                "perturbed_selected": (record.get("perturbed") or {}).get("selected"),
                "baseline_abstained": (record.get("baseline") or {}).get("abstained"),
                "perturbed_abstained": (record.get("perturbed") or {}).get("abstained"),
                "selection_changed": record.get("selection_changed"),
                "abstention_changed": record.get("abstention_changed"),
                "error": record.get("error"),
                "detected": record.get("detected"),
                "applicable": record.get("applicable"),
            }
        )
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=sorted(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    raise SystemExit(main())
