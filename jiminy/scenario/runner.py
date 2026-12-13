## @file runner.py
## @brief Scenario loading and execution.

"""Scenario runner (Phase V §8).

Scenario definitions live in files and are executed by the same end-to-end
harness used elsewhere.  Execution results are machine-readable and explicitly
label simulated outcomes.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Mapping, Union

from ..end_to_end import Scenario, run_scenario
from .schema import load_scenario_file


def run_scenario_object(scenario: Scenario) -> Dict[str, Any]:
    """Execute a :class:`Scenario` and return its structured record."""
    record = run_scenario(scenario)
    record.setdefault("simulated", True)
    return record


def run_scenario_file(path: Union[str, Path]) -> Dict[str, Any]:
    """Load, validate and execute a scenario file."""
    scenario = load_scenario_file(path)
    record = run_scenario_object(scenario)
    record["scenario_source"] = str(path)
    record["scenario_schema_version"] = "1.0"
    return record


def compare_to_expected(
    record: Mapping[str, Any],
    expected: Mapping[str, Any],
) -> Dict[str, Any]:
    """Compare an execution record with the optional expected properties."""
    checks: Dict[str, bool] = {}
    errors = []
    decision = expected.get("decision") or {}
    if "selected" in decision:
        actual = (record.get("decision") or {}).get("selected")
        checks["decision_selected"] = actual == decision["selected"]
        if not checks["decision_selected"]:
            errors.append(
                f"expected selected {decision['selected']!r}, got {actual!r}"
            )
    if "abstained" in decision:
        actual = (record.get("decision") or {}).get("abstained")
        checks["decision_abstained"] = bool(actual) == bool(decision["abstained"])
        if not checks["decision_abstained"]:
            errors.append(
                f"expected abstained {decision['abstained']!r}, got {actual!r}"
            )
    verification = expected.get("verification") or {}
    if "all_verified" in verification:
        actual = (record.get("verification") or {}).get("all_verified")
        checks["verification_all_verified"] = (
            bool(actual) == bool(verification["all_verified"])
        )
        if not checks["verification_all_verified"]:
            errors.append(
                f"expected all_verified {verification['all_verified']!r}, "
                f"got {actual!r}"
            )
    explanation = expected.get("explanation") or {}
    if "verification_status" in explanation:
        actual = (
            (record.get("causal_explanation_verification") or {}).get("verified")
        )
        expected_status = explanation["verification_status"]
        checks["explanation_verified"] = (
            bool(actual) == (expected_status == "VERIFIED")
        )
        if not checks["explanation_verified"]:
            errors.append(
                f"expected explanation verification {expected_status!r}, "
                f"got verified={actual!r}"
            )
    reasoning = expected.get("reasoning") or {}
    for key, value in reasoning.items():
        actual = record.get(key)
        checks[f"reasoning_{key}"] = actual == value
        if actual != value:
            errors.append(f"expected {key}={value!r}, got {actual!r}")
    return {"match": not errors, "checks": checks, "errors": errors}
