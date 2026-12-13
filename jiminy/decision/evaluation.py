## @file evaluation.py
## @brief Explicit per-candidate evaluation for the decision subsystem.

"""Explicit candidate evaluation (Phase VI-B §4).

Candidate evaluation is deliberately separated from action selection.  A
:class:`CandidateEvaluation` records *what is known about a candidate* before any
policy compares candidates:

- applicability (the intervention is well formed for the model);
- feasibility (hard constraints);
- normative permission, prohibition, obligations and violations;
- argumentative acceptance, rejection or uncertainty (when supplied);
- predicted causal outcome and outcome improvement (when supplied);
- risk (caller supplied);
- stakeholder preference data (authority of activated norms);
- evidence quality and reasoning completeness.

Missing information is represented explicitly as ``UNAVAILABLE`` rather than as
false, zero or an invented default.  A policy that requires missing information
must abstain or report an inconclusive result; it must not silently impute it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Mapping, Optional, Tuple

from ..causal.normative import ActionResult
from .engine import CandidateAction, DecisionCriteria


ARGUMENT_ACCEPTED = "ACCEPTED"
ARGUMENT_REJECTED = "REJECTED"
ARGUMENT_UNCERTAIN = "UNCERTAIN"
ARGUMENT_UNAVAILABLE = "UNAVAILABLE"

EVIDENCE_KNOWN = "KNOWN"
EVIDENCE_UNAVAILABLE = "UNAVAILABLE"

COMPLETENESS_COMPLETE = "COMPLETE"
COMPLETENESS_PARTIAL = "PARTIAL"
COMPLETENESS_UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class CandidateEvaluation:
    """A complete, explicit evaluation of one candidate action."""

    action_id: str
    candidate: CandidateAction
    result: ActionResult
    criteria: DecisionCriteria
    feasible: bool = True
    applicable: bool = True
    normative_permitted: bool = True
    prohibitions: Tuple[str, ...] = ()
    obligations: Tuple[str, ...] = ()
    violations: Tuple[str, ...] = ()
    argumentative_status: str = ARGUMENT_UNAVAILABLE
    predicted_outcome: Optional[Any] = None
    outcome_improvement: Optional[float] = None
    evidence_quality: str = EVIDENCE_KNOWN
    reasoning_completeness: str = COMPLETENESS_COMPLETE
    rejection_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_id": self.action_id,
            "action": dict(self.candidate.interventions),
            "description": self.candidate.description,
            "feasible": self.feasible,
            "applicable": self.applicable,
            "normative_permitted": self.normative_permitted,
            "prohibitions": list(self.prohibitions),
            "obligations": list(self.obligations),
            "violations": list(self.violations),
            "argumentative_status": self.argumentative_status,
            "predicted_outcome": self.predicted_outcome,
            "outcome_improvement": self.outcome_improvement,
            "risk": self.criteria.risk,
            "stakeholder_authority": self.criteria.authority,
            "activated": self.criteria.activated,
            "evidence_quality": self.evidence_quality,
            "reasoning_completeness": self.reasoning_completeness,
            "rejection_reason": self.rejection_reason,
            "criteria": self.criteria.to_dict(),
        }


def _normative_permitted(result: ActionResult) -> bool:
    return not result.violations


def build_candidate_evaluation(
    candidate: CandidateAction,
    result: ActionResult,
    criteria: DecisionCriteria,
    *,
    feasible: bool = True,
    argumentative_status: Optional[Mapping[str, str]] = None,
    predicted_outcome: Optional[Any] = None,
    baseline_outcome: Optional[Any] = None,
    outcome_orientation: str = "lower_is_better",
    evidence_quality: Optional[Mapping[str, str]] = None,
    reasoning_completeness: Optional[str] = None,
    rejection_reason: Optional[str] = None,
) -> CandidateEvaluation:
    """Build an explicit evaluation from a causal/normative result.

    ``argumentative_status`` maps ``action_id -> status``.  An absent entry is
    recorded as ``UNAVAILABLE``; it is never treated as rejection.

    ``outcome_orientation`` is ``"lower_is_better"`` (e.g. harm) or
    ``"higher_is_better"`` (e.g. success).  Outcome improvement is normalised so
    that larger is better; it is ``None`` when either outcome is unavailable.
    """
    if outcome_orientation not in ("lower_is_better", "higher_is_better"):
        raise ValueError(
            "outcome_orientation must be 'lower_is_better' or 'higher_is_better'"
        )
    violations = tuple(status.norm_id for status in result.violations)
    prohibitions = tuple(
        status.norm_id for status in result.norm_statuses if status.violated
    )
    obligations = tuple(sorted(result.obligations))
    status = ARGUMENT_UNAVAILABLE
    if argumentative_status is not None:
        status = str(
            argumentative_status.get(candidate.action_id, ARGUMENT_UNAVAILABLE)
        )
    improvement: Optional[float] = None
    if predicted_outcome is not None and baseline_outcome is not None:
        if outcome_orientation == "lower_is_better":
            improvement = float(baseline_outcome) - float(predicted_outcome)
        else:
            improvement = float(predicted_outcome) - float(baseline_outcome)
    quality = EVIDENCE_KNOWN
    if evidence_quality is not None:
        quality = str(
            evidence_quality.get(candidate.action_id, EVIDENCE_UNAVAILABLE)
        )
    completeness = reasoning_completeness or COMPLETENESS_COMPLETE
    return CandidateEvaluation(
        action_id=candidate.action_id,
        candidate=candidate,
        result=result,
        criteria=criteria,
        feasible=feasible,
        applicable=True,
        normative_permitted=_normative_permitted(result),
        prohibitions=prohibitions,
        obligations=obligations,
        violations=violations,
        argumentative_status=status,
        predicted_outcome=predicted_outcome,
        outcome_improvement=improvement,
        evidence_quality=quality,
        reasoning_completeness=completeness,
        rejection_reason=rejection_reason,
    )
