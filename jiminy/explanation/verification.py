## @file verification.py
## @brief Verification of unified explanation records.

"""Explanation verification (Phase V §4).

Verification is separate from generation.  It checks the envelope structurally,
checks content integrity (deterministic identifier and answer hash), and, when a
model or theory is supplied, delegates to the independent engine verifier.  It
never trusts the ``verification_status`` field of the record.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Mapping, Optional

from ..causal.verification import verify_causal_explanation
from .schema import (
    Explanation,
    ExplanationSchemaError,
    ExplanationType,
    VerificationStatus,
    answer_hash,
    make_explanation_id,
)


def _causal_record(explanation: Explanation) -> Dict[str, Any]:
    payload = explanation.payload
    return {
        "model_hash": payload.get("model_hash"),
        "graph": [
            [mechanism.get("source"), mechanism.get("target")]
            for mechanism in explanation.causal_mechanisms
        ],
        "exogenous": dict(explanation.context),
        "outcome_variable": payload.get("outcome_variable"),
        "outcome_value": payload.get("outcome_value"),
        "causes": list(payload.get("causes", [])),
        "responsibility": dict(payload.get("responsibility", {})),
        "minimal_explanations": list(payload.get("minimal_explanations", [])),
        "actual_world": dict(payload.get("actual_world", {})),
    }


def verify_explanation_record(
    explanation: Explanation,
    *,
    model: Any = None,
    theory: Any = None,
    semantic_verifier: Optional[Callable[[Explanation], Mapping[str, Any]]] = None,
) -> Dict[str, Any]:
    """Verify an explanation record and return a machine-readable report."""
    checks: Dict[str, Any] = {}
    errors: list[str] = []

    try:
        explanation.validate()
    except ExplanationSchemaError as exc:
        return {
            "valid": False,
            "status": VerificationStatus.FAILED.value,
            "checks": {"schema_valid": False},
            "errors": [str(exc)],
        }
    checks["schema_valid"] = True

    seed = str(explanation.provenance.get("id_seed", ""))
    expected_id = make_explanation_id(
        explanation.explanation_type,
        explanation.question,
        explanation.answer,
        seed,
    )
    checks["identifier_matches"] = expected_id == explanation.explanation_id
    if not checks["identifier_matches"]:
        errors.append("explanation identifier does not match its content")

    claimed_answer_hash = explanation.provenance.get("answer_hash")
    if claimed_answer_hash is not None:
        checks["answer_hash_matches"] = (
            claimed_answer_hash == answer_hash(explanation.answer)
        )
        if not checks["answer_hash_matches"]:
            errors.append("answer hash mismatch (content tampered or inconsistent)")

    semantic_checked = False
    if explanation.explanation_type is ExplanationType.CAUSAL:
        checks["payload_has_outcome"] = bool(
            explanation.payload.get("outcome_variable")
        )
        if not checks["payload_has_outcome"]:
            errors.append("causal payload has no outcome variable")
        if model is not None:
            result = verify_causal_explanation(model, _causal_record(explanation))
            checks["causal_semantics"] = bool(result["verified"])
            semantic_checked = True
            if not result["verified"]:
                errors.extend(result.get("errors", []))
    elif explanation.explanation_type is ExplanationType.COUNTERFACTUAL:
        checks["payload_has_query"] = bool(explanation.payload.get("query"))
        if not checks["payload_has_query"]:
            errors.append("counterfactual payload has no query")
    elif explanation.explanation_type is ExplanationType.ARGUMENTATIVE:
        checks["attacks_and_defeats_are_separate"] = (
            "attacks" in explanation.payload and "defeats" in explanation.payload
        )
        if theory is not None and semantic_verifier is not None:
            result = semantic_verifier(explanation)
            checks["argumentative_semantics"] = bool(result.get("valid", False))
            semantic_checked = True
            if not result.get("valid", False):
                errors.extend(result.get("errors", []))
    elif explanation.explanation_type is ExplanationType.DECISION:
        checks["payload_has_policy"] = bool(explanation.payload.get("policy"))
        if not checks["payload_has_policy"]:
            errors.append("decision payload has no policy")
    elif explanation.explanation_type is ExplanationType.NORMATIVE:
        checks["payload_has_norm_statuses"] = "norm_statuses" in explanation.payload
    elif explanation.explanation_type is ExplanationType.ACCOUNTABILITY:
        checks["payload_has_record"] = bool(explanation.payload.get("record"))
    elif explanation.explanation_type is ExplanationType.CONTRASTIVE:
        checks["payload_has_chosen_or_reason"] = bool(
            explanation.payload.get("chosen")
            or explanation.payload.get("reason")
        )

    if semantic_verifier is not None and not semantic_checked:
        result = semantic_verifier(explanation)
        checks["semantic_verifier"] = bool(result.get("valid", False))
        semantic_checked = True
        if not result.get("valid", False):
            errors.extend(result.get("errors", []))

    valid = not errors
    if not valid:
        status = VerificationStatus.FAILED.value
    elif semantic_checked:
        status = VerificationStatus.VERIFIED.value
    else:
        status = VerificationStatus.UNVERIFIED.value
    return {
        "valid": valid,
        "status": status,
        "checks": checks,
        "errors": errors,
    }
