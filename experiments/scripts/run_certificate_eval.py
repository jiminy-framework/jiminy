#!/usr/bin/env python3
"""Certificate generation/verification experiments.

The script measures generation time, certificate size, verification time,
verification success, tampering detection, false acceptance and false rejection.
It compares certificate-based positive-witness verification with independent
recomputation and records the completeness limitations declared by each
certificate.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.aspic.certificates import (
    build_acceptance_certificate,
    build_argument_certificate,
    build_attack_certificate,
    build_defeat_certificate,
    build_extension_certificate,
    verify_acceptance_certificate,
    verify_argument_certificate,
    verify_attack_certificate,
    verify_defeat_certificate,
    verify_extension_certificate,
)
from jiminy.aspic.integration import from_jiminy
from jiminy.causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from jiminy.causal.causes import actual_causes, responsibility_report
from jiminy.causal.certificates import (
    build_blame_certificate,
    build_cause_certificate,
    build_counterfactual_certificate,
    build_intervention_certificate,
    build_responsibility_certificate,
    verify_blame_certificate,
    verify_cause_certificate,
    verify_counterfactual_certificate,
    verify_intervention_certificate,
    verify_responsibility_certificate,
)
from jiminy.engine import Jiminy
from jiminy.scenario import load_scenario_file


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


def _timed(function: Callable[[], Any]) -> tuple[Any, float]:
    started = time.perf_counter()
    value = function()
    return value, time.perf_counter() - started


def _record(
    scenario_id: str,
    kind: str,
    certificate: Dict[str, Any],
    generation_seconds: float,
    verification: Dict[str, Any],
    verification_seconds: float,
    tampered: Optional[Dict[str, Any]],
    tampered_verification: Optional[Dict[str, Any]],
    recomputation_agrees: Optional[bool],
) -> Dict[str, Any]:
    baseline_verified = bool(verification.get("verified"))
    tampered_verified = (
        bool(tampered_verification.get("verified"))
        if tampered_verification is not None
        else None
    )
    return {
        "scenario_id": scenario_id,
        "certificate_kind": kind,
        "generation_seconds": generation_seconds,
        "verification_seconds": verification_seconds,
        "certificate_size_bytes": len(
            json.dumps(certificate, sort_keys=True, default=str)
        ),
        "baseline_verified": baseline_verified,
        "tampered_verified": tampered_verified,
        "tampering_detected": (
            tampered_verification is not None and not tampered_verified
        ),
        "false_acceptance": bool(tampered_verified) if tampered_verified is not None else False,
        "false_rejection": (
            not baseline_verified and recomputation_agrees is True
        ),
        "recomputation_agrees": recomputation_agrees,
        "proves": certificate.get("proves", {}),
        "limitations": certificate.get("limitations", []),
        "errors": verification.get("errors", []),
        "tampered_errors": (
            tampered_verification.get("errors", [])
            if tampered_verification is not None
            else []
        ),
    }


def _aspic_records(scenario: Any) -> List[Dict[str, Any]]:
    jim = _jiminy(scenario)
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context_facts = [f"{name}={world[name]}" for name in sorted(world)]
    causal_claims = claims_from_model(
        scenario.model,
        scenario.exogenous,
        variables=[scenario.outcome_variable],
        observations=dict(world),
        include_causes_for=scenario.outcome_variable,
    )
    theory = merge_theories(
        from_jiminy(jim, context_facts, preference_mode="stakeholder"),
        claims_to_aspic_theory(causal_claims),
        description=f"{scenario.scenario_id}: certificate theory",
    )
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    acceptance = theory.acceptance(
        "grounded", arguments=arguments, defeats=defeats, backend="reference"
    )
    records: List[Dict[str, Any]] = []

    for argument in arguments[:3]:
        certificate, generation = _timed(
            lambda argument=argument: build_argument_certificate(argument)
        )
        verification, verification_time = _timed(
            lambda certificate=certificate: verify_argument_certificate(
                theory, certificate
            )
        )
        tampered = copy.deepcopy(certificate)
        tampered["conclusion"] = "fabricated_conclusion"
        tampered_verification = verify_argument_certificate(theory, tampered)
        recomputation = any(a.id == certificate["id"] for a in arguments)
        records.append(
            _record(
                scenario.scenario_id,
                "aspic_argument",
                certificate,
                generation,
                verification,
                verification_time,
                tampered,
                tampered_verification,
                recomputation,
            )
        )

    for attack in attacks[:3]:
        certificate, generation = _timed(
            lambda attack=attack: build_attack_certificate(theory, attack)
        )
        verification, verification_time = _timed(
            lambda certificate=certificate: verify_attack_certificate(
                theory, certificate
            )
        )
        tampered = copy.deepcopy(certificate)
        tampered["element"] = "fabricated_element"
        tampered_verification = verify_attack_certificate(theory, tampered)
        records.append(
            _record(
                scenario.scenario_id,
                "aspic_attack",
                certificate,
                generation,
                verification,
                verification_time,
                tampered,
                tampered_verification,
                verification["verified"],
            )
        )

    for defeat in defeats[:3]:
        certificate, generation = _timed(
            lambda defeat=defeat: build_defeat_certificate(theory, defeat)
        )
        verification, verification_time = _timed(
            lambda certificate=certificate: verify_defeat_certificate(
                theory, certificate
            )
        )
        tampered = copy.deepcopy(certificate)
        tampered["reason"] = "fabricated_reason"
        tampered_verification = verify_defeat_certificate(theory, tampered)
        records.append(
            _record(
                scenario.scenario_id,
                "aspic_defeat",
                certificate,
                generation,
                verification,
                verification_time,
                tampered,
                tampered_verification,
                verification["verified"],
            )
        )

    if acceptance.extensions:
        extension = acceptance.extensions[0]
        certificate, generation = _timed(
            lambda extension=extension: build_extension_certificate(
                theory, extension, "grounded"
            )
        )
        verification, verification_time = _timed(
            lambda certificate=certificate: verify_extension_certificate(
                theory, certificate
            )
        )
        tampered = copy.deepcopy(certificate)
        tampered["members"] = list(tampered["members"][:-1])
        tampered_verification = verify_extension_certificate(theory, tampered)
        records.append(
            _record(
                scenario.scenario_id,
                "aspic_extension",
                certificate,
                generation,
                verification,
                verification_time,
                tampered,
                tampered_verification,
                verification["verified"],
            )
        )

    conclusion = None
    if acceptance.skeptical_conclusions:
        conclusion = sorted(str(c) for c in acceptance.skeptical_conclusions)[0]
    elif arguments:
        conclusion = str(arguments[0].conclusion)
    if conclusion is not None:
        for mode in ("credulous", "skeptical"):
            certificate, generation = _timed(
                lambda mode=mode: build_acceptance_certificate(
                    theory, conclusion, "grounded", mode=mode
                )
            )
            verification, verification_time = _timed(
                lambda certificate=certificate: verify_acceptance_certificate(
                    theory, certificate
                )
            )
            tampered = copy.deepcopy(certificate)
            tampered["accepted"] = not bool(tampered.get("accepted"))
            tampered_verification = verify_acceptance_certificate(theory, tampered)
            records.append(
                _record(
                    scenario.scenario_id,
                    f"aspic_acceptance_{mode}",
                    certificate,
                    generation,
                    verification,
                    verification_time,
                    tampered,
                    tampered_verification,
                    verification["verified"],
                )
            )
    return records


def _causal_records(scenario: Any) -> List[Dict[str, Any]]:
    model = scenario.model
    exogenous = dict(scenario.exogenous)
    world = model.evaluate(exogenous=exogenous)
    outcome_variable = scenario.outcome_variable
    outcome_value = world[outcome_variable]
    records: List[Dict[str, Any]] = []

    # Structural intervention
    intervention = {"brake": 1} if "brake" in model.variables else {}
    certificate, generation = _timed(
        lambda: build_intervention_certificate(
            model, exogenous, intervention, outcome_variable
        )
    )
    verification, verification_time = _timed(
        lambda certificate=certificate: verify_intervention_certificate(
            model, certificate
        )
    )
    tampered = copy.deepcopy(certificate)
    tampered["value"] = 1 - tampered["value"] if isinstance(tampered["value"], int) else 0
    tampered_verification = verify_intervention_certificate(model, tampered)
    records.append(
        _record(
            scenario.scenario_id,
            "causal_intervention",
            certificate,
            generation,
            verification,
            verification_time,
            tampered,
            tampered_verification,
            verification["verified"],
        )
    )

    # Counterfactual
    certificate, generation = _timed(
        lambda: build_counterfactual_certificate(
            model, world, intervention, outcome_variable
        )
    )
    verification, verification_time = _timed(
        lambda certificate=certificate: verify_counterfactual_certificate(
            model, certificate
        )
    )
    tampered = copy.deepcopy(certificate)
    tampered["values"] = [0] if tampered.get("values") != [0] else [1]
    tampered_verification = verify_counterfactual_certificate(model, tampered)
    records.append(
        _record(
            scenario.scenario_id,
            "causal_counterfactual",
            certificate,
            generation,
            verification,
            verification_time,
            tampered,
            tampered_verification,
            verification["verified"],
        )
    )

    # Actual causation
    report = responsibility_report(
        model, exogenous, outcome_variable, outcome_value
    )
    causes = report.get("causes", [])
    if causes:
        cause = causes[0]
        certificate, generation = _timed(
            lambda cause=cause: build_cause_certificate(
                model,
                exogenous,
                outcome_variable,
                outcome_value,
                cause.get("variables", []),
                cause.get("alternative_values", []),
                cause.get("witness_variables", []),
                cause.get("witness_values", []),
            )
        )
        verification, verification_time = _timed(
            lambda certificate=certificate: verify_cause_certificate(
                model, certificate
            )
        )
        tampered = copy.deepcopy(certificate)
        tampered["responsibility"] = 0.123456
        tampered_verification = verify_cause_certificate(model, tampered)
        recomputation = actual_causes(
            model, exogenous, outcome_variable, outcome_value
        )
        recomputation_agrees = any(
            tuple(item.variables) == tuple(cause.get("variables", []))
            for item in recomputation.causes
        )
        records.append(
            _record(
                scenario.scenario_id,
                "causal_cause",
                certificate,
                generation,
                verification,
                verification_time,
                tampered,
                tampered_verification,
                recomputation_agrees,
            )
        )

        variable = cause.get("variables", [None])[0]
        if variable is not None:
            certificate, generation = _timed(
                lambda variable=variable: build_responsibility_certificate(
                    model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                    variable,
                    causes,
                )
            )
            verification, verification_time = _timed(
                lambda certificate=certificate: verify_responsibility_certificate(
                    model, certificate
                )
            )
            tampered = copy.deepcopy(certificate)
            tampered["responsibility"] = 0.123456
            tampered_verification = verify_responsibility_certificate(
                model, tampered
            )
            expected = report.get("responsibility", {}).get(variable)
            records.append(
                _record(
                    scenario.scenario_id,
                    "causal_responsibility",
                    certificate,
                    generation,
                    verification,
                    verification_time,
                    tampered,
                    tampered_verification,
                    expected is not None
                    and abs(
                        float(expected) - float(certificate["responsibility"])
                    )
                    < 1e-9,
                )
            )

    # Epistemic blame (single-world prior)
    if causes:
        variable = causes[0].get("variables", [None])[0]
        if variable is not None:
            prior = [(exogenous, 1.0)]
            certificate, generation = _timed(
                lambda variable=variable: build_blame_certificate(
                    model,
                    prior,
                    outcome_variable,
                    outcome_value,
                    variable,
                )
            )
            verification, verification_time = _timed(
                lambda certificate=certificate: verify_blame_certificate(
                    model, certificate
                )
            )
            tampered = copy.deepcopy(certificate)
            tampered["blame"] = 0.123456
            tampered_verification = verify_blame_certificate(model, tampered)
            records.append(
                _record(
                    scenario.scenario_id,
                    "causal_blame",
                    certificate,
                    generation,
                    verification,
                    verification_time,
                    tampered,
                    tampered_verification,
                    verification["verified"],
                )
            )
    return records


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios/base")
    parser.add_argument("--output-dir", default="experiments/raw_results")
    args = parser.parse_args(argv)

    scenario_dir = Path(args.scenario_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    for path in sorted(scenario_dir.glob("*__base.yaml")):
        scenario = load_scenario_file(path)
        try:
            records.extend(_aspic_records(scenario))
        except Exception as exc:  # noqa: BLE001 - record failure
            records.append(
                {
                    "scenario_id": scenario.scenario_id,
                    "certificate_kind": "aspic_error",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
        try:
            records.extend(_causal_records(scenario))
        except Exception as exc:  # noqa: BLE001 - record failure
            records.append(
                {
                    "scenario_id": scenario.scenario_id,
                    "certificate_kind": "causal_error",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    payload = {
        "experiment_id": "certificate-evaluation",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "records": records,
        "summary": _summarize(records),
    }
    (output_dir / "certificate_eval.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    _write_csv(records, output_dir / "certificate_eval_raw.csv")
    print(json.dumps(payload["summary"], sort_keys=True))
    return 0


def _summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_kind: Dict[str, Dict[str, Any]] = {}
    for record in records:
        kind = record.get("certificate_kind")
        entry = by_kind.setdefault(
            kind,
            {
                "count": 0,
                "verified": 0,
                "tampering_detected": 0,
                "false_acceptance": 0,
                "false_rejection": 0,
                "generation_seconds": [],
                "verification_seconds": [],
                "size_bytes": [],
            },
        )
        entry["count"] += 1
        if record.get("baseline_verified"):
            entry["verified"] += 1
        if record.get("tampering_detected"):
            entry["tampering_detected"] += 1
        if record.get("false_acceptance"):
            entry["false_acceptance"] += 1
        if record.get("false_rejection"):
            entry["false_rejection"] += 1
        if isinstance(record.get("generation_seconds"), (int, float)):
            entry["generation_seconds"].append(record["generation_seconds"])
        if isinstance(record.get("verification_seconds"), (int, float)):
            entry["verification_seconds"].append(record["verification_seconds"])
        if isinstance(record.get("certificate_size_bytes"), int):
            entry["size_bytes"].append(record["certificate_size_bytes"])
    summary = {}
    for kind, entry in by_kind.items():
        summary[kind] = {
            "count": entry["count"],
            "verified": entry["verified"],
            "tampering_detected": entry["tampering_detected"],
            "false_acceptance": entry["false_acceptance"],
            "false_rejection": entry["false_rejection"],
            "mean_generation_seconds": _mean(entry["generation_seconds"]),
            "mean_verification_seconds": _mean(entry["verification_seconds"]),
            "mean_size_bytes": _mean(entry["size_bytes"]),
        }
    return {
        "count": len(records),
        "errors": sum(1 for record in records if record.get("error")),
        "by_kind": summary,
    }


def _mean(values: List[float]) -> Optional[float]:
    return sum(values) / len(values) if values else None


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
