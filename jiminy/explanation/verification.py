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

from ..aspic.explanations import theory_hash
from ..causal.certificates import verify_causes_complete
from ..causal.verification import verify_causal_explanation
from .schema import (
    CompletenessStatus,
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


def _verify_argumentative(
    theory: Any, explanation: Explanation
) -> Dict[str, Any]:
    """Verify an argumentative record directly against the ASPIC+ theory.

    This is the built-in semantic verifier: it does not require the caller to
    supply a callback.  It recomputes the arguments, attacks, defeats and
    acceptance from the theory and checks the claimed structure.  The
    ``theory_hash`` is checked when the record carries one.
    """
    errors: list[str] = []
    checks: Dict[str, Any] = {}
    try:
        arguments = theory.build_arguments()
        attacks = theory.attacks(arguments)
        defeats = theory.defeats(arguments, attacks=attacks)
    except Exception as exc:  # noqa: BLE001 - report, do not hide
        return {
            "valid": False,
            "status": VerificationStatus.FAILED.value,
            "checks": {"theory_recomputed": False},
            "errors": [f"cannot recompute theory state: {exc}"],
        }
    checks["theory_recomputed"] = True

    claimed_hash = explanation.provenance.get("theory_hash") or explanation.payload.get(
        "theory_hash"
    )
    checks["theory_hash_present"] = claimed_hash is not None
    if claimed_hash is not None:
        checks["theory_hash_matches"] = claimed_hash == theory_hash(theory)
        if not checks["theory_hash_matches"]:
            errors.append("theory hash mismatch")

    arguments_by_id = {argument.id: argument for argument in arguments}
    claimed_ids = list(explanation.payload.get("argument_ids", []))
    unknown = [argument_id for argument_id in claimed_ids if argument_id not in arguments_by_id]
    checks["argument_ids_exist"] = not unknown
    if unknown:
        errors.append(f"unknown argument id(s): {unknown}")

    actual_attacks = {
        (attack.attacker.id, attack.target.id, attack.kind): attack.id
        for attack in attacks
    }
    for attack in explanation.payload.get("attacks", []):
        key = (
            str(attack.get("attacker")),
            str(attack.get("target")),
            attack.get("kind"),
        )
        checks[f"attack_exists:{key}"] = key in actual_attacks
        if key not in actual_attacks:
            errors.append(f"claimed attack {key} is not produced by the theory")
        elif attack.get("id") is not None and actual_attacks[key] != attack.get("id"):
            checks[f"attack_id_matches:{key}"] = False
            errors.append(f"attack id mismatch for {key}")

    actual_defeats = {
        (defeat.attack.attacker.id, defeat.attack.target.id, defeat.reason): defeat.id
        for defeat in defeats
    }
    for defeat in explanation.payload.get("defeats", []):
        key = (
            str(defeat.get("attacker")),
            str(defeat.get("target")),
            defeat.get("reason"),
        )
        checks[f"defeat_exists:{key}"] = key in actual_defeats
        if key not in actual_defeats:
            errors.append(f"claimed defeat {key} is not produced by the theory")

    semantics = (
        (explanation.payload.get("acceptance") or {}).get("semantics")
        or explanation.payload.get("semantics")
        or "grounded"
    )
    try:
        acceptance = theory.acceptance(
            semantics,
            arguments=arguments,
            defeats=defeats,
            backend="reference",
        )
    except Exception as exc:  # noqa: BLE001 - report, do not hide
        errors.append(f"cannot recompute acceptance under {semantics!r}: {exc}")
        acceptance = None

    if acceptance is not None:
        actual_extensions = sorted(
            sorted(argument.id for argument in extension)
            for extension in acceptance.extensions
        )
        claimed_extensions = sorted(
            sorted(str(item) for item in extension)
            for extension in explanation.payload.get("extensions", [])
        )
        checks["extensions_match"] = claimed_extensions == actual_extensions
        if not checks["extensions_match"]:
            errors.append("claimed extensions do not match the theory")

        claimed_acceptance = explanation.payload.get("acceptance") or {}
        actual_skeptical = sorted(
            str(conclusion) for conclusion in acceptance.skeptical_conclusions
        )
        claimed_skeptical = sorted(
            str(conclusion)
            for conclusion in claimed_acceptance.get("skeptical_conclusions", [])
        )
        checks["skeptical_conclusions_match"] = claimed_skeptical == actual_skeptical
        if not checks["skeptical_conclusions_match"]:
            errors.append("claimed skeptical conclusions do not match the theory")

    verified = not errors
    return {
        "valid": verified,
        "status": (
            VerificationStatus.VERIFIED.value
            if verified
            else VerificationStatus.FAILED.value
        ),
        "checks": checks,
        "errors": errors,
    }


def _verify_counterfactual(
    model: Any, explanation: Explanation
) -> Dict[str, Any]:
    """Verify a counterfactual record by recomputing it from the model."""
    errors: list[str] = []
    checks: Dict[str, Any] = {}
    payload = explanation.payload
    query = payload.get("query")
    observations = dict(payload.get("observations") or {})
    interventions = dict(payload.get("interventions") or {})
    claimed_values = sorted(repr(value) for value in payload.get("values", []))
    try:
        result = model.counterfactual(
            observations=observations,
            interventions=interventions,
            query=query,
        )
    except Exception as exc:  # noqa: BLE001 - report, do not hide
        return {
            "valid": False,
            "status": VerificationStatus.FAILED.value,
            "checks": {"counterfactual_recomputed": False},
            "errors": [f"cannot recompute counterfactual: {exc}"],
        }
    checks["counterfactual_recomputed"] = True
    actual_values = sorted(repr(value) for value in result["values"])
    checks["values_match"] = claimed_values == actual_values
    if not checks["values_match"]:
        errors.append(
            f"counterfactual values mismatch: claimed {claimed_values}, "
            f"recomputed {actual_values}"
        )
    checks["unique_matches"] = bool(payload.get("unique")) == bool(result["unique"])
    if not checks["unique_matches"]:
        errors.append("counterfactual uniqueness flag mismatch")
    verified = not errors
    return {
        "valid": verified,
        "status": (
            VerificationStatus.VERIFIED.value
            if verified
            else VerificationStatus.FAILED.value
        ),
        "checks": checks,
        "errors": errors,
    }


def assess_completeness(
    explanation: Explanation,
    *,
    model: Any = None,
    theory: Any = None,
    max_evaluations: int = 200_000,
) -> Dict[str, Any]:
    """Assess explanation completeness explicitly.

    Completeness is never inferred from the record's own field.  For causal
    explanations it is established only by bounded exhaustive recomputation of
    the minimal cause set; otherwise it is reported as partial or unknown.
    """
    checks: Dict[str, Any] = {}
    errors: list[str] = []
    status = CompletenessStatus.UNKNOWN.value
    method = "not_assessed"

    if explanation.explanation_type is ExplanationType.CAUSAL:
        if model is None:
            method = "no_model_supplied"
        else:
            payload = explanation.payload
            try:
                result = verify_causes_complete(
                    model,
                    dict(explanation.context),
                    payload.get("outcome_variable"),
                    payload.get("outcome_value"),
                    list(payload.get("causes", [])),
                    max_evaluations=max_evaluations,
                )
                checks["causal_completeness"] = bool(result["verified"])
                method = "bounded_exhaustive_recomputation"
                status = (
                    CompletenessStatus.COMPLETE.value
                    if result["verified"]
                    else CompletenessStatus.PARTIAL.value
                )
                if not result["verified"]:
                    errors.extend(result.get("errors", []))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                method = "bounded_exhaustive_recomputation_failed"
                status = CompletenessStatus.UNKNOWN.value
                errors.append(f"completeness check failed: {exc}")
    elif explanation.explanation_type is ExplanationType.COUNTERFACTUAL:
        checks["unique"] = bool(explanation.payload.get("unique"))
        method = "uniqueness_flag"
        status = (
            CompletenessStatus.COMPLETE.value
            if checks["unique"]
            else CompletenessStatus.PARTIAL.value
        )
    elif explanation.explanation_type is ExplanationType.ARGUMENTATIVE:
        if theory is None:
            method = "no_theory_supplied"
        else:
            try:
                all_arguments = theory.build_arguments()
                all_ids = sorted(argument.id for argument in all_arguments)
                claimed_ids = sorted(
                    str(argument_id)
                    for argument_id in explanation.payload.get("argument_ids", [])
                )
                checks["argument_set_complete"] = claimed_ids == all_ids
                method = "argument_set_comparison"
                status = (
                    CompletenessStatus.COMPLETE.value
                    if checks["argument_set_complete"]
                    else CompletenessStatus.PARTIAL.value
                )
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                method = "argument_set_comparison_failed"
                status = CompletenessStatus.UNKNOWN.value
                errors.append(f"argument-set comparison failed: {exc}")
    elif explanation.explanation_type is ExplanationType.DECISION:
        method = "caller_supplied_policy"
        status = CompletenessStatus.PARTIAL.value
    elif explanation.explanation_type is ExplanationType.NORMATIVE:
        method = "jiminy_semantics"
        status = CompletenessStatus.PARTIAL.value
    else:
        method = "not_applicable"
        status = CompletenessStatus.UNKNOWN.value

    return {
        "completeness_status": status,
        "method": method,
        "checks": checks,
        "errors": errors,
    }


def apply_verification(
    explanation: Explanation, report: Mapping[str, Any]
) -> Explanation:
    """Propagate a verification/completeness report onto the record.

    This never invents a status: it copies the status produced by the verifier
    (or completeness assessment) and records a short summary in provenance.
    """
    status = report.get("status") or report.get("verification_status")
    if status:
        explanation.verification_status = str(status).upper()
    completeness = report.get("completeness_status")
    if completeness:
        explanation.completeness_status = str(completeness).upper()
    explanation.provenance["last_verification"] = {
        "status": explanation.verification_status,
        "completeness_status": explanation.completeness_status,
        "valid": report.get("valid"),
        "method": report.get("method"),
    }
    explanation.validate()
    return explanation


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
        if model is not None:
            result = _verify_counterfactual(model, explanation)
            checks["counterfactual_semantics"] = bool(result["valid"])
            semantic_checked = True
            if not result["valid"]:
                errors.extend(result.get("errors", []))
    elif explanation.explanation_type is ExplanationType.ARGUMENTATIVE:
        checks["attacks_and_defeats_are_separate"] = (
            "attacks" in explanation.payload and "defeats" in explanation.payload
        )
        if theory is not None:
            result = _verify_argumentative(theory, explanation)
            checks["argumentative_semantics"] = bool(result["valid"])
            semantic_checked = True
            if not result["valid"]:
                errors.extend(result.get("errors", []))
        elif semantic_verifier is not None:
            result = semantic_verifier(explanation)
            checks["argumentative_semantics"] = bool(result.get("valid", False))
            semantic_checked = True
            if not result.get("valid", False):
                errors.extend(result.get("errors", []))
    elif explanation.explanation_type is ExplanationType.DECISION:
        checks["payload_has_policy"] = bool(explanation.payload.get("policy"))
        if not checks["payload_has_policy"]:
            errors.append("decision payload has no policy")
        else:
            try:
                from ..decision.verification import verify_decision_payload

                decision_report = verify_decision_payload(explanation.payload)
                checks["decision_policy_conformance"] = decision_report[
                    "checks"
                ].get("policy_conformance")
                checks["decision_taxonomy"] = decision_report["taxonomy"]
                checks["decision_witness"] = decision_report["witness"]
                semantic_checked = True
                if not decision_report["valid"]:
                    errors.extend(decision_report.get("errors", []))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                checks["decision_policy_conformance"] = None
                errors.append(f"decision verification failed: {exc}")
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

    # Explicit verification taxonomy (Phase VI-B §10).  Each dimension is
    # reported independently; a PASS on one does not imply a PASS on another.
    semantic_keys = (
        "causal_semantics",
        "counterfactual_semantics",
        "argumentative_semantics",
        "semantic_verifier",
        "decision_policy_conformance",
    )
    semantic_values = [checks.get(key) for key in semantic_keys if key in checks]
    if any(value is False for value in semantic_values):
        semantic_taxonomy = "FAIL"
    elif semantic_checked and semantic_values and all(
        value is True for value in semantic_values
    ):
        semantic_taxonomy = "PASS"
    elif semantic_checked:
        semantic_taxonomy = "PARTIAL"
    else:
        semantic_taxonomy = "UNKNOWN"

    content_integrity = "UNKNOWN"
    if checks.get("identifier_matches") is False:
        content_integrity = "FAIL"
    elif "answer_hash_matches" in checks:
        content_integrity = (
            "PASS" if checks["answer_hash_matches"] else "FAIL"
        )
    elif checks.get("identifier_matches") is True:
        content_integrity = "PARTIAL"

    decision_taxonomy = checks.get("decision_taxonomy") or {}
    taxonomy = {
        "structural_validity": "PASS" if checks.get("schema_valid") else "FAIL",
        "content_integrity": content_integrity,
        "semantic_correctness": semantic_taxonomy,
        "certificate_validity": "NOT_APPLICABLE",
        "search_completeness": decision_taxonomy.get(
            "search_completeness", "UNKNOWN"
        ),
        "empirical_validity": "NOT_ASSESSED",
        "policy_conformance": (
            "PASS"
            if checks.get("decision_policy_conformance") is True
            else (
                "FAIL"
                if checks.get("decision_policy_conformance") is False
                else "NOT_APPLICABLE"
            )
        ),
        "verification_methods": [
            "structural_validation",
            "content_integrity",
        ]
        + (
            ["independent_positive_witness", "production_recomputation"]
            if "causal_semantics" in checks
            else []
        )
        + (
            ["production_recomputation"]
            if "counterfactual_semantics" in checks
            else []
        )
        + (
            ["production_recomputation"]
            if "argumentative_semantics" in checks
            else []
        )
        + (["policy_reapplication"] if decision_taxonomy else [])
        + (["caller_supplied_semantic_verifier"] if "semantic_verifier" in checks else []),
    }
    return {
        "valid": valid,
        "status": status,
        "checks": checks,
        "errors": errors,
        "taxonomy": taxonomy,
    }
