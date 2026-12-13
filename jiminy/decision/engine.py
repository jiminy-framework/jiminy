## @file engine.py
## @brief Optional decision-making subsystem coordinating the three reasoning engines.

"""Optional decision-making subsystem.

The decision engine *coordinates* the existing reasoning engines rather than
replacing them:

1. a candidate action is a set of causal interventions;
2. the causal model predicts the consequences;
3. the JIMINY engine evaluates the resulting normative context;
4. the decision engine computes criteria and an explicit partial order.

It does not silently resolve incomparable actions: the default policy
``pareto_unique`` selects only when a single candidate Pareto-dominates the
others, and otherwise **abstains** with an explicit unresolved set.  Callers may
choose an explicit ``lexicographic`` policy, which resolves ties deterministically
and records that it did so.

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
    """The result of a decision query."""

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

    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy": self.policy,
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
            "pareto_frontier": list(self.pareto_frontier),
            "unresolved": list(self.unresolved),
            "abstained": self.abstained,
            "reason": self.reason,
            "evidence": dict(self.evidence),
            "provenance": self.provenance,
        }


_POLICIES = ("pareto_unique", "lexicographic", "abstain")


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
    """Coordinate causal prediction, normative evaluation and a partial order.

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
    ) -> Decision:
        """Evaluate ``candidates`` and select (or abstain) under ``policy``."""
        if policy not in _POLICIES:
            raise DecisionError(
                f"policy must be one of {_POLICIES}, got {policy!r}"
            )
        if not candidates:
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
        excluded: List[Dict[str, Any]] = []
        for candidate in candidates:
            result, criteria = self._evaluate(candidate)
            if self.hard_constraints is not None and not self.hard_constraints(
                candidate, result
            ):
                excluded.append(
                    {
                        "action_id": candidate.action_id,
                        "reason": "violates a hard constraint",
                    }
                )
                continue
            evaluated.append((candidate, result, criteria))

        evidence: Dict[str, Any] = {
            "candidates": len(candidates),
            "evaluated": len(evaluated),
            "excluded": excluded,
            "criteria_order": [
                "violations (min)",
                "risk (min)",
                "authority (max)",
                "activated (max)",
            ],
            "assumptions": [
                "finite deterministic acyclic causal model",
                "JIMINY normative semantics, not a deontic logic",
                "risk is supplied by the caller and is not inferred",
                "causal responsibility is not moral, legal or institutional responsibility",
            ],
        }

        if not evaluated:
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
            )

        frontier = [
            candidate.action_id
            for candidate, _, criteria in evaluated
            if not any(
                _dominates(other_criteria, criteria)
                for other_candidate, _, other_criteria in evaluated
                if other_candidate.action_id != candidate.action_id
            )
        ]
        ranked = sorted(
            evaluated, key=lambda item: _lexicographic_key(item[0], item[2])
        )

        if policy == "abstain":
            return Decision(
                policy=policy,
                selected=None,
                selected_result=None,
                selected_criteria=None,
                ranked=ranked,
                pareto_frontier=frontier,
                unresolved=frontier,
                abstained=True,
                reason="explicit abstention policy",
                evidence=evidence,
            )

        if policy == "pareto_unique":
            if len(frontier) != 1:
                return Decision(
                    policy=policy,
                    selected=None,
                    selected_result=None,
                    selected_criteria=None,
                    ranked=ranked,
                    pareto_frontier=frontier,
                    unresolved=frontier,
                    abstained=True,
                    reason=(
                        "incomparable candidates: the Pareto frontier has "
                        f"{len(frontier)} actions; no silent resolution"
                    ),
                    evidence=evidence,
                )
            chosen_id = frontier[0]
            chosen = next(
                item for item in evaluated if item[0].action_id == chosen_id
            )
            return self._selected(
                policy, chosen, ranked, frontier, evidence, include_provenance
            )

        # lexicographic: explicit, documented deterministic resolution.
        chosen = ranked[0]
        evidence["resolved_incomparable_by"] = "lexicographic"
        evidence["pareto_frontier"] = list(frontier)
        return self._selected(
            policy, chosen, ranked, frontier, evidence, include_provenance
        )

    def _selected(
        self,
        policy: str,
        chosen: Tuple[CandidateAction, ActionResult, DecisionCriteria],
        ranked: List[Tuple[CandidateAction, ActionResult, DecisionCriteria]],
        frontier: List[str],
        evidence: Dict[str, Any],
        include_provenance: bool,
    ) -> Decision:
        candidate, result, criteria = chosen
        provenance = None
        if include_provenance:
            provenance = decision_provenance(result)
            provenance["decision_policy"] = policy
            provenance["decision_criteria"] = criteria.to_dict()
            provenance["pareto_frontier"] = list(frontier)
            provenance["selection_evidence"] = {
                "reason": "selected by explicit decision policy",
                "criteria_order": evidence["criteria_order"],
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
            reason="selected by explicit decision policy",
            evidence=evidence,
            provenance=provenance,
        )
