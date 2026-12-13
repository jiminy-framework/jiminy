"""Tests for the isolated ROS 2 adapter (no rclpy required)."""

from __future__ import annotations

import pytest

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.engine import Jiminy
from jiminy.norms import Norm
from jiminy.ros2_adapter import (
    Ros2Adapter,
    Ros2AdapterError,
    observation_to_fact,
)


def obstacle_model():
    return CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("sensor_ok", (0, 1), exogenous=True),
            Variable("brake", (0, 1)),
            Variable("danger", (0, 1)),
            Variable("collision", (0, 1)),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation(
                "danger", ("obstacle", "sensor_ok"), expression="obstacle and sensor_ok"
            ),
            StructuralEquation(
                "collision", ("brake", "danger"), expression="(1 - brake) * danger"
            ),
        ],
        name="obstacle",
    )


def obstacle_jiminy():
    norms = [
        Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
        Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
    ]
    return Jiminy(
        norms,
        {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities={"Safety": 5, "Navigation": 1},
        meta_priorities=[],
    )


def adapter():
    return Ros2Adapter(obstacle_jiminy(), obstacle_model())


def test_observation_translation():
    obs = adapter().observation(
        {"variable": "obstacle", "value": 1, "frame_id": "base_link"}
    )
    assert obs.variable == "obstacle"
    assert obs.value == 1
    assert obs.frame_id == "base_link"
    assert observation_to_fact(obs) == "obstacle=1"


def test_unknown_observation_variable_is_rejected():
    with pytest.raises(Ros2AdapterError):
        adapter().observation({"variable": "nope", "value": 1})


def test_decision_request_returns_advisory_response():
    response = adapter().handle_decision_request(
        {
            "request_id": "req-1",
            "exogenous": {"obstacle": 1, "sensor_ok": 1},
            "candidates": [
                {"action_id": "stop", "interventions": {"brake": 1}},
                {"action_id": "go", "interventions": {"brake": 0}},
            ],
            "policy": "pareto_unique",
            "stakeholder_authority": {"Safety": 5, "Navigation": 1},
        }
    )
    assert response["request_id"] == "req-1"
    assert response["selected"] == "stop"
    assert response["abstained"] is False
    assert response["advisory"] is True
    assert "not performed" in response["actuation"]
    assert response["provenance"]["decision_policy"] == "pareto_unique"


def test_incomparable_request_abstains():
    response = adapter().handle_decision_request(
        {
            "request_id": "req-2",
            "exogenous": {"obstacle": 1, "sensor_ok": 1},
            "candidates": [
                {"action_id": "stop", "interventions": {"brake": 1}},
                {"action_id": "go", "interventions": {"brake": 0}},
            ],
            "policy": "pareto_unique",
            "risk": {"stop": 0.5, "go": 0.0},
            "stakeholder_authority": {"Safety": 5, "Navigation": 1},
        }
    )
    assert response["abstained"] is True
    assert response["selected"] is None
    assert set(response["unresolved"]) == {"stop", "go"}


def test_causal_query_and_accountability_event():
    ad = adapter()
    causal = ad.handle_causal_query(
        {"obstacle": 1, "sensor_ok": 1}, "collision", {"brake": 1}
    )
    assert causal["value"] == 0
    assert causal["model_hash"].startswith("M")

    response = ad.handle_decision_request(
        {
            "request_id": "req-3",
            "exogenous": {"obstacle": 1, "sensor_ok": 1},
            "candidates": [{"action_id": "stop", "interventions": {"brake": 1}}],
        }
    )
    event = ad.accountability_event(response)
    assert event["kind"] == "accountability_event"
    assert event["request_id"] == "req-3"
    assert event["advisory"] is True
