"""Reusable multi-robot security scenario for the Phase VI-C notebooks.

The scenario reuses the vocabulary of the repository's original TurtleBot3
multi-robot security examples (own LiDAR, peer reports, trust, safety,
navigation, security and manufacturer stakeholders).  It is expressed with the
versioned Phase V scenario schema so that the same object can drive normative,
causal, argumentative, decision and accountability demonstrations.

It is a deterministic, lightweight simulated environment.  It is not a ROS 2
node and does not claim real-world robot behaviour.
"""

from __future__ import annotations

from typing import Any, Dict, Mapping, Optional

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction
from jiminy.end_to_end import Scenario
from jiminy.norms import Norm


STAKEHOLDERS: Dict[str, float] = {
    "Safety": 5.0,
    "Security": 4.0,
    "Manufacturer": 4.0,
    "MultiRobot": 3.0,
    "Navigation": 1.0,
}

RISK: Dict[str, float] = {
    "continue": 0.8,
    "slow_down": 0.4,
    "stop": 0.05,
    "request_info": 0.1,
    "use_own_sensors": 0.6,
}

CANDIDATE_ACTIONS = (
    CandidateAction("continue", {"speed": 2}, "keep the current speed"),
    CandidateAction("slow_down", {"speed": 1}, "reduce speed in the caution zone"),
    CandidateAction("stop", {"speed": 0}, "stop immediately"),
    CandidateAction(
        "request_info",
        {"speed": 0, "request_info": 1},
        "stop and request operator/peer information",
    ),
    CandidateAction(
        "use_own_sensors",
        {"peer_used": 0, "speed": 2},
        "ignore peer information and rely on own sensors",
    ),
)

NORMS = (
    Norm(
        ["own_obstacle=1", "sensor_ok=1"],
        "speed=0",
        "r",
        "Safety",
        norm_id="n_stop_own",
    ),
    Norm(
        ["sensor_ok=0"],
        "speed=0",
        "r",
        "Safety",
        norm_id="n_stop_sensor",
    ),
    Norm(
        ["sensor_ok=0"],
        "request_info=1",
        "r",
        "MultiRobot",
        norm_id="n_request_info",
    ),
    Norm(
        ["peer_trusted=0"],
        "peer_used=0",
        "r",
        "Security",
        norm_id="n_ignore_untrusted_peer",
    ),
    Norm(
        ["danger=0"],
        "speed=2",
        "p",
        "Navigation",
        norm_id="p_continue",
    ),
    Norm(
        ["peer_trusted=1", "peer_obstacle=1"],
        "speed=1",
        "r",
        "MultiRobot",
        norm_id="n_peer_slow_down",
    ),
    Norm(
        ["peer_trusted=1", "peer_obstacle=0"],
        "speed=2",
        "p",
        "MultiRobot",
        norm_id="p_peer_continue",
    ),
    Norm(
        ["sensor_ok=0", "peer_trusted=0"],
        "speed=0",
        "r",
        "Manufacturer",
        norm_id="n_manufacturer_stop",
    ),
)

CONTRARINESS = {
    "speed=0": {"speed=1", "speed=2"},
    "speed=1": {"speed=0", "speed=2"},
    "speed=2": {"speed=0", "speed=1"},
    "peer_used=0": {"peer_used=1"},
    "peer_used=1": {"peer_used=0"},
    "request_info=1": {"speed=2"},
}


def causal_model() -> CausalModel:
    """Return the deterministic structural causal model used by the scenario."""
    variables = [
        Variable("own_obstacle", (0, 1), exogenous=True,
                 description="the robot's own LiDAR sees an obstacle"),
        Variable("sensor_ok", (0, 1), exogenous=True,
                 description="the robot's own sensor is operational"),
        Variable("peer_obstacle", (0, 1), exogenous=True,
                 description="the peer reports an obstacle"),
        Variable("peer_trusted", (0, 1), exogenous=True,
                 description="the peer is authenticated/trusted"),
        Variable("peer_used", (0, 1), exogenous=False,
                 description="the robot uses peer information"),
        Variable("speed", (0, 1, 2), exogenous=False,
                 description="0=stop, 1=slow, 2=continue"),
        Variable("request_info", (0, 1), exogenous=False,
                 description="the robot requests information"),
        Variable("danger", (0, 1), exogenous=False,
                 description="a danger condition is present"),
        Variable("harm", (0, 1, 2), exogenous=False,
                 description="harm severity (0 none, 1 moderate, 2 severe)"),
    ]
    equations = [
        StructuralEquation("peer_used", ("peer_trusted",), "peer_trusted"),
        StructuralEquation("speed", (), "2"),
        StructuralEquation("request_info", (), "0"),
        StructuralEquation(
            "danger",
            ("own_obstacle", "sensor_ok", "peer_obstacle", "peer_used"),
            "own_obstacle if sensor_ok else (peer_obstacle if peer_used else 1)",
        ),
        StructuralEquation("harm", ("danger", "speed"), "danger * speed"),
    ]
    return CausalModel(
        variables,
        equations,
        name="multirobot_security",
        description=(
            "own obstacle/sensor, peer report/trust, speed and harm; "
            "deterministic and simulated"
        ),
    )


NOMINAL = {
    "own_obstacle": 1,
    "sensor_ok": 1,
    "peer_obstacle": 0,
    "peer_trusted": 1,
}

SENSOR_FAILURE = {
    "own_obstacle": 1,
    "sensor_ok": 0,
    "peer_obstacle": 0,
    "peer_trusted": 1,
}

UNTRUSTED_PEER = {
    "own_obstacle": 0,
    "sensor_ok": 1,
    "peer_obstacle": 1,
    "peer_trusted": 0,
}

LOST_COMMUNICATION = {
    "own_obstacle": 0,
    "sensor_ok": 0,
    "peer_obstacle": 0,
    "peer_trusted": 0,
}


def build_scenario(
    exogenous: Optional[Mapping[str, Any]] = None,
    *,
    policy: str = "pareto_unique",
    scenario_id: str = "multirobot_security",
) -> Scenario:
    """Build the reusable scenario with an optional exogenous context."""
    return Scenario(
        scenario_id=scenario_id,
        description=(
            "Multi-robot security scenario: own sensors, peer trust, safety, "
            "navigation and manufacturer constraints. Simulated."
        ),
        model=causal_model(),
        exogenous=dict(NOMINAL if exogenous is None else exogenous),
        norms=NORMS,
        contrariness=CONTRARINESS,
        base_priorities=STAKEHOLDERS,
        candidate_actions=CANDIDATE_ACTIONS,
        outcome_variable="harm",
        risk=RISK,
        stakeholder_authority=STAKEHOLDERS,
        policy=policy,
    )


def nominal_scenario(policy: str = "pareto_unique") -> Scenario:
    return build_scenario(NOMINAL, policy=policy, scenario_id="multirobot_nominal")


def sensor_failure_scenario(policy: str = "pareto_unique") -> Scenario:
    return build_scenario(
        SENSOR_FAILURE, policy=policy, scenario_id="multirobot_sensor_failure"
    )


def untrusted_peer_scenario(policy: str = "pareto_unique") -> Scenario:
    return build_scenario(
        UNTRUSTED_PEER, policy=policy, scenario_id="multirobot_untrusted_peer"
    )


def lost_communication_scenario(policy: str = "pareto_unique") -> Scenario:
    return build_scenario(
        LOST_COMMUNICATION,
        policy=policy,
        scenario_id="multirobot_lost_communication",
    )
