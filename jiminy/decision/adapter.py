## @file adapter.py
## @brief Common decision adapter for controlled ablation experiments.

"""Common decision adapter (Phase VI-B §14).

The adapter applies the *same* decision-policy interface to configurations that
provide the information the policy needs.  It does not invent decisions for
configurations that lack a normative decision mechanism: such configurations are
reported as ``NOT_APPLICABLE``.

Two information regimes are distinguished explicitly:

- **observation regime** (no causal stage): norms are evaluated over the raw
  observations plus the candidate's intervention facts.  The adapter assumption
  is documented; it is *not* causal prediction.  Predicted outcomes are
  ``UNAVAILABLE``.
- **causal regime** (causal stage): norms are evaluated over the predicted
  causal world; predicted outcomes are available.

Argumentative status is supplied by the caller when the configuration includes
an argumentative stage and the required information; otherwise it is recorded as
``UNAVAILABLE``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from ..causal.normative import ActionResult, NormStatus, evaluate_action
from .engine import CandidateAction, Decision, DecisionCriteria, DecisionEngine
from .evaluation import (
    ARGUMENT_UNAVAILABLE,
    CandidateEvaluation,
    build_candidate_evaluation,
)


@dataclass
class AdapterResult:
    """The outcome of applying the common adapter to one configuration."""

    configuration: str
    applicable: bool
    information_regime: str
    decision: Optional[Decision]
    unavailable_information: List[str] = field(default_factory=list)
    reason: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "configuration": self.configuration,
            "applicable": self.applicable,
            "information_regime": self.information_regime,
            "decision": self.decision.to_dict() if self.decision else None,
            "unavailable_information": list(self.unavailable_information),
            "reason": self.reason,
        }


def _result_from_facts(
    jim: Any,
    facts: Mapping[str, Any],
    action: Mapping[str, Any],
) -> ActionResult:
    """Evaluate norms over facts without a causal model.

    This mirrors :func:`jiminy.causal.normative.evaluate_action` for the
    observation regime.  It is documented as an adapter assumption: the action's
    intervention facts are added to the observed context, but no causal
    prediction is performed.
    """
    context = tuple(f"{name}={value}" for name, value in sorted(facts.items()))
    E, P, O = jim.compute_jiminy(context)
    active = set(E) | set(P) | set(O)
    statuses: List[NormStatus] = []
    for norm in jim.norms:
        applicable = all(body in active for body in norm.body)
        if norm.tau == "c":
            activated = norm.head in E
            violated = False
            reason = (
                "constitutive conclusion present"
                if activated
                else "constitutive conclusion not derived"
            )
        elif norm.tau == "p":
            activated = norm.head in P
            violated = False
            reason = "permission active" if activated else "permission not active"
        else:
            activated = norm.head in O
            violated = applicable and not activated
            reason = (
                "obligation selected"
                if activated
                else (
                    "obligation not selected"
                    if applicable
                    else "body not satisfied"
                )
            )
        statuses.append(
            NormStatus(
                norm_id=str(norm.id or ""),
                tau=norm.tau,
                stakeholder=norm.stakeholder,
                applicable=applicable,
                activated=activated,
                violated=violated,
                reason=reason,
            )
        )
    return ActionResult(
        action=dict(action),
        world=dict(facts),
        context=context,
        institutional=frozenset(E),
        permissions=frozenset(P),
        obligations=frozenset(O),
        norm_statuses=tuple(statuses),
        model_hash="ADAPTER_NO_CAUSAL_MODEL",
        semantics="jiminy",
        causal_outcomes={},
    )


class CommonDecisionAdapter:
    """Apply a common decision policy across ablation configurations."""

    def __init__(
        self,
        jim: Any,
        model: Any,
        observations: Mapping[str, Any],
        outcome_variable: str,
        *,
        stakeholder_authority: Optional[Mapping[str, float]] = None,
        risk: Optional[Mapping[str, float]] = None,
        outcome_orientation: str = "lower_is_better",
    ) -> None:
        self.jim = jim
        self.model = model
        self.observations = dict(observations)
        self.outcome_variable = outcome_variable
        self.stakeholder_authority = dict(stakeholder_authority or {})
        self.risk = dict(risk or {})
        self.outcome_orientation = outcome_orientation

    def decide(
        self,
        candidates: Sequence[CandidateAction],
        configuration: str,
        stages: Sequence[str],
        policy: str = "pareto_unique",
        *,
        argumentative_status: Optional[Mapping[str, str]] = None,
    ) -> AdapterResult:
        stage_set = set(stages)
        normative_available = "normative" in stage_set or "decision" in stage_set
        causal_available = "causal" in stage_set
        if not normative_available:
            return AdapterResult(
                configuration=configuration,
                applicable=False,
                information_regime="none",
                decision=None,
                unavailable_information=["normative evaluation"],
                reason=(
                    "configuration has no normative evaluation; no decision is "
                    "invented"
                ),
            )
        regime = "causal" if causal_available else "observation"
        unavailable: List[str] = []
        if not causal_available:
            unavailable.extend(["causal outcome prediction"])
        if argumentative_status is None:
            unavailable.append("argumentative acceptance")
        baseline_outcome = None
        if causal_available:
            baseline_world = self.model.evaluate(
                exogenous=self.observations
            )
            baseline_outcome = baseline_world[self.outcome_variable]

        evaluations: List[CandidateEvaluation] = []
        for candidate in candidates:
            if causal_available:
                result = evaluate_action(
                    self.jim,
                    self.model,
                    self.observations,
                    candidate.interventions,
                )
                predicted_outcome = result.world[self.outcome_variable]
            else:
                facts = dict(self.observations)
                facts.update(
                    {
                        name: value
                        for name, value in candidate.interventions.items()
                    }
                )
                result = _result_from_facts(
                    self.jim, facts, candidate.interventions
                )
                predicted_outcome = None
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
            evaluations.append(
                build_candidate_evaluation(
                    candidate,
                    result,
                    criteria,
                    argumentative_status=argumentative_status,
                    predicted_outcome=predicted_outcome,
                    baseline_outcome=baseline_outcome,
                    outcome_orientation=self.outcome_orientation,
                    evidence_quality={
                        candidate.action_id: (
                            "KNOWN" if causal_available else "OBSERVATION_ONLY"
                        )
                    },
                    reasoning_completeness="COMPLETE",
                )
            )
        engine = DecisionEngine(
            self.jim,
            self.model,
            self.observations,
            stakeholder_authority=self.stakeholder_authority,
            risk=self.risk,
        )
        decision = engine.decide_from_evaluations(
            evaluations,
            policy=policy,
            evidence_extra={
                "adapter_configuration": configuration,
                "information_regime": regime,
                "unavailable_information": list(unavailable),
            },
        )
        return AdapterResult(
            configuration=configuration,
            applicable=True,
            information_regime=regime,
            decision=decision,
            unavailable_information=unavailable,
            reason=decision.reason,
        )
