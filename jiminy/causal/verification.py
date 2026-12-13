## @file verification.py
## @brief Independent verification of causal models and explanations.

"""Independent verification of causal models and causal explanations.

The verifier recomputes model validity, interventions, counterfactuals, actual
causes and responsibility from the model.  It never trusts the claimed
``verified`` flag of an explanation.  Negative tests deliberately manipulate
explanations and assert detection.

Standalone procedures are provided for each query type so that callers can
validate individual results without building a full explanation:

- :func:`verify_model`
- :func:`verify_intervention`
- :func:`verify_counterfactual`
- :func:`verify_actual_causes`
- :func:`verify_responsibility`
- :func:`verify_blame`
- :func:`verify_causal_explanation`
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence

from .causes import (
    actual_causes,
    blame,
    causal_responsibility,
    cause_responsibility,
)
from .certificates import verify_cause_certificate
from .model import CausalModel, CausalModelError


def verify_model(model: CausalModel) -> Dict[str, Any]:
    issues = model.validate()
    return {
        "valid": not issues,
        "issues": issues,
        "model_hash": model.hash(),
        "name": model.name,
        "variables": sorted(model.variables),
        "exogenous": sorted(model.exogenous),
        "graph": [list(edge) for edge in model.graph()],
        "topological_order": list(model.topological_order()),
    }


def verify_intervention(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
    expected: Any,
) -> Dict[str, Any]:
    """Independently recompute an intervention result and compare it."""
    errors: List[str] = []
    actual: Any = None
    try:
        world = model.evaluate(exogenous=exogenous, interventions=interventions)
        actual = world.get(query)
        if query not in world:
            errors.append(f"query {query!r} is not in the model")
    except CausalModelError as exc:
        errors.append(f"invalid intervention: {exc}")
    verified = not errors and actual == expected
    if actual != expected:
        errors.append(
            f"intervention result mismatch: expected {expected!r}, got {actual!r}"
        )
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "expected": expected,
        "actual": actual,
        "model_hash": model.hash(),
    }


def verify_counterfactual(
    model: CausalModel,
    observations: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
    expected_values: Sequence[Any],
    limit: int = 1_000_000,
) -> Dict[str, Any]:
    """Independently recompute a counterfactual result and compare it."""
    errors: List[str] = []
    actual_values: List[Any] = []
    try:
        result = model.counterfactual(
            observations=observations,
            interventions=interventions,
            query=query,
            limit=limit,
        )
        actual_values = list(result["values"])
    except CausalModelError as exc:
        errors.append(f"invalid counterfactual: {exc}")
    actual = sorted(repr(value) for value in actual_values)
    expected = sorted(repr(value) for value in expected_values)
    if actual != expected:
        errors.append(
            f"counterfactual result mismatch: expected {expected}, got {actual}"
        )
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "expected_values": list(expected_values),
        "actual_values": actual_values,
        "model_hash": model.hash(),
    }


def _normalize_causes(causes: Sequence[Mapping[str, Any]]) -> List[Any]:
    normalized = []
    for cause in causes:
        normalized.append(
            (
                tuple(cause.get("variables", [])),
                tuple(repr(value) for value in cause.get("values", [])),
            )
        )
    return sorted(normalized)


def verify_actual_causes(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    expected_causes: Sequence[Mapping[str, Any]],
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Independently recompute minimal actual causes and compare them."""
    errors: List[str] = []
    actual_causes_normalized: List[Any] = []
    try:
        result = actual_causes(
            model,
            exogenous,
            outcome_variable,
            outcome_value,
            max_worlds=max_worlds,
        )
        actual_causes_normalized = _normalize_causes(
            [cause.as_dict() for cause in result.causes]
        )
    except CausalModelError as exc:
        errors.append(f"cannot recompute actual causes: {exc}")
    claimed = _normalize_causes(expected_causes)
    if actual_causes_normalized != claimed:
        errors.append("actual causes mismatch")
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "expected_causes": claimed,
        "actual_causes": actual_causes_normalized,
        "model_hash": model.hash(),
    }


def verify_responsibility(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    expected_responsibility: Mapping[str, float],
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Independently recompute per-variable responsibility and compare it."""
    errors: List[str] = []
    result = actual_causes(
        model,
        exogenous,
        outcome_variable,
        outcome_value,
        max_worlds=max_worlds,
    )
    recomputed = {
        variable: causal_responsibility(
            model,
            exogenous,
            outcome_variable,
            outcome_value,
            variable,
            causes=result.causes,
        )
        for variable in sorted(model.variables)
    }
    checks = {
        variable: abs(float(expected_responsibility.get(variable, -1)) - value)
        < 1e-9
        for variable, value in recomputed.items()
    }
    if not all(checks.values()):
        errors.append("responsibility values mismatch")
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "expected": dict(expected_responsibility),
        "actual": recomputed,
        "checks": checks,
        "model_hash": model.hash(),
    }


def verify_blame(
    model: CausalModel,
    prior: Sequence[tuple],
    outcome_variable: str,
    outcome_value: Any,
    variable: str,
    expected_blame: float,
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Independently recompute blame for an explicit epistemic state."""
    errors: List[str] = []
    try:
        result = blame(
            model,
            prior,
            outcome_variable,
            outcome_value,
            variable,
            max_worlds=max_worlds,
        )
        actual = result["blame"]
    except (CausalModelError, ValueError) as exc:
        errors.append(f"cannot recompute blame: {exc}")
        actual = None
    if actual is None or abs(actual - float(expected_blame)) > 1e-9:
        errors.append(
            f"blame mismatch: expected {expected_blame!r}, got {actual!r}"
        )
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "expected": float(expected_blame),
        "actual": actual,
        "model_hash": model.hash(),
    }


def verify_causal_explanation(
    model: CausalModel,
    explanation: Mapping[str, Any],
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}

    model_check = verify_model(model)
    checks["model_valid"] = model_check["valid"]
    if not model_check["valid"]:
        errors.append("model is invalid: " + "; ".join(model_check["issues"]))

    claimed_hash = explanation.get("model_hash")
    checks["model_hash_present"] = claimed_hash is not None
    checks["model_hash_matches"] = claimed_hash == model.hash()
    if claimed_hash is not None and claimed_hash != model.hash():
        errors.append("model hash mismatch")

    claimed_graph = explanation.get("graph")
    if claimed_graph is not None:
        actual_graph = [list(edge) for edge in model.graph()]
        checks["graph_matches"] = claimed_graph == actual_graph
        if claimed_graph != actual_graph:
            errors.append("causal graph mismatch")

    exogenous = explanation.get("exogenous", {})
    try:
        actual_world = model.evaluate(exogenous=exogenous)
    except CausalModelError as exc:
        errors.append(f"cannot evaluate model: {exc}")
        actual_world = {}

    outcome_variable = explanation.get("outcome_variable")
    outcome_value = explanation.get("outcome_value")
    if outcome_variable is None:
        errors.append("explanation has no outcome variable")
    elif outcome_variable not in model.variables:
        errors.append("outcome variable is not in the model")
    else:
        if outcome_value is None:
            outcome_value = actual_world.get(outcome_variable)
        checks["outcome_in_actual_world"] = (
            actual_world.get(outcome_variable) == outcome_value
        )
        if actual_world.get(outcome_variable) != outcome_value:
            errors.append("outcome is not true in the claimed actual world")

    interventions = explanation.get("interventions")
    claimed_intervention_value = explanation.get("intervention_value")
    if interventions is not None and outcome_variable is not None:
        try:
            intervened_world = model.evaluate(
                exogenous=exogenous, interventions=interventions
            )
            checks["intervention_recomputed"] = True
            checks["intervention_value_matches"] = (
                intervened_world.get(outcome_variable)
                == claimed_intervention_value
            )
            if (
                intervened_world.get(outcome_variable)
                != claimed_intervention_value
            ):
                errors.append("intervention result mismatch")
        except CausalModelError as exc:
            errors.append(f"invalid intervention: {exc}")

    counterfactual = explanation.get("counterfactual")
    if counterfactual is not None:
        try:
            result = model.counterfactual(
                observations=counterfactual.get("observations", {}),
                interventions=counterfactual.get("interventions", {}),
                query=counterfactual.get("query"),
            )
            actual_values = sorted(repr(v) for v in result["values"])
            claimed_values = sorted(
                repr(v) for v in counterfactual.get("values", [])
            )
            checks["counterfactual_matches"] = actual_values == claimed_values
            if actual_values != claimed_values:
                errors.append("counterfactual result mismatch")
        except CausalModelError as exc:
            errors.append(f"invalid counterfactual: {exc}")

    claimed_causes = explanation.get("causes")
    recomputed_causes = None
    if claimed_causes is not None and outcome_variable is not None:
        try:
            result = actual_causes(
                model,
                exogenous,
                outcome_variable,
                outcome_value,
                max_worlds=explanation.get("max_worlds", 200_000),
                variant=explanation.get("variant", "original"),
                exclude_outcome=explanation.get("exclude_outcome", True),
            )
            recomputed_causes = result.causes
            actual_causes_normalized = _normalize_causes(
                [cause.as_dict() for cause in result.causes]
            )
            claimed_causes_normalized = _normalize_causes(claimed_causes)
            checks["causes_match"] = (
                actual_causes_normalized == claimed_causes_normalized
            )
            if actual_causes_normalized != claimed_causes_normalized:
                errors.append("actual causes mismatch")
            checks["causes_evaluations"] = result.evaluations
            if all("witness_changes" in cause for cause in claimed_causes):
                actual_changes = sorted(
                    cause.witness_changes for cause in result.causes
                )
                claimed_changes = sorted(
                    int(cause["witness_changes"]) for cause in claimed_causes
                )
                checks["witness_changes_match"] = actual_changes == claimed_changes
                if actual_changes != claimed_changes:
                    errors.append("witness change counts mismatch")
        except Exception as exc:
            errors.append(f"cannot recompute actual causes: {exc}")

    # Independent positive-witness check: verify each claimed cause directly
    # against the model without trusting the production cause search (H05).
    independent_witness_checks: List[bool] = []
    for cause in claimed_causes or []:
        if "witness_variables" not in cause or "alternative_values" not in cause:
            continue
        witness_changes = int(cause.get("witness_changes", 0))
        certificate = {
            "model_hash": explanation.get("model_hash"),
            "exogenous": exogenous,
            "outcome_variable": outcome_variable,
            "outcome_value": outcome_value,
            "variant": explanation.get("variant", "original"),
            "exclude_outcome": explanation.get("exclude_outcome", True),
            "cause": {
                "variables": cause.get("variables", []),
                "values": cause.get("values", []),
            },
            "alternative_values": cause.get("alternative_values", []),
            "witness": {
                "variables": cause.get("witness_variables", []),
                "values": cause.get("witness_values", []),
            },
            "witness_changes": witness_changes,
            "responsibility": 1.0 / (witness_changes + 1),
        }
        witness_result = verify_cause_certificate(model, certificate)
        independent_witness_checks.append(witness_result["verified"])
        if not witness_result["verified"]:
            errors.append(
                "claimed cause witness failed independent verification: "
                + "; ".join(witness_result["errors"])
            )
    checks["cause_witnesses_independently_verified"] = independent_witness_checks

    claimed_cause_responsibility = explanation.get("cause_responsibility")
    if claimed_cause_responsibility is not None and recomputed_causes is not None:
        recomputed = {
            ",".join(cause.variables): cause_responsibility(cause)
            for cause in recomputed_causes
        }
        checks["cause_responsibility_matches"] = {
            key: abs(float(claimed_cause_responsibility.get(key, -1)) - value)
            < 1e-9
            for key, value in recomputed.items()
        }
        if not all(checks["cause_responsibility_matches"].values()):
            errors.append("cause responsibility values mismatch")

    claimed_responsibility = explanation.get("responsibility")
    if claimed_responsibility is not None and outcome_variable is not None:
        try:
            result = actual_causes(
                model,
                exogenous,
                outcome_variable,
                outcome_value,
                max_worlds=explanation.get("max_worlds", 200_000),
                variant=explanation.get("variant", "original"),
                exclude_outcome=explanation.get("exclude_outcome", True),
            )
            recomputed = {
                variable: causal_responsibility(
                    model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                    variable,
                    causes=result.causes,
                )
                for variable in sorted(model.variables)
            }
            checks["responsibility_matches"] = {
                key: abs(float(claimed_responsibility.get(key, -1)) - value) < 1e-9
                for key, value in recomputed.items()
            }
            if not all(checks["responsibility_matches"].values()):
                errors.append("responsibility values mismatch")
        except Exception as exc:
            errors.append(f"cannot recompute responsibility: {exc}")

    claimed_blame = explanation.get("blame")
    if claimed_blame is not None:
        prior = explanation.get("blame_prior")
        if prior is None:
            errors.append("blame claimed without a prior")
        else:
            for variable, expected in claimed_blame.items():
                try:
                    actual = blame(
                        model,
                        [
                            (entry["exogenous"], entry["probability"])
                            for entry in prior
                        ],
                        outcome_variable,
                        outcome_value,
                        variable,
                        max_worlds=explanation.get("max_worlds", 200_000),
                    )["blame"]
                except (CausalModelError, ValueError) as exc:
                    errors.append(f"cannot recompute blame: {exc}")
                    break
                if abs(float(expected) - actual) > 1e-9:
                    errors.append(f"blame mismatch for {variable}")
                    break
            checks["blame_recomputed"] = True

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "checks": checks,
        "model": model_check,
    }
