## @file engine.py
## @brief Optional decision-making subsystem coordinating the three reasoning engines.

"""Optional decision-making subsystem.

The decision engine *coordinates* the existing reasoning engines rather than
replacing them:

1. a candidate action is a set of causal interventions;
2. the causal model predicts the consequences;
3. the JIMINY engine evaluates the resulting normative context;
4. candidate evaluation is separated from action selection;
5. an explicit, versioned policy selects an action or abstains.

It does not silently resolve incomparable actions: the default policy
``pareto_unique`` selects only when the Pareto frontier is a singleton, and
otherwise **abstains** with an explicit unresolved set.  Callers may choose an
explicit policy (``lexicographic``, ``norm_first``, ``safety_first``, ...), each
of which records its identifier, version, semantics, guarantees and limitations.

Causal responsibility is not moral, legal or institutional responsibility; the
normative evaluation is the JIMINY semantics, not a deontic logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from ..causal.normative import (
    ActionResult,
    decision_provenance,
    default_fact_mapper,
    evaluate_action,
)


class DecisionError(ValueError):
    """Raised for invalid candidates, policies or decision inputs."""


@dataclass(frozen=True)
class CandidateAction:
    """A candidate action represented as causal interventions."""

    action_id: str
    interventions: Mapping[str, Any]
    description: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.action_id, str) or not self.action_id:
            raise DecisionError("action_id must be a non-empty string")
        object.__setattr__(self, "interventions", dict(self.interventions))


@dataclass(frozen=True)
class DecisionCriteria:
    """The criteria compared by the decision engine.

    Lower ``violations`` and ``risk`` are better; higher ``authority`` and
    ``activated`` are better.  ``risk`` is supplied by the caller (a number in
    ``[0, 1]`` by convention) and is not inferred.
    """

    violations: int
    activated: int
    authority: float
    risk: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "violations": self.violations,
            "activated": self.activated,
            "authority": self.authority,
            "risk": self.risk,
        }


@dataclass
class Decision:
    """The result of a decision query.

    The record carries the policy identifier and version, the evaluated
    candidates (including infeasible ones), the selected action and criteria,
    the Pareto frontier, an explicit rationale for the selection and the reasons
    why each alternative was rejected.  Missing information is represented
    explicitly (``UNAVAILABLE``), never imputed.
    """

    policy: str
    selected: Optional[CandidateAction]
    selected_result: Optional[ActionResult]
    selected_criteria: Optional[DecisionCriteria]
    ranked: List[Tuple[CandidateAction, ActionResult, DecisionCriteria]]
    pareto_frontier: List[str]
    unresolved: List[str]
    abstained: bool
    reason: str
    evidence: Dict[str, Any] = field(default_factory=dict)
    provenance: Optional[Dict[str, Any]] = None
    policy_version: str = "1"
    policy_parameters: Dict[str, Any] = field(default_factory=dict)
    policy_metadata: Dict[str, Any] = field(default_factory=dict)
    rationale: Dict[str, Any] = field(default_factory=dict)
    rejected: List[Dict[str, Any]] = field(default_factory=list)
    evaluations: List[Any] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy": self.policy,
            "policy_version": self.policy_version,
            "policy_parameters": dict(self.policy_parameters),
            "policy_metadata": dict(self.policy_metadata),
            "selected": (
                self.selected.action_id if self.selected is not None else None
            ),
            "selected_action": (
                dict(self.selected.interventions)
                if self.selected is not None
                else None
            ),
            "selected_criteria": (
                self.selected_criteria.to_dict()
                if self.selected_criteria is not None
                else None
            ),
            "ranked": [
                {
                    "action_id": candidate.action_id,
                    "action": dict(candidate.interventions),
                    "criteria": criteria.to_dict(),
                    "violations": [status.norm_id for status in result.violations],
                    "activated": [status.norm_id for status in result.activated],
                }
                for candidate, result, criteria in self.ranked
            ],
            "evaluations": [
                evaluation.to_dict() for evaluation in self.evaluations
            ],
            "pareto_frontier": list(self.pareto_frontier),
            "unresolved": list(self.unresolved),
            "abstained": self.abstained,
            "reason": self.reason,
            "rationale": dict(self.rationale),
            "rejected": [dict(item) for item in self.rejected],
            "evidence": dict(self.evidence),
            "provenance": self.provenance,
        }


_CRITERIA_ORDER = (
    "violations (min)",
    "risk (min)",
    "authority (max)",
    "activated (max)",
)


def _dominates(a: DecisionCriteria, b: DecisionCriteria) -> bool:
    """True when ``a`` Pareto-dominates ``b`` on the stated criteria."""
    no_worse = (
        a.violations <= b.violations
        and a.risk <= b.risk
        and a.authority >= b.authority
        and a.activated >= b.activated
    )
    strictly_better = (
        a.violations < b.violations
        or a.risk < b.risk
        or a.authority > b.authority
        or a.activated > b.activated
    )
    return no_worse and strictly_better


def _lexicographic_key(
    candidate: CandidateAction, criteria: DecisionCriteria
) -> Tuple[int, float, float, int, str]:
    return (
        criteria.violations,
        criteria.risk,
        -criteria.authority,
        -criteria.activated,
        candidate.action_id,
    )


class DecisionEngine:
    """Coordinate causal prediction, normative evaluation and an explicit policy.

    Parameters
    ----------
    jim:
        A JIMINY engine (``jiminy.engine.Jiminy``).
    model:
        A finite deterministic causal model.
    exogenous:
        The exogenous context used for causal prediction.
    fact_mapper:
        Maps a ``(variable, value)`` pair to a JIMINY fact (default
        ``variable=value``).
    stakeholder_authority:
        Optional authority scores used in the criteria.
    risk:
        Optional mapping ``action_id -> risk`` in ``[0, 1]`` (not inferred).
    hard_constraints:
        Optional predicate ``(candidate, result) -> bool``; a candidate is
        feasible only when the predicate returns True.
    semantics:
        JIMINY semantics (only ``"jiminy"`` is currently supported).
    """

    def __init__(
        self,
        jim: Any,
        model: Any,
        exogenous: Mapping[str, Any],
        fact_mapper: Callable[[str, Any], str] = default_fact_mapper,
        stakeholder_authority: Optional[Mapping[str, float]] = None,
        risk: Optional[Mapping[str, float]] = None,
        hard_constraints: Optional[
            Callable[[CandidateAction, ActionResult], bool]
        ] = None,
        semantics: str = "jiminy",
    ) -> None:
        if semantics != "jiminy":
            raise DecisionError("only semantics='jiminy' is currently supported")
        self.jim = jim
        self.model = model
        self.exogenous = dict(exogenous)
        self.fact_mapper = fact_mapper
        self.stakeholder_authority = dict(stakeholder_authority or {})
        self.risk = dict(risk or {})
        for action_id, value in self.risk.items():
            if not isinstance(value, (int, float)) or value < 0:
                raise DecisionError(
                    f"risk for {action_id!r} must be a non-negative number"
                )
        self.hard_constraints = hard_constraints
        self.semantics = semantics

    def _evaluate(
        self, candidate: CandidateAction
    ) -> Tuple[ActionResult, DecisionCriteria]:
        result = evaluate_action(
            self.jim,
            self.model,
            self.exogenous,
            candidate.interventions,
            fact_mapper=self.fact_mapper,
            semantics=self.semantics,
        )
        authority = sum(
            self.stakeholder_authority.get(status.stakeholder, 0.0)
            for status in result.activated
        )
        criteria = DecisionCriteria(
            violations=len(result.violations),
            activated=len(result.activated),
            authority=authority,
            risk=float(self.risk.get(candidate.action_id, 0.0)),
        )
        return result, criteria

    def decide(
        self,
        candidates: Sequence[CandidateAction],
        policy: str = "pareto_unique",
        include_provenance: bool = True,
        *,
        argumentative_status: Optional[Mapping[str, str]] = None,
        baseline_outcome: Optional[Any] = None,
        outcome_variable: Optional[str] = None,
        outcome_orientation: str = "lower_is_better",
        evidence_quality: Optional[Mapping[str, str]] = None,
        reasoning_completeness: Optional[str] = None,
    ) -> Decision:
        """Evaluate ``candidates`` and select (or abstain) under ``policy``.

        The optional arguments supply information that some policies require.
        When they are absent the corresponding candidate field is recorded as
        ``UNAVAILABLE``; a policy that requires it will abstain rather than
        impute a value.
        """
        # Imported lazily to avoid a circular import: evaluation imports the
        # dataclasses defined in this module.
        from .evaluation import build_candidate_evaluation
        from .policies import (
            SelectionContext,
            get_policy,
            policy_identifiers,
            policy_metadata,
        )

        if policy not in policy_identifiers():
            raise DecisionError(
                f"policy must be one of {policy_identifiers()}, got {policy!r}"
            )
        if not candidates:
            metadata = policy_metadata(policy)
            return Decision(
                policy=policy,
                selected=None,
                selected_result=None,
                selected_criteria=None,
                ranked=[],
                pareto_frontier=[],
                unresolved=[],
                abstained=True,
                reason="no candidate actions were supplied",
                evidence={"candidates": 0},
                policy_version=metadata.version,
                policy_metadata=metadata.to_dict(),
            )
        seen = set()
        for candidate in candidates:
            if candidate.action_id in seen:
                raise DecisionError(
                    f"duplicate action_id {candidate.action_id!r}"
                )
            seen.add(candidate.action_id)

        evaluated: List[
            Tuple[CandidateAction, ActionResult, DecisionCriteria]
        ] = []
        evaluations: List[Any] = []
        excluded: List[Dict[str, Any]] = []
        for candidate in candidates:
            result, criteria = self._evaluate(candidate)
            feasible = True
            rejection_reason = None
            if self.hard_constraints is not None and not self.hard_constraints(
                candidate, result
            ):
                feasible = False
                rejection_reason = "violates a hard constraint"
                excluded.append(
                    {
                        "action_id": candidate.action_id,
                        "reason": rejection_reason,
                    }
                )
            predicted_outcome = None
            if outcome_variable is not None:
                predicted_outcome = result.world.get(outcome_variable)
            evaluations.append(
                build_candidate_evaluation(
                    candidate,
                    result,
                    criteria,
                    feasible=feasible,
                    argumentative_status=argumentative_status,
                    predicted_outcome=predicted_outcome,
                    baseline_outcome=baseline_outcome,
                    outcome_orientation=outcome_orientation,
                    evidence_quality=evidence_quality,
                    reasoning_completeness=reasoning_completeness,
                    rejection_reason=rejection_reason,
                )
            )
            if feasible:
                evaluated.append((candidate, result, criteria))

        metadata = policy_metadata(policy)
        evidence: Dict[str, Any] = {
            "candidates": len(candidates),
            "evaluated": len(evaluated),
            "excluded": excluded,
            "criteria_order": list(_CRITERIA_ORDER),
            "policy_identifier": metadata.identifier,
            "policy_version": metadata.version,
            "policy_semantics": metadata.semantics,
            "policy_guarantees": list(metadata.guarantees),
            "policy_limitations": list(metadata.limitations),
            "policy_requires": list(metadata.requires),
            "assumptions": [
                "finite deterministic acyclic causal model",
                "JIMINY normative semantics, not a deontic logic",
                "risk is supplied by the caller and is not inferred",
                "missing information is recorded as UNAVAILABLE, not imputed",
                "causal responsibility is not moral, legal or institutional responsibility",
            ],
        }
        policy_parameters: Dict[str, Any] = {
            "criteria_order": list(_CRITERIA_ORDER),
        }

        return self.decide_from_evaluations(
            evaluations,
            policy=policy,
            include_provenance=include_provenance,
            evidence_extra={
                "candidates": len(candidates),
                "evaluated": len(evaluated),
                "excluded": excluded,
                "criteria_order": list(_CRITERIA_ORDER),
            },
        )

    def decide_from_evaluations(
        self,
        evaluations: Sequence[Any],
        policy: str = "pareto_unique",
        include_provenance: bool = False,
        evidence_extra: Optional[Mapping[str, Any]] = None,
    ) -> Decision:
        """Select an action from pre-built :class:`CandidateEvaluation` objects.

        This is the entry point for observation-aware and budget-limited
        decision procedures that cannot use :meth:`_evaluate` directly.
        """
        from .policies import (
            SelectionContext,
            get_policy,
            lexicographic_key,
            policy_identifiers,
            policy_metadata,
        )

        if policy not in policy_identifiers():
            raise DecisionError(
                f"policy must be one of {policy_identifiers()}, got {policy!r}"
            )
        metadata = policy_metadata(policy)
        policy_parameters: Dict[str, Any] = {
            "criteria_order": list(_CRITERIA_ORDER),
        }
        evidence: Dict[str, Any] = {
            "criteria_order": list(_CRITERIA_ORDER),
            "policy_identifier": metadata.identifier,
            "policy_version": metadata.version,
            "policy_semantics": metadata.semantics,
            "policy_guarantees": list(metadata.guarantees),
            "policy_limitations": list(metadata.limitations),
            "policy_requires": list(metadata.requires),
            "assumptions": [
                "finite deterministic acyclic causal model",
                "JIMINY normative semantics, not a deontic logic",
                "risk is supplied by the caller and is not inferred",
                "missing information is recorded as UNAVAILABLE, not imputed",
                "causal responsibility is not moral, legal or institutional responsibility",
            ],
        }
        if evidence_extra:
            evidence.update(dict(evidence_extra))
        evaluations = list(evaluations)
        feasible = [evaluation for evaluation in evaluations if evaluation.feasible]
        if not feasible:
            return Decision(
                policy=policy,
                selected=None,
                selected_result=None,
                selected_criteria=None,
                ranked=[],
                pareto_frontier=[],
                unresolved=[],
                abstained=True,
                reason="no feasible candidate after hard constraints",
                evidence=evidence,
                policy_version=metadata.version,
                policy_parameters=policy_parameters,
                policy_metadata=metadata.to_dict(),
                evaluations=evaluations,
                rejected=[
                    {
                        "action_id": evaluation.action_id,
                        "reason": evaluation.rejection_reason
                        or "violates a hard constraint",
                        "feasible": False,
                    }
                    for evaluation in evaluations
                    if not evaluation.feasible
                ],
            )
        frontier = [
            evaluation.action_id
            for evaluation in feasible
            if not any(
                _dominates(other.criteria, evaluation.criteria)
                for other in feasible
                if other.action_id != evaluation.action_id
            )
        ]
        ranked = sorted(
            feasible,
            key=lexicographic_key,
        )
        context = SelectionContext(
            evaluations=tuple(evaluations),
            frontier=tuple(frontier),
            ranked_ids=tuple(evaluation.action_id for evaluation in ranked),
            criteria_order=_CRITERIA_ORDER,
        )
        outcome = get_policy(policy).select(context)
        evidence["resolved_incomparable_by"] = outcome.resolved_incomparable_by
        evidence["tie_breaking"] = outcome.tie_breaking
        evidence["pareto_frontier"] = list(frontier)
        evidence["rationale"] = dict(outcome.rationale)

        selected_evaluation = None
        if outcome.selected_id is not None:
            selected_evaluation = next(
                (
                    evaluation
                    for evaluation in feasible
                    if evaluation.action_id == outcome.selected_id
                ),
                None,
            )
            if selected_evaluation is None:
                raise DecisionError(
                    f"policy {policy!r} selected unknown action "
                    f"{outcome.selected_id!r}"
                )
        ranked_tuples = [
            (evaluation.candidate, evaluation.result, evaluation.criteria)
            for evaluation in ranked
        ]
        if selected_evaluation is None:
            return Decision(
                policy=policy,
                selected=None,
                selected_result=None,
                selected_criteria=None,
                ranked=ranked_tuples,
                pareto_frontier=frontier,
                unresolved=list(frontier),
                abstained=True,
                reason=outcome.reason,
                evidence=evidence,
                policy_version=metadata.version,
                policy_parameters=policy_parameters,
                policy_metadata=metadata.to_dict(),
                rationale=dict(outcome.rationale),
                rejected=outcome.rejected,
                evaluations=evaluations,
            )
        chosen = (
            selected_evaluation.candidate,
            selected_evaluation.result,
            selected_evaluation.criteria,
        )
        return self._selected(
            policy,
            metadata,
            policy_parameters,
            outcome,
            chosen,
            ranked_tuples,
            frontier,
            evidence,
            evaluations,
            include_provenance,
        )

    def _selected(
        self,
        policy: str,
        metadata: Any,
        policy_parameters: Mapping[str, Any],
        outcome: Any,
        chosen: Tuple[CandidateAction, ActionResult, DecisionCriteria],
        ranked: List[Tuple[CandidateAction, ActionResult, DecisionCriteria]],
        frontier: List[str],
        evidence: Dict[str, Any],
        evaluations: List[Any],
        include_provenance: bool,
    ) -> Decision:
        candidate, result, criteria = chosen
        provenance = None
        if include_provenance:
            provenance = decision_provenance(result)
            provenance["decision_policy"] = policy
            provenance["decision_policy_version"] = metadata.version
            provenance["decision_policy_parameters"] = dict(policy_parameters)
            provenance["decision_criteria"] = criteria.to_dict()
            provenance["pareto_frontier"] = list(frontier)
            provenance["selection_evidence"] = {
                "reason": outcome.reason,
                "criteria_order": evidence["criteria_order"],
                "rationale": dict(outcome.rationale),
                "resolved_incomparable_by": outcome.resolved_incomparable_by,
                "tie_breaking": outcome.tie_breaking,
            }
        return Decision(
            policy=policy,
            selected=candidate,
            selected_result=result,
            selected_criteria=criteria,
            ranked=ranked,
            pareto_frontier=frontier,
            unresolved=[] if len(frontier) == 1 else list(frontier),
            abstained=False,
            reason=outcome.reason,
            evidence=evidence,
            provenance=provenance,
            policy_version=metadata.version,
            policy_parameters=dict(policy_parameters),
            policy_metadata=metadata.to_dict(),
            rationale=dict(outcome.rationale),
            rejected=outcome.rejected,
            evaluations=evaluations,
        )
