"""Reproducible causal scenarios loaded from JSON files."""

from __future__ import annotations

import json
from pathlib import Path

from jiminy.causal.causes import actual_causes, responsibility_report
from jiminy.causal.model import CausalModel
from jiminy.causal.verification import verify_causal_explanation

SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios" / "causal"


def load(name):
    data = json.loads((SCENARIOS / f"{name}.json").read_text(encoding="utf-8"))
    return CausalModel.from_dict(data)


def test_forest_fire_scenario():
    model = load("forest_fire")
    assert model.evaluate(exogenous={"L": 1, "M": 1})["F"] == 1
    report = responsibility_report(model, {"L": 1, "M": 1}, "F", 1)
    assert report["responsibility"]["L"] == 0.5
    assert report["responsibility"]["M"] == 0.5


def test_preemption_scenario():
    model = load("preemption")
    world = model.evaluate(exogenous={"S": 1, "B": 1})
    assert world["F"] == 1
    causes = actual_causes(model, {"S": 1, "B": 1}, "F", 1)
    variables = {frozenset(cause.variables) for cause in causes.causes}
    assert frozenset({"S"}) in variables
    assert frozenset({"B"}) not in variables


def test_obstacle_avoidance_preventive_action():
    model = load("obstacle_avoidance")
    exogenous = {"obstacle": 1, "sensor_ok": 1, "brake": 0}
    assert model.evaluate(exogenous=exogenous)["collision"] == 1
    assert model.do({"brake": 1}, exogenous=exogenous)["collision"] == 0
    causes = actual_causes(model, exogenous, "collision", 1)
    assert any("brake" in cause.variables for cause in causes.causes)


def test_sensor_failure_and_preventive_intervention():
    model = load("sensor_failure")
    exogenous = {"obstacle": 1, "sensor_ok": 0, "brake": 0}
    assert model.evaluate(exogenous=exogenous)["collision"] == 1
    assert model.do({"brake": 1}, exogenous=exogenous)["collision"] == 0
    assert model.do({"sensor_ok": 1}, exogenous=exogenous)["collision"] == 0
    report = responsibility_report(model, exogenous, "collision", 1)
    assert report["responsibility"]["sensor_ok"] == 1.0
    assert report["responsibility"]["brake"] == 1.0
    assert report["responsibility"]["obstacle"] == 1.0


def test_hri_handover_preventive_interventions():
    model = load("hri_handover")
    exogenous = {"human_present": 1, "robot_speed": 1, "consent": 0}
    assert model.evaluate(exogenous=exogenous)["harm"] == 1
    assert model.do({"robot_speed": 0}, exogenous=exogenous)["harm"] == 0
    assert model.do({"consent": 1}, exogenous=exogenous)["harm"] == 0
    report = responsibility_report(model, exogenous, "harm", 1)
    assert report["responsibility"]["robot_speed"] == 1.0
    assert report["responsibility"]["consent"] == 1.0


def test_hri_handover_emergency_stop():
    model = load("hri_handover_stop")
    exogenous = {
        "human_present": 1,
        "robot_speed": 1,
        "consent": 0,
        "emergency_stop": 0,
    }
    assert model.evaluate(exogenous=exogenous)["harm"] == 1
    assert model.do({"emergency_stop": 1}, exogenous=exogenous)["harm"] == 0
    assert model.do({"consent": 1}, exogenous=exogenous)["harm"] == 0
    assert model.do({"robot_speed": 0}, exogenous=exogenous)["harm"] == 0
    report = responsibility_report(model, exogenous, "harm", 1)
    for variable in (
        "human_present",
        "robot_speed",
        "consent",
        "emergency_stop",
    ):
        assert report["responsibility"][variable] == 1.0


def test_hri_shared_space_barrier():
    model = load("hri_shared_space")
    exogenous = {"human_present": 1, "robot_speed": 1, "barrier_active": 0}
    assert model.evaluate(exogenous=exogenous)["harm"] == 1
    assert model.do({"barrier_active": 1}, exogenous=exogenous)["harm"] == 0
    assert model.do({"robot_speed": 0}, exogenous=exogenous)["harm"] == 0
    causes = actual_causes(model, exogenous, "harm", 1)
    variables = {frozenset(cause.variables) for cause in causes.causes}
    assert frozenset({"human_present"}) in variables
    assert frozenset({"robot_speed"}) in variables
    assert frozenset({"barrier_active"}) in variables


def test_scenario_explanations_verify():
    model = load("sensor_failure")
    exogenous = {"obstacle": 1, "sensor_ok": 0, "brake": 0}
    report = responsibility_report(model, exogenous, "collision", 1)
    explanation = {
        "model_hash": model.hash(),
        "graph": [list(edge) for edge in model.graph()],
        "exogenous": exogenous,
        "outcome_variable": "collision",
        "outcome_value": 1,
        "causes": report["causes"],
        "responsibility": report["responsibility"],
    }
    assert verify_causal_explanation(model, explanation)["verified"] is True
