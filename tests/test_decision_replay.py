"""Tests for reproducible decision replay and accountability identifiers."""

from __future__ import annotations

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.normative import (
    AuditTrail,
    decision_provenance,
    evaluate_action,
    replay_decision,
)
from jiminy.engine import Jiminy
from jiminy.norms import Norm


def obstacle_model():
    return CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("moving", (0, 1), exogenous=True),
            Variable("danger", (0, 1)),
        ],
        [StructuralEquation("danger", ("obstacle",), expression="obstacle")],
        name="obstacle",
    )


def obstacle_jiminy():
    norms = [
        Norm(["danger=1"], "i_danger", "c", "Safety", norm_id="c1"),
        Norm(["i_danger"], "d_stop", "r", "Safety", norm_id="r1"),
        Norm(["moving=1"], "d_move", "r", "Navigation", norm_id="r2"),
    ]
    return Jiminy(
        norms,
        {"d_stop": {"d_move"}, "d_move": {"d_stop"}},
        {"d_stop": 10, "d_move": 1},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
    )


EXOGENOUS = {"obstacle": 1, "moving": 1}


def test_replay_reproduces_a_recorded_decision():
    model = obstacle_model()
    jim = obstacle_jiminy()
    result = evaluate_action(jim, model, EXOGENOUS, {"obstacle": 0})
    record = decision_provenance(
        result,
        decision_id="D1",
        event_id="E1",
        agent_id="robot-1",
        model_version="M1",
        norm_version="N1",
        preference_version="P1",
    )
    replay = replay_decision(record, jim, model, EXOGENOUS)
    assert replay["replayed"] is True
    assert replay["verified"] is True
    assert replay["errors"] == []
    assert all(replay["checks"].values())
    assert record["decision_id"] == "D1"
    assert record["agent_id"] == "robot-1"


def test_replay_detects_a_manipulated_world():
    model = obstacle_model()
    jim = obstacle_jiminy()
    result = evaluate_action(jim, model, EXOGENOUS, {"obstacle": 0})
    record = decision_provenance(result)
    record["world"]["danger"] = 1
    replay = replay_decision(record, jim, model, EXOGENOUS)
    assert replay["verified"] is False
    assert replay["checks"]["world_matches"] is False


def test_replay_detects_a_model_version_mismatch():
    model = obstacle_model()
    jim = obstacle_jiminy()
    result = evaluate_action(jim, model, EXOGENOUS, {"obstacle": 0})
    record = decision_provenance(result)
    record["model_hash"] = "Mdeadbeef"
    replay = replay_decision(record, jim, model, EXOGENOUS)
    assert replay["verified"] is False
    assert replay["checks"]["model_hash_matches"] is False


def test_audit_trail_replay_all_records():
    model = obstacle_model()
    jim = obstacle_jiminy()
    trail = AuditTrail()
    trail.append_result(evaluate_action(jim, model, EXOGENOUS, {"obstacle": 0}))
    trail.append_result(evaluate_action(jim, model, EXOGENOUS, {"obstacle": 1}))
    assert trail.verify_chain()["valid"] is True
    replay = trail.replay(jim, model, EXOGENOUS)
    assert replay["records"] == 2
    assert replay["all_verified"] is True
