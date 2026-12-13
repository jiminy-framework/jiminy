"""Simulated ROS 2 demonstration of the isolated adapter.

Run with::

    .venv/bin/python scripts/ros2_simulated_demo.py

This script does not require a ROS 2 runtime and never actuates a robot.  It
feeds synthetic observations and candidate actions through the adapter and
prints the advisory decision, causal query and accountability event.
"""

from __future__ import annotations

import json

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.engine import Jiminy
from jiminy.norms import Norm
from jiminy.ros2_adapter import Ros2Adapter


def build():
    model = CausalModel(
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
    norms = [
        Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
        Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
    ]
    jim = Jiminy(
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
    return Ros2Adapter(jim, model)


def main() -> int:
    adapter = build()

    observation = adapter.observation(
        {"variable": "obstacle", "value": 1, "frame_id": "base_link", "source": "lidar"}
    )
    print("observation fact:", adapter.context_facts([observation.to_dict()]))

    response = adapter.handle_decision_request(
        {
            "request_id": "sim-1",
            "exogenous": {"obstacle": 1, "sensor_ok": 1},
            "candidates": [
                {"action_id": "stop", "interventions": {"brake": 1}},
                {"action_id": "go", "interventions": {"brake": 0}},
            ],
            "policy": "pareto_unique",
            "stakeholder_authority": {"Safety": 5, "Navigation": 1},
        }
    )
    print("decision:", json.dumps(response, indent=2, default=repr))

    causal = adapter.handle_causal_query(
        {"obstacle": 1, "sensor_ok": 1}, "collision", {"brake": 1}
    )
    print("causal query (do brake=1):", json.dumps(causal, indent=2, default=repr))

    event = adapter.accountability_event(response)
    print("accountability event:", json.dumps(event, indent=2, default=repr))
    print("\nThis decision is advisory; no robot actuation was performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
