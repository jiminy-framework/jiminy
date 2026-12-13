"""Phase VI-B decision-policy, evaluation and verification regressions."""

from __future__ import annotations

import dataclasses

import pytest

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import (
    ARGUMENT_ACCEPTED,
    ARGUMENT_REJECTED,
    ARGUMENT_UNAVAILABLE,
    CandidateAction,
    DecisionEngine,
    DecisionError,
    all_policy_metadata,
    policy_identifiers,
    verify_decision,
    verify_decision_payload,
)
from jiminy.engine import Jiminy
from jiminy.explanation import build_decision_explanation, verify_explanation_record
from jiminy.norms import Norm


def obstacle_model():
    return CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("sensor_ok", (0, 1), exogenous=True),
            Variable("brake", (0, 1)),
            Variable("detected", (0, 1)),
            Variable("danger", (0, 1)),
            Variable("collision", (0, 1)),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation(
                "detected",
                ("obstacle", "sensor_ok"),
                expression="obstacle and sensor_ok",
            ),
            StructuralEquation("danger", ("detected",), expression="detected"),
            StructuralEquation(
                "collision",
                ("brake", "danger"),
                expression="(1 - brake) * danger",
            ),
        ],
        name="obstacle",
    )


def obstacle_engine(single_norm: bool = False):
    if single_norm:
        norms = [
            Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
        ]
    else:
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


def candidates():
    return [
        CandidateAction("stop", {"brake": 1}, "brake"),
        CandidateAction("go", {"brake": 0}, "keep moving"),
    ]


def engine(single_norm=False, risk=None):
    return DecisionEngine(
        obstacle_engine(single_norm),
        obstacle_model(),
        {"obstacle": 1, "sensor_ok": 1},
        stakeholder_authority={"Safety": 5, "Navigation": 1},
        risk=risk,
    )


def test_policy_registry_is_versioned_and_documented():
    identifiers = policy_identifiers()
    assert "pareto_unique" in identifiers
    assert "lexicographic" in identifiers
    assert "abstain" in identifiers
    assert "norm_first" in identifiers
    metadata = all_policy_metadata()
    for identifier, meta in metadata.items():
        assert meta["identifier"] == identifier
        assert meta["version"]
        assert meta["semantics"]
        assert "limitations" in meta


def test_historical_pareto_unique_behaviour_is_preserved():
    decision = engine().decide(candidates(), policy="pareto_unique")
    assert decision.abstained is False
    assert decision.selected.action_id == "stop"
    assert decision.policy_version == "1"
    assert decision.policy_metadata["identifier"] == "pareto_unique"


def test_norm_first_selects_unique_minimum_and_abstains_on_tie():
    decision = engine(single_norm=True).decide(candidates(), policy="norm_first")
    assert decision.selected.action_id == "stop"
    tied = engine().decide(candidates(), policy="norm_first")
    assert tied.abstained is True
    assert "tie" in tied.reason


def test_safety_first_minimises_risk_with_explicit_tie_break():
    decision = engine(risk={"stop": 0.5, "go": 0.0}).decide(
        candidates(), policy="safety_first"
    )
    assert decision.selected.action_id == "go"
    assert decision.evidence["tie_breaking"]


def test_causal_effectiveness_first_requires_outcome_information():
    unavailable = engine().decide(candidates(), policy="causal_effectiveness_first")
    assert unavailable.abstained is True
    assert "unavailable" in unavailable.reason
    decision = engine().decide(
        candidates(),
        policy="causal_effectiveness_first",
        outcome_variable="collision",
        baseline_outcome=1,
    )
    assert decision.selected.action_id == "stop"
    assert decision.rationale["max_outcome_improvement"] == 1.0


def test_argumentation_first_does_not_treat_unavailable_as_rejection():
    unavailable = engine().decide(candidates(), policy="argumentation_first")
    assert unavailable.abstained is True
    assert "unavailable" in unavailable.reason.lower()
    assert all(
        evaluation.argumentative_status == ARGUMENT_UNAVAILABLE
        for evaluation in unavailable.evaluations
    )
    rejected = engine().decide(
        candidates(),
        policy="argumentation_first",
        argumentative_status={
            "stop": ARGUMENT_REJECTED,
            "go": ARGUMENT_REJECTED,
        },
    )
    assert rejected.abstained is True
    accepted = engine(single_norm=True).decide(
        candidates(),
        policy="argumentation_first",
        argumentative_status={
            "stop": ARGUMENT_ACCEPTED,
            "go": ARGUMENT_REJECTED,
        },
    )
    assert accepted.selected.action_id == "stop"


def test_conservative_policy_requires_zero_violations_and_no_avoidable_harm():
    decision = engine(single_norm=True).decide(
        candidates(),
        policy="conservative",
        outcome_variable="collision",
        baseline_outcome=1,
    )
    assert decision.selected.action_id == "stop"
    both_acceptable = DecisionEngine(
        obstacle_engine(single_norm=True),
        obstacle_model(),
        {"obstacle": 0, "sensor_ok": 1},
        stakeholder_authority={"Safety": 5},
        risk={"stop": 0.0, "go": 0.0},
    ).decide(
        candidates(),
        policy="conservative",
        outcome_variable="collision",
        baseline_outcome=0,
    )
    assert both_acceptable.abstained is True


def test_candidate_evaluation_records_missing_information_explicitly():
    decision = engine().decide(candidates(), policy="pareto_unique")
    evaluations = decision.evaluations
    assert len(evaluations) == 2
    for evaluation in evaluations:
        assert evaluation.argumentative_status == ARGUMENT_UNAVAILABLE
        assert evaluation.evidence_quality
        assert evaluation.reasoning_completeness
        assert evaluation.to_dict()["criteria"]


def test_verify_decision_accepts_valid_and_rejects_tampering():
    decision = engine(single_norm=True).decide(
        candidates(),
        policy="pareto_unique",
        outcome_variable="collision",
        baseline_outcome=1,
    )
    report = verify_decision(
        decision,
        stakeholder_authority={"Safety": 5, "Navigation": 1},
        risk={},
    )
    assert report["valid"] is True
    assert report["policy_conformance"] is True
    assert report["taxonomy"]["policy_conformance"] == "PASS"

    wrong_frontier = dataclasses.replace(
        decision, pareto_frontier=["go"]
    )
    assert verify_decision(wrong_frontier)["valid"] is False

    wrong_version = dataclasses.replace(decision, policy_version="999")
    assert verify_decision(wrong_version)["valid"] is False


def test_decision_explanation_verification_checks_policy_conformance():
    decision = engine(single_norm=True).decide(
        candidates(),
        policy="pareto_unique",
        outcome_variable="collision",
        baseline_outcome=1,
    )
    explanation = build_decision_explanation(decision)
    report = verify_explanation_record(explanation)
    assert report["valid"] is True
    assert report["taxonomy"]["policy_conformance"] == "PASS"
    assert "policy_reapplication" in report["taxonomy"]["verification_methods"]

    explanation.payload["selected"] = "go"
    tampered = verify_explanation_record(explanation)
    assert tampered["valid"] is False
    assert tampered["taxonomy"]["policy_conformance"] == "FAIL"


def test_verify_decision_payload_reports_unknown_for_missing_evaluations():
    payload = {
        "policy": "pareto_unique",
        "selected": "stop",
        "abstained": False,
        "pareto_frontier": ["stop"],
        "ranked": [
            {"action_id": "stop", "criteria": {"violations": 0, "activated": 1, "authority": 5, "risk": 0}},
            {"action_id": "go", "criteria": {"violations": 1, "activated": 1, "authority": 1, "risk": 0}},
        ],
    }
    report = verify_decision_payload(payload)
    assert report["checks"]["policy_conformance"] is True
    assert report["taxonomy"]["search_completeness"] == "UNKNOWN"


def test_unknown_policy_is_rejected():
    with pytest.raises(DecisionError):
        engine().decide(candidates(), policy="bogus")
