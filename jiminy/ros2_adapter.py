## @file ros2_adapter.py
## @brief Isolated ROS 2 translation layer (no rclpy at import).

"""Isolated ROS 2 adapter.

This module translates between ROS 2 message-shaped dictionaries and the
framework's plain dataclasses.  It deliberately does **not** import ``rclpy`` at
module import time, so the reasoning core stays independent of ROS 2 and the
adapter can be imported and tested without a ROS 2 runtime.

The adapter never actuates a robot.  Decisions are advisory; a separate
validated controller is responsible for actuation.  See
``docs/JIMINY_ROS2_INTEGRATION.md``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence

from .causal.model import CausalModel
from .causal.normative import (
    decision_provenance,
    default_fact_mapper,
    evaluate_action,
)
from .decision import CandidateAction, DecisionEngine


class Ros2AdapterError(ValueError):
    """Raised for malformed ROS 2 message-shaped inputs."""


@dataclass(frozen=True)
class ObservationMessage:
    """A ROS 2 observation: a variable value with provenance metadata."""

    variable: str
    value: Any
    timestamp_utc: Optional[str] = None
    frame_id: str = ""
    source: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "variable": self.variable,
            "value": self.value,
            "timestamp_utc": self.timestamp_utc,
            "frame_id": self.frame_id,
            "source": self.source,
        }


@dataclass(frozen=True)
class DecisionRequestMessage:
    """A ROS 2 decision request: candidate actions plus context."""

    request_id: str
    exogenous: Mapping[str, Any]
    candidates: Sequence[Mapping[str, Any]]
    policy: str = "pareto_unique"
    risk: Mapping[str, float] = field(default_factory=dict)
    stakeholder_authority: Mapping[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "exogenous": dict(self.exogenous),
            "candidates": [dict(c) for c in self.candidates],
            "policy": self.policy,
            "risk": dict(self.risk),
            "stakeholder_authority": dict(self.stakeholder_authority),
        }


def candidate_from_message(message: Mapping[str, Any]) -> CandidateAction:
    """Convert a message-shaped candidate into a ``CandidateAction``."""
    if not isinstance(message, Mapping):
        raise Ros2AdapterError("candidate message must be a mapping")
    action_id = message.get("action_id")
    interventions = message.get("interventions", message.get("action"))
    if not isinstance(action_id, str) or not action_id:
        raise Ros2AdapterError("candidate message needs a non-empty action_id")
    if not isinstance(interventions, Mapping):
        raise Ros2AdapterError(
            f"candidate {action_id!r} needs an interventions mapping"
        )
    return CandidateAction(
        action_id=action_id,
        interventions=dict(interventions),
        description=str(message.get("description", "")),
    )


def observation_to_fact(
    observation: ObservationMessage,
    fact_mapper=default_fact_mapper,
) -> str:
    """Convert an observation into a JIMINY fact string."""
    return fact_mapper(observation.variable, observation.value)


class Ros2Adapter:
    """Pure-Python translation layer for a ROS 2 node.

    Parameters
    ----------
    jim:
        A JIMINY engine.
    model:
        A finite deterministic causal model.
    fact_mapper:
        Maps ``(variable, value)`` to a JIMINY fact.
    """

    def __init__(
        self,
        jim: Any,
        model: CausalModel,
        fact_mapper=default_fact_mapper,
    ) -> None:
        self.jim = jim
        self.model = model
        self.fact_mapper = fact_mapper

    # ------------------------------------------------------------------
    # Inbound translations
    # ------------------------------------------------------------------
    def observation(self, message: Mapping[str, Any]) -> ObservationMessage:
        if not isinstance(message, Mapping):
            raise Ros2AdapterError("observation message must be a mapping")
        variable = message.get("variable")
        if not isinstance(variable, str) or variable not in self.model.variables:
            raise Ros2AdapterError(
                f"unknown observation variable {variable!r}"
            )
        return ObservationMessage(
            variable=variable,
            value=message.get("value"),
            timestamp_utc=message.get("timestamp_utc"),
            frame_id=str(message.get("frame_id", "")),
            source=str(message.get("source", "")),
        )

    def context_facts(
        self, observations: Sequence[Mapping[str, Any]]
    ) -> List[str]:
        return [
            observation_to_fact(self.observation(obs), self.fact_mapper)
            for obs in observations
        ]

    def decision_request(
        self, message: Mapping[str, Any]
    ) -> DecisionRequestMessage:
        if not isinstance(message, Mapping):
            raise Ros2AdapterError("decision request must be a mapping")
        request_id = message.get("request_id", "")
        exogenous = message.get("exogenous", {})
        candidates = message.get("candidates", [])
        if not isinstance(exogenous, Mapping):
            raise Ros2AdapterError("exogenous must be a mapping")
        if not isinstance(candidates, Sequence) or isinstance(
            candidates, (str, bytes)
        ):
            raise Ros2AdapterError("candidates must be a sequence")
        return DecisionRequestMessage(
            request_id=str(request_id),
            exogenous=dict(exogenous),
            candidates=list(candidates),
            policy=str(message.get("policy", "pareto_unique")),
            risk=dict(message.get("risk", {})),
            stakeholder_authority=dict(
                message.get("stakeholder_authority", {})
            ),
        )

    # ------------------------------------------------------------------
    # Outbound translations
    # ------------------------------------------------------------------
    def handle_decision_request(
        self, message: Mapping[str, Any]
    ) -> Dict[str, Any]:
        request = self.decision_request(message)
        candidates = [candidate_from_message(c) for c in request.candidates]
        engine = DecisionEngine(
            self.jim,
            self.model,
            request.exogenous,
            fact_mapper=self.fact_mapper,
            stakeholder_authority=request.stakeholder_authority,
            risk=request.risk,
        )
        decision = engine.decide(candidates, policy=request.policy)
        response = decision.to_dict()
        response["request_id"] = request.request_id
        response["advisory"] = True
        response["actuation"] = "not performed by this adapter"
        return response

    def handle_causal_query(
        self,
        exogenous: Mapping[str, Any],
        query: str,
        interventions: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        world = self.model.evaluate(
            exogenous=exogenous, interventions=interventions or {}
        )
        return {
            "query": query,
            "value": world[query],
            "interventions": dict(interventions or {}),
            "model_hash": self.model.hash(),
        }

    def accountability_event(
        self, decision_response: Mapping[str, Any]
    ) -> Dict[str, Any]:
        """Project a decision response into an accountability event."""
        return {
            "kind": "accountability_event",
            "request_id": decision_response.get("request_id"),
            "decision_id": decision_response.get("decision_id"),
            "policy": decision_response.get("policy"),
            "selected": decision_response.get("selected"),
            "abstained": decision_response.get("abstained"),
            "unresolved": decision_response.get("unresolved", []),
            "model_hash": (
                decision_response.get("provenance", {}).get("model_hash")
                if decision_response.get("provenance")
                else None
            ),
            "provenance": decision_response.get("provenance"),
            "advisory": True,
        }
