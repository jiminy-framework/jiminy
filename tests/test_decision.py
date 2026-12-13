"""Tests for the optional decision-making subsystem (Phase IV §8)."""

from __future__ import annotations

import pytest

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import (
    CandidateAction,
    DecisionEngine,
    DecisionError,
)
from jiminy.engine import Jiminy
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
                "detected", ("obstacle", "sensor_ok"), expression="obstacle and sensor_ok"
            ),
            StructuralEquation("danger", ("detected",), expression="detected"),
            StructuralEquation(
                "collision", ("brake", "danger"), expression="(1 - brake) * danger"
            ),
        ],
        name="obstacle",
    )


def obstacle_engine():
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
        CandidateAction("stop", {"brake": 1}, "brake to avoid the obstacle"),
        CandidateAction("go", {"brake": 0}, "keep moving"),
    ]


def engine(risk=None, hard_constraints=None):
    return DecisionEngine(
        obstacle_engine(),
        obstacle_model(),
        {"obstacle": 1, "sensor_ok": 1},
        stakeholder_authority={"Safety": 5, "Navigation": 1},
        risk=risk,
        hard_constraints=hard_constraints,
    )


def test_dominating_action_is_selected():
    decision = engine().decide(candidates(), policy="pareto_unique")
    assert decision.abstained is False
    assert decision.selected.action_id == "stop"
    assert decision.pareto_frontier == ["stop"]
    assert decision.unresolved == []


def test_incomparable_actions_are_not_silently_resolved():
    # stop has higher authority but higher risk; go has lower risk but lower
    # authority.  Neither Pareto-dominates the other.
    decision = engine(risk={"stop": 0.5, "go": 0.0}).decide(
        candidates(), policy="pareto_unique"
    )
    assert decision.abstained is True
    assert decision.selected is None
    assert set(decision.pareto_frontier) == {"stop", "go"}
    assert set(decision.unresolved) == {"stop", "go"}


def test_lexicographic_policy_resolves_incomparable_explicitly():
    decision = engine(risk={"stop": 0.5, "go": 0.0}).decide(
        candidates(), policy="lexicographic"
    )
    assert decision.abstained is False
    assert decision.selected.action_id == "go"
    assert set(decision.unresolved) == {"stop", "go"}
    assert decision.evidence["resolved_incomparable_by"] == "lexicographic"


def test_hard_constraint_excludes_candidate():
    def no_braking(candidate, result):
        return candidate.action_id != "stop"

    decision = engine(hard_constraints=no_braking).decide(
        candidates(), policy="pareto_unique"
    )
    assert decision.abstained is False
    assert decision.selected.action_id == "go"
    assert decision.evidence["excluded"] == [
        {"action_id": "stop", "reason": "violates a hard constraint"}
    ]


def test_explicit_abstention_policy():
    decision = engine().decide(candidates(), policy="abstain")
    assert decision.abstained is True
    assert decision.selected is None
    assert decision.reason == "explicit abstention policy"


def test_no_candidates_abstains():
    decision = engine().decide([], policy="pareto_unique")
    assert decision.abstained is True
    assert decision.selected is None


def test_duplicate_action_ids_are_rejected():
    duplicate = [
        CandidateAction("stop", {"brake": 1}),
        CandidateAction("stop", {"brake": 0}),
    ]
    with pytest.raises(DecisionError):
        engine().decide(duplicate)


def test_unknown_policy_is_rejected():
    with pytest.raises(DecisionError):
        engine().decide(candidates(), policy="bogus")


def test_selected_decision_includes_policy_and_evidence():
    decision = engine().decide(candidates(), policy="pareto_unique")
    assert decision.provenance is not None
    assert decision.provenance["decision_policy"] == "pareto_unique"
    assert "decision_criteria" in decision.provenance
    assert decision.provenance["pareto_frontier"] == ["stop"]
    assert decision.evidence["criteria_order"][0] == "violations (min)"
