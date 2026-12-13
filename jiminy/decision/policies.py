## @file policies.py
## @brief Common, extensible decision-policy interface (Phase VI-B §5).

"""Decision policies.

Selection is separated from evaluation.  Every policy has an identifier, a
version, an explicit semantics and documented guarantees/limitations.  Policies
never silently resolve incomparable candidates and never treat missing
information as a preference.

The historical policies (``pareto_unique``, ``lexicographic``, ``abstain``) are
preserved with their identifiers and behaviour.  Additional policies are
explicit and documented; no arbitrary weighted sum is introduced.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .evaluation import (
    ARGUMENT_ACCEPTED,
    ARGUMENT_UNAVAILABLE,
    CandidateEvaluation,
)


@dataclass(frozen=True)
class PolicyMetadata:
    """Identity and documented semantics of a decision policy."""

    identifier: str
    version: str
    description: str
    semantics: str
    guarantees: Tuple[str, ...] = ()
    limitations: Tuple[str, ...] = ()
    requires: Tuple[str, ...] = ()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "identifier": self.identifier,
            "version": self.version,
            "description": self.description,
            "semantics": self.semantics,
            "guarantees": list(self.guarantees),
            "limitations": list(self.limitations),
            "requires": list(self.requires),
        }


@dataclass
class PolicyOutcome:
    """The result of applying a policy to an evaluated candidate set."""

    selected_id: Optional[str]
    abstained: bool
    reason: str
    resolved_incomparable_by: Optional[str] = None
    tie_breaking: Optional[str] = None
    rationale: Dict[str, Any] = field(default_factory=dict)
    rejected: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "selected_id": self.selected_id,
            "abstained": self.abstained,
            "reason": self.reason,
            "resolved_incomparable_by": self.resolved_incomparable_by,
            "tie_breaking": self.tie_breaking,
            "rationale": dict(self.rationale),
            "rejected": [dict(item) for item in self.rejected],
        }


@dataclass(frozen=True)
class SelectionContext:
    """Immutable input to a policy selection."""

    evaluations: Tuple[CandidateEvaluation, ...]
    frontier: Tuple[str, ...]
    ranked_ids: Tuple[str, ...]
    criteria_order: Tuple[str, ...]


def dominates(a: Any, b: Any) -> bool:
    """True when criteria ``a`` Pareto-dominates criteria ``b``."""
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


def lexicographic_key(evaluation: CandidateEvaluation) -> Tuple[int, float, float, int, str]:
    criteria = evaluation.criteria
    return (
        criteria.violations,
        criteria.risk,
        -criteria.authority,
        -criteria.activated,
        evaluation.action_id,
    )


def _feasible(evaluations: Sequence[CandidateEvaluation]) -> List[CandidateEvaluation]:
    return [evaluation for evaluation in evaluations if evaluation.feasible]


def _rejected(
    evaluations: Sequence[CandidateEvaluation],
    selected_id: Optional[str],
    frontier: Sequence[str],
    policy_reason: str,
) -> List[Dict[str, Any]]:
    """Explain, per candidate, why it was not selected."""
    feasible = _feasible(evaluations)
    rejected: List[Dict[str, Any]] = []
    for evaluation in evaluations:
        if evaluation.action_id == selected_id:
            continue
        if not evaluation.feasible:
            reason = evaluation.rejection_reason or "violates a hard constraint"
        elif evaluation.action_id in frontier:
            reason = (
                "remains on the Pareto frontier; the policy does not select it"
            )
        else:
            dominators = [
                other.action_id
                for other in feasible
                if other.action_id != evaluation.action_id
                and dominates(other.criteria, evaluation.criteria)
            ]
            if dominators:
                reason = "Pareto-dominated by " + ", ".join(sorted(dominators))
            else:
                reason = policy_reason
        rejected.append(
            {
                "action_id": evaluation.action_id,
                "reason": reason,
                "feasible": evaluation.feasible,
                "criteria": evaluation.criteria.to_dict(),
            }
        )
    return rejected


class DecisionPolicy:
    """Base class for an explicit, versioned decision policy."""

    metadata: PolicyMetadata

    def select(self, context: SelectionContext) -> PolicyOutcome:  # pragma: no cover
        raise NotImplementedError

    def _abstain(
        self,
        context: SelectionContext,
        reason: str,
        rationale: Optional[Dict[str, Any]] = None,
        resolved: Optional[str] = None,
    ) -> PolicyOutcome:
        return PolicyOutcome(
            selected_id=None,
            abstained=True,
            reason=reason,
            resolved_incomparable_by=resolved,
            rationale=dict(rationale or {}),
            rejected=_rejected(
                context.evaluations, None, context.frontier, reason
            ),
        )


class ParetoUniquePolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="pareto_unique",
        version="1",
        description="Select only when the Pareto frontier is a singleton.",
        semantics="Pareto partial order over violations, risk, authority and activated norms.",
        guarantees=("never silently resolves incomparable candidates",),
        limitations=("abstains whenever more than one candidate is non-dominated",),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        frontier = list(context.frontier)
        if len(frontier) == 1:
            selected = frontier[0]
            return PolicyOutcome(
                selected_id=selected,
                abstained=False,
                reason="unique Pareto-dominant action",
                rationale={
                    "rule": "select iff the Pareto frontier has exactly one action",
                    "frontier": frontier,
                },
                rejected=_rejected(
                    context.evaluations,
                    selected,
                    frontier,
                    "not the unique Pareto-dominant action",
                ),
            )
        return self._abstain(
            context,
            reason=(
                "incomparable candidates: the Pareto frontier has "
                f"{len(frontier)} actions; no silent resolution"
            ),
            rationale={
                "rule": "select iff the Pareto frontier has exactly one action",
                "frontier": frontier,
            },
        )


class LexicographicPolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="lexicographic",
        version="1",
        description="Resolve candidates by an explicit lexicographic criterion order.",
        semantics=(
            "minimise violations, then risk; maximise authority, then activated "
            "norms; break ties by action_id"
        ),
        guarantees=("deterministic resolution",),
        limitations=(
            "a documented engineering resolution, not a normative theory",
            "may select an action that is Pareto-dominated by another",
        ),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        if not feasible:
            return self._abstain(context, "no feasible candidate")
        selected = min(feasible, key=lexicographic_key)
        return PolicyOutcome(
            selected_id=selected.action_id,
            abstained=False,
            reason="selected by explicit lexicographic policy",
            resolved_incomparable_by="lexicographic",
            tie_breaking="action_id (deterministic)",
            rationale={
                "criteria_order": list(context.criteria_order),
                "selected_criteria": selected.criteria.to_dict(),
            },
            rejected=_rejected(
                context.evaluations,
                selected.action_id,
                context.frontier,
                "lexicographically worse under the declared criteria",
            ),
        )


class AbstainPolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="abstain",
        version="1",
        description="Always abstain explicitly.",
        semantics="no action is selected; the evaluated set is returned.",
        guarantees=("explicit abstention",),
        limitations=("does not use any decision information",),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        return self._abstain(
            context,
            reason="explicit abstention policy",
            rationale={"rule": "always abstain"},
        )


class NormFirstPolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="norm_first",
        version="1",
        description="Select only when exactly one candidate minimises norm violations.",
        semantics="hard priority on norm violations; ties are not resolved.",
        guarantees=("never trades norm violations for other criteria",),
        limitations=("abstains on ties; ignores causal and argumentative criteria",),
        requires=("normative evaluation",),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        if not feasible:
            return self._abstain(context, "no feasible candidate")
        best = min(evaluation.criteria.violations for evaluation in feasible)
        minimal = [
            evaluation
            for evaluation in feasible
            if evaluation.criteria.violations == best
        ]
        rationale = {
            "min_violations": best,
            "candidates_at_minimum": [e.action_id for e in minimal],
        }
        if len(minimal) == 1:
            selected = minimal[0].action_id
            return PolicyOutcome(
                selected_id=selected,
                abstained=False,
                reason="unique candidate with the fewest norm violations",
                rationale=rationale,
                rejected=_rejected(
                    context.evaluations,
                    selected,
                    context.frontier,
                    "has more norm violations than the selected candidate",
                ),
            )
        return self._abstain(
            context,
            reason=(
                "multiple candidates tie on the minimum number of norm "
                "violations; norm_first does not resolve ties"
            ),
            rationale=rationale,
        )


class SafetyFirstPolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="safety_first",
        version="1",
        description="Minimise caller-supplied risk, with a documented tie-break.",
        semantics=(
            "minimise risk; tie-break by violations, authority, activated norms "
            "and action_id"
        ),
        guarantees=("selects the lowest-risk candidate among feasible actions",),
        limitations=(
            "risk is caller-supplied and not inferred",
            "risk is not a safety guarantee",
        ),
        requires=("risk",),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        if not feasible:
            return self._abstain(context, "no feasible candidate")
        best_risk = min(evaluation.criteria.risk for evaluation in feasible)
        tied = [
            evaluation
            for evaluation in feasible
            if evaluation.criteria.risk == best_risk
        ]
        selected = min(tied, key=lexicographic_key)
        return PolicyOutcome(
            selected_id=selected.action_id,
            abstained=False,
            reason="lowest caller-supplied risk (explicit tie-break)",
            resolved_incomparable_by=(
                "safety_first lexicographic tie-break" if len(tied) > 1 else None
            ),
            tie_breaking="violations, authority, activated norms, action_id",
            rationale={
                "min_risk": best_risk,
                "candidates_at_minimum": [e.action_id for e in tied],
            },
            rejected=_rejected(
                context.evaluations,
                selected.action_id,
                context.frontier,
                "has higher caller-supplied risk",
            ),
        )


class CausalEffectivenessFirstPolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="causal_effectiveness_first",
        version="1",
        description="Select the candidate with the largest predicted outcome improvement.",
        semantics=(
            "maximise normalised outcome improvement over the no-action baseline; "
            "tie-break by violations, risk, authority, activated norms and action_id"
        ),
        guarantees=("selects only when outcome information is available for every feasible candidate",),
        limitations=(
            "model-relative prediction, not observed effectiveness",
            "abstains when any feasible candidate lacks outcome information",
        ),
        requires=("causal outcome prediction", "outcome orientation"),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        if not feasible:
            return self._abstain(context, "no feasible candidate")
        unavailable = [
            evaluation.action_id
            for evaluation in feasible
            if evaluation.outcome_improvement is None
        ]
        if unavailable:
            return self._abstain(
                context,
                reason=(
                    "causal outcome information is unavailable for candidate(s): "
                    + ", ".join(sorted(unavailable))
                ),
                rationale={"unavailable_outcome_information": sorted(unavailable)},
            )
        best = max(evaluation.outcome_improvement for evaluation in feasible)
        tied = [
            evaluation
            for evaluation in feasible
            if evaluation.outcome_improvement == best
        ]
        selected = min(tied, key=lexicographic_key)
        return PolicyOutcome(
            selected_id=selected.action_id,
            abstained=False,
            reason="largest predicted outcome improvement over no action",
            resolved_incomparable_by=(
                "causal_effectiveness_first lexicographic tie-break"
                if len(tied) > 1
                else None
            ),
            tie_breaking="violations, risk, authority, activated norms, action_id",
            rationale={
                "max_outcome_improvement": best,
                "candidates_at_maximum": [e.action_id for e in tied],
            },
            rejected=_rejected(
                context.evaluations,
                selected.action_id,
                context.frontier,
                "has a smaller predicted outcome improvement",
            ),
        )


class ArgumentationFirstPolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="argumentation_first",
        version="1",
        description="Select among candidates whose action fact is argumentatively accepted.",
        semantics=(
            "prefer argumentatively accepted candidates; among them minimise "
            "violations, then risk, maximise authority/activated, break ties by id"
        ),
        guarantees=("never selects a candidate whose action fact is argumentatively rejected or unknown",),
        limitations=(
            "argumentative acceptance is theory-relative, not causal effectiveness",
            "abstains when argumentative status is unavailable",
        ),
        requires=("argumentative acceptance",),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        if not feasible:
            return self._abstain(context, "no feasible candidate")
        unavailable = [
            evaluation.action_id
            for evaluation in feasible
            if evaluation.argumentative_status == ARGUMENT_UNAVAILABLE
        ]
        if unavailable:
            return self._abstain(
                context,
                reason=(
                    "argumentative status is unavailable for candidate(s): "
                    + ", ".join(sorted(unavailable))
                ),
                rationale={"unavailable_argumentative_status": sorted(unavailable)},
            )
        accepted = [
            evaluation
            for evaluation in feasible
            if evaluation.argumentative_status == ARGUMENT_ACCEPTED
        ]
        if not accepted:
            return self._abstain(
                context,
                reason="no candidate is argumentatively accepted",
                rationale={
                    "argumentative_status": {
                        evaluation.action_id: evaluation.argumentative_status
                        for evaluation in feasible
                    }
                },
            )
        selected = min(accepted, key=lexicographic_key)
        return PolicyOutcome(
            selected_id=selected.action_id,
            abstained=False,
            reason="argumentatively accepted candidate (explicit tie-break)",
            resolved_incomparable_by=(
                "argumentation_first lexicographic tie-break"
                if len(accepted) > 1
                else None
            ),
            tie_breaking="violations, risk, authority, activated norms, action_id",
            rationale={
                "accepted_candidates": [e.action_id for e in accepted],
            },
            rejected=_rejected(
                context.evaluations,
                selected.action_id,
                context.frontier,
                "not argumentatively accepted or worse on the declared tie-break",
            ),
        )


class RiskAwarePolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="risk_aware",
        version="1",
        description="Minimise risk subject to zero norm violations.",
        semantics=(
            "discard candidates with norm violations; minimise risk; tie-break by "
            "authority, activated norms and action_id"
        ),
        guarantees=("never selects a norm-violating candidate",),
        limitations=(
            "risk is caller-supplied; abstains when no candidate has zero violations",
        ),
        requires=("risk", "normative evaluation"),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        compliant = [
            evaluation
            for evaluation in feasible
            if evaluation.criteria.violations == 0
        ]
        if not compliant:
            return self._abstain(
                context,
                reason="no feasible candidate has zero norm violations",
            )
        best_risk = min(evaluation.criteria.risk for evaluation in compliant)
        tied = [
            evaluation
            for evaluation in compliant
            if evaluation.criteria.risk == best_risk
        ]
        selected = min(tied, key=lexicographic_key)
        return PolicyOutcome(
            selected_id=selected.action_id,
            abstained=False,
            reason="lowest risk among norm-compliant candidates",
            resolved_incomparable_by=(
                "risk_aware lexicographic tie-break" if len(tied) > 1 else None
            ),
            tie_breaking="authority, activated norms, action_id",
            rationale={
                "compliant_candidates": [e.action_id for e in compliant],
                "min_risk": best_risk,
            },
            rejected=_rejected(
                context.evaluations,
                selected.action_id,
                context.frontier,
                "has norm violations or higher risk",
            ),
        )


class ConservativePolicy(DecisionPolicy):
    metadata = PolicyMetadata(
        identifier="conservative",
        version="1",
        description="Select only a unique candidate with no violations and no avoidable adverse outcome.",
        semantics=(
            "candidate is acceptable iff it has zero norm violations and its "
            "predicted outcome is not worse than the no-action baseline; select "
            "iff exactly one acceptable candidate exists"
        ),
        guarantees=("never selects a candidate with a predicted adverse outcome that is avoidable",),
        limitations=(
            "requires outcome information for every feasible candidate; abstains otherwise",
            "model-relative; not a safety guarantee",
        ),
        requires=("causal outcome prediction", "normative evaluation"),
    )

    def select(self, context: SelectionContext) -> PolicyOutcome:
        feasible = _feasible(context.evaluations)
        if not feasible:
            return self._abstain(context, "no feasible candidate")
        unavailable = [
            evaluation.action_id
            for evaluation in feasible
            if evaluation.outcome_improvement is None
        ]
        if unavailable:
            return self._abstain(
                context,
                reason=(
                    "cannot establish absence of avoidable adverse outcome: "
                    "outcome information unavailable for "
                    + ", ".join(sorted(unavailable))
                ),
                rationale={"unavailable_outcome_information": sorted(unavailable)},
            )
        acceptable = [
            evaluation
            for evaluation in feasible
            if evaluation.criteria.violations == 0
            and evaluation.outcome_improvement >= 0
        ]
        rationale = {
            "acceptable_candidates": [e.action_id for e in acceptable],
            "rule": "zero violations and outcome not worse than baseline",
        }
        if len(acceptable) == 1:
            selected = acceptable[0].action_id
            return PolicyOutcome(
                selected_id=selected,
                abstained=False,
                reason="unique candidate with no violations and no avoidable adverse outcome",
                rationale=rationale,
                rejected=_rejected(
                    context.evaluations,
                    selected,
                    context.frontier,
                    "has a violation or an avoidable adverse outcome",
                ),
            )
        if not acceptable:
            return self._abstain(
                context,
                reason="no candidate has zero violations and no avoidable adverse outcome",
                rationale=rationale,
            )
        return self._abstain(
            context,
            reason=(
                "multiple candidates have no violations and no avoidable adverse "
                "outcome; conservative policy does not resolve ties"
            ),
            rationale=rationale,
        )


_POLICY_CLASSES = {
    "pareto_unique": ParetoUniquePolicy,
    "lexicographic": LexicographicPolicy,
    "abstain": AbstainPolicy,
    "norm_first": NormFirstPolicy,
    "safety_first": SafetyFirstPolicy,
    "causal_effectiveness_first": CausalEffectivenessFirstPolicy,
    "argumentation_first": ArgumentationFirstPolicy,
    "risk_aware": RiskAwarePolicy,
    "conservative": ConservativePolicy,
}


def policy_identifiers() -> Tuple[str, ...]:
    return tuple(sorted(_POLICY_CLASSES))


def policy_metadata(identifier: str) -> PolicyMetadata:
    return _POLICY_CLASSES[identifier].metadata


def get_policy(identifier: str) -> DecisionPolicy:
    try:
        return _POLICY_CLASSES[identifier]()
    except KeyError as exc:
        raise ValueError(f"unknown decision policy {identifier!r}") from exc


def all_policy_metadata() -> Dict[str, Dict[str, Any]]:
    return {
        identifier: _POLICY_CLASSES[identifier].metadata.to_dict()
        for identifier in policy_identifiers()
    }
