## @file verification.py
## @brief Independent verification of decision records and explanations.

"""Decision verification (Phase VI-B §11).

Verification distinguishes:

- **structural validity** — the record is well formed and internally consistent;
- **criteria correctness** — the recorded criteria are recomputed from the
  reasoning results and the caller-supplied inputs;
- **policy conformance** — the selected action (or abstention) is the outcome of
  the declared policy *identifier and version* on the declared candidate set;
- **admissibility** — the selected action is feasible and was actually evaluated;
- **optimality** — the selected action is the policy's optimum, which can only be
  claimed when all required alternatives were evaluated.

A decision-policy *presence* check is not a policy-conformance check.  A selected
action being admissible does not establish that it is optimal.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .engine import Decision, DecisionCriteria
from .policies import (
    SelectionContext,
    dominates,
    get_policy,
    policy_identifiers,
    policy_metadata,
)


@dataclass(frozen=True)
class _EvalView:
    """Minimal view of a candidate evaluation used for policy re-selection."""

    action_id: str
    criteria: DecisionCriteria
    feasible: bool = True
    outcome_improvement: Optional[float] = None
    argumentative_status: str = "UNAVAILABLE"
    rejection_reason: Optional[str] = None


def _criteria(data: Mapping[str, Any]) -> DecisionCriteria:
    return DecisionCriteria(
        violations=int(data.get("violations", 0)),
        activated=int(data.get("activated", 0)),
        authority=float(data.get("authority", 0.0)),
        risk=float(data.get("risk", 0.0)),
    )


def _frontier_from(criteria_by_id: Mapping[str, DecisionCriteria]) -> List[str]:
    ids = sorted(criteria_by_id)
    return [
        action_id
        for action_id in ids
        if not any(
            dominates(criteria_by_id[other], criteria_by_id[action_id])
            for other in ids
            if other != action_id
        )
    ]


def _recompute_criteria(
    decision: Decision,
    stakeholder_authority: Optional[Mapping[str, float]],
    risk: Optional[Mapping[str, float]],
) -> Optional[DecisionCriteria]:
    if decision.selected_result is None or decision.selected is None:
        return None
    result = decision.selected_result
    authority_map = dict(stakeholder_authority or {})
    authority = sum(
        authority_map.get(status.stakeholder, 0.0)
        for status in result.activated
    )
    risk_map = dict(risk or {})
    return DecisionCriteria(
        violations=len(result.violations),
        activated=len(result.activated),
        authority=authority,
        risk=float(risk_map.get(decision.selected.action_id, 0.0)),
    )


def _eval_views_from_payload(payload: Mapping[str, Any]) -> List[_EvalView]:
    views: List[_EvalView] = []
    for item in payload.get("evaluations", []) or []:
        if not isinstance(item, Mapping):
            continue
        criteria_data = item.get("criteria") or item
        views.append(
            _EvalView(
                action_id=str(item.get("action_id")),
                criteria=_criteria(criteria_data),
                feasible=bool(item.get("feasible", True)),
                outcome_improvement=item.get("outcome_improvement"),
                argumentative_status=str(
                    item.get("argumentative_status", "UNAVAILABLE")
                ),
                rejection_reason=item.get("rejection_reason"),
            )
        )
    return views


def verify_decision(
    decision: Decision,
    *,
    stakeholder_authority: Optional[Mapping[str, float]] = None,
    risk: Optional[Mapping[str, float]] = None,
) -> Dict[str, Any]:
    """Verify a :class:`Decision` against its declared policy and inputs."""
    errors: List[str] = []
    checks: Dict[str, Any] = {}

    # Structural validity.
    checks["has_policy"] = bool(decision.policy)
    checks["policy_known"] = decision.policy in policy_identifiers()
    if not checks["policy_known"]:
        errors.append(f"unknown decision policy {decision.policy!r}")
    if decision.abstained:
        checks["abstained_has_no_selected"] = decision.selected is None
        if decision.selected is not None:
            errors.append("abstained decision carries a selected action")
    else:
        checks["selected_present"] = decision.selected is not None
        checks["selected_criteria_present"] = decision.selected_criteria is not None
        if decision.selected is None:
            errors.append("non-abstained decision has no selected action")
        if decision.selected_criteria is None:
            errors.append("non-abstained decision has no selected criteria")

    metadata = None
    if checks["policy_known"]:
        metadata = policy_metadata(decision.policy)
        checks["policy_version_matches"] = (
            str(decision.policy_version) == metadata.version
        )
        if not checks["policy_version_matches"]:
            errors.append(
                f"policy version mismatch: record {decision.policy_version!r}, "
                f"declared {metadata.version!r}"
            )

    # Criteria recomputation.
    if decision.selected_criteria is not None and decision.selected_result is not None:
        recomputed = _recompute_criteria(decision, stakeholder_authority, risk)
        if recomputed is not None:
            checks["criteria_match"] = (
                recomputed.to_dict() == decision.selected_criteria.to_dict()
            )
            checks["recomputed_criteria"] = recomputed.to_dict()
            if not checks["criteria_match"]:
                errors.append(
                    "recorded criteria do not match the reasoning results"
                )

    # Frontier recomputation from the ranked candidates.
    ranked_criteria = {
        candidate.action_id: criteria
        for candidate, _, criteria in decision.ranked
    }
    if ranked_criteria:
        recomputed_frontier = _frontier_from(ranked_criteria)
        checks["frontier_matches"] = sorted(recomputed_frontier) == sorted(
            decision.pareto_frontier
        )
        checks["recomputed_frontier"] = recomputed_frontier
        if not checks["frontier_matches"]:
            errors.append(
                "recorded Pareto frontier does not match the ranked criteria"
            )

    # Admissibility.
    feasible_ids = {
        candidate.action_id for candidate, _, _ in decision.ranked
    }
    if decision.selected is not None:
        checks["selected_is_feasible"] = (
            decision.selected.action_id in feasible_ids
        )
        if not checks["selected_is_feasible"]:
            errors.append("selected action was not a feasible candidate")

    # Policy conformance by re-running the declared policy.
    conformance: Optional[bool] = None
    if checks["policy_known"]:
        if decision.evaluations:
            views = [
                _EvalView(
                    action_id=evaluation.action_id,
                    criteria=evaluation.criteria,
                    feasible=evaluation.feasible,
                    outcome_improvement=evaluation.outcome_improvement,
                    argumentative_status=evaluation.argumentative_status,
                    rejection_reason=evaluation.rejection_reason,
                )
                for evaluation in decision.evaluations
            ]
        else:
            views = [
                _EvalView(
                    action_id=candidate.action_id,
                    criteria=criteria,
                    feasible=True,
                )
                for candidate, _, criteria in decision.ranked
            ]
        if views:
            feasible_views = [view for view in views if view.feasible]
            frontier = _frontier_from(
                {view.action_id: view.criteria for view in feasible_views}
            )
            ranked_ids = tuple(
                candidate.action_id for candidate, _, _ in decision.ranked
            )
            context = SelectionContext(
                evaluations=tuple(views),
                frontier=tuple(frontier),
                ranked_ids=ranked_ids,
                criteria_order=("violations (min)", "risk (min)", "authority (max)", "activated (max)"),
            )
            try:
                outcome = get_policy(decision.policy).select(context)
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                errors.append(f"policy re-selection failed: {exc}")
                outcome = None
            if outcome is not None:
                conformance = (
                    outcome.selected_id
                    == (
                        decision.selected.action_id
                        if decision.selected is not None
                        else None
                    )
                    and outcome.abstained == decision.abstained
                )
                checks["policy_conformance"] = conformance
                checks["policy_expected_selection"] = outcome.selected_id
                checks["policy_expected_abstained"] = outcome.abstained
                if not conformance:
                    errors.append(
                        "the recorded selection is not the outcome of the "
                        "declared policy on the recorded candidates"
                    )
        else:
            checks["policy_conformance"] = None

    # Optimality requires all alternatives to have been evaluated.
    if decision.evaluations:
        evaluated_count = len(decision.evaluations)
        checks["all_candidates_evaluated"] = evaluated_count >= len(
            decision.ranked
        )
        optimal = bool(conformance) and checks["all_candidates_evaluated"]
    else:
        checks["all_candidates_evaluated"] = False
        optimal = None
    checks["optimal_under_declared_policy"] = optimal

    structural_ok = not any(
        error
        for error in errors
        if error.startswith(("unknown decision policy", "abstained decision", "non-abstained"))
    )
    criteria_ok = checks.get("criteria_match")
    taxonomy = {
        "structural_validity": "PASS" if structural_ok else "FAIL",
        "content_integrity": "NOT_APPLICABLE",
        "semantic_correctness": (
            "PASS"
            if criteria_ok is True and checks.get("frontier_matches") is True
            else ("FAIL" if criteria_ok is False or checks.get("frontier_matches") is False else "UNKNOWN")
        ),
        "policy_conformance": (
            "PASS" if conformance is True else ("FAIL" if conformance is False else "UNKNOWN")
        ),
        "admissibility": (
            "PASS" if checks.get("selected_is_feasible") is True else (
                "NOT_APPLICABLE" if decision.abstained else "FAIL"
            )
        ),
        "optimality": (
            "PASS" if optimal is True else ("FAIL" if optimal is False else "UNKNOWN")
        ),
        "search_completeness": (
            "COMPLETE" if checks.get("all_candidates_evaluated") else "UNKNOWN"
        ),
        "empirical_validity": "NOT_ASSESSED",
        "verification_methods": [
            "structural_validation",
            "production_recomputation",
            "policy_reapplication",
        ],
    }
    return {
        "valid": not errors,
        "verified": not errors,
        "admissible": checks.get("selected_is_feasible") is True,
        "optimal": optimal,
        "policy_conformance": conformance,
        "checks": checks,
        "errors": errors,
        "taxonomy": taxonomy,
        "witness": {
            "policy": decision.policy,
            "policy_version": decision.policy_version,
            "policy_parameters": dict(decision.policy_parameters),
            "selected": (
                decision.selected.action_id
                if decision.selected is not None
                else None
            ),
            "selected_criteria": (
                decision.selected_criteria.to_dict()
                if decision.selected_criteria is not None
                else None
            ),
            "pareto_frontier": list(decision.pareto_frontier),
            "ranked_ids": [
                candidate.action_id for candidate, _, _ in decision.ranked
            ],
        },
    }


def verify_decision_payload(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Verify a serialised decision explanation payload.

    This is a policy-conformance check on the recorded data only.  It does not
    re-run causal or normative reasoning; it establishes whether the recorded
    selection follows the declared policy on the recorded candidates, and it
    explicitly reports when that cannot be established.
    """
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    policy = str(payload.get("policy", ""))
    checks["has_policy"] = bool(policy)
    checks["policy_known"] = policy in policy_identifiers()
    if not checks["has_policy"]:
        errors.append("decision payload has no policy")
    if checks["policy_known"]:
        metadata = policy_metadata(policy)
        recorded_version = str(payload.get("policy_version", metadata.version))
        checks["policy_version_matches"] = recorded_version == metadata.version
        if not checks["policy_version_matches"]:
            errors.append("decision payload policy version mismatch")
    else:
        if checks["has_policy"]:
            errors.append(f"unknown decision policy {policy!r}")

    ranked = payload.get("ranked", []) or []
    criteria_by_id = {
        str(item.get("action_id")): _criteria(item.get("criteria", {}))
        for item in ranked
        if isinstance(item, Mapping)
    }
    if criteria_by_id:
        recomputed = _frontier_from(criteria_by_id)
        checks["frontier_matches"] = sorted(recomputed) == sorted(
            payload.get("pareto_frontier", []) or []
        )
        checks["recomputed_frontier"] = recomputed
        if not checks["frontier_matches"]:
            errors.append("decision payload Pareto frontier is inconsistent")

    selected = payload.get("selected")
    abstained = bool(payload.get("abstained", False))
    conformance: Optional[bool] = None
    views = _eval_views_from_payload(payload)
    if checks["policy_known"] and views:
        feasible_views = [view for view in views if view.feasible]
        frontier = _frontier_from(
            {view.action_id: view.criteria for view in feasible_views}
        )
        context = SelectionContext(
            evaluations=tuple(views),
            frontier=tuple(frontier),
            ranked_ids=tuple(view.action_id for view in feasible_views),
            criteria_order=("violations (min)", "risk (min)", "authority (max)", "activated (max)"),
        )
        try:
            outcome = get_policy(policy).select(context)
        except Exception as exc:  # noqa: BLE001 - report, do not hide
            errors.append(f"policy re-selection failed: {exc}")
            outcome = None
        if outcome is not None:
            conformance = outcome.selected_id == selected and outcome.abstained == abstained
            checks["policy_conformance"] = conformance
            checks["policy_expected_selection"] = outcome.selected_id
            if not conformance:
                errors.append(
                    "recorded selection does not follow the declared policy"
                )
    elif checks["policy_known"]:
        # Historical payloads may not carry per-candidate evaluations.  For the
        # historical policies a partial conformance check is still possible.
        if policy == "abstain":
            conformance = abstained
        elif policy == "pareto_unique":
            frontier = payload.get("pareto_frontier", []) or []
            conformance = (
                (selected is not None and len(frontier) == 1 and frontier[0] == selected)
                or (selected is None and len(frontier) != 1)
            )
        elif policy == "lexicographic" and ranked:
            conformance = selected == ranked[0].get("action_id")
        checks["policy_conformance"] = conformance
        if conformance is False:
            errors.append(
                "recorded selection does not follow the declared policy"
            )

    taxonomy = {
        "structural_validity": "PASS" if checks.get("has_policy") else "FAIL",
        "content_integrity": "NOT_APPLICABLE",
        "semantic_correctness": (
            "PASS" if checks.get("frontier_matches") is True else (
                "FAIL" if checks.get("frontier_matches") is False else "UNKNOWN"
            )
        ),
        "policy_conformance": (
            "PASS" if conformance is True else ("FAIL" if conformance is False else "UNKNOWN")
        ),
        "optimality": (
            "PASS" if conformance is True and bool(views) else "UNKNOWN"
        ),
        "search_completeness": "COMPLETE" if views else "UNKNOWN",
        "empirical_validity": "NOT_ASSESSED",
        "verification_methods": ["structural_validation", "policy_reapplication"],
    }
    return {
        "valid": not errors,
        "verified": not errors,
        "checks": checks,
        "errors": errors,
        "taxonomy": taxonomy,
        "witness": {
            "policy": policy,
            "selected": selected,
            "pareto_frontier": list(payload.get("pareto_frontier", []) or []),
            "ranked_ids": [item.get("action_id") for item in ranked],
        },
    }
