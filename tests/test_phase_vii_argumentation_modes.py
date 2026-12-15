"""Phase VII ASPIC+ integration-mode regressions.

These tests demonstrate that, historically, the fast path never supplied an
argumentative status to the decision engine (``argumentation_first`` always
abstained), and that the explicit integration modes change that behaviour while
preserving the historical default.
"""

from __future__ import annotations

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction
from jiminy.end_to_end import Scenario
from jiminy.norms import Norm
from jiminy.reasoning import (
    ArgumentationMode,
    ReasoningCoordinator,
    ReasoningStatus,
)


def _scenario(base_priorities, stakeholder_authority):
    """Two contrary obligations owned by two stakeholders.

    The causal decision criteria are symmetric (same violations, risk and
    authority) so the causal tie-break is ``action_id``; argumentation resolves
    the conflict in favour of the higher-authority stakeholder.
    """
    model = CausalModel(
        [
            Variable("ctx", (0, 1), exogenous=True),
            Variable("a", (0, 1)),
            Variable("b", (0, 1)),
            Variable("outcome", (0, 1, 2)),
        ],
        [
            StructuralEquation("a", (), expression="0"),
            StructuralEquation("b", (), expression="0"),
            StructuralEquation("outcome", ("a", "b"), expression="a + b"),
        ],
        name="argumentation_modes",
    )
    norms = [
        Norm(["ctx=1"], "a=1", "r", "Low", norm_id="n_a"),
        Norm(["ctx=1"], "b=1", "r", "High", norm_id="n_b"),
    ]
    return Scenario(
        scenario_id="argumentation_modes",
        description="argumentation integration-mode test",
        model=model,
        exogenous={"ctx": 1},
        norms=norms,
        contrariness={"a=1": {"b=1"}, "b=1": {"a=1"}},
        base_priorities=dict(base_priorities),
        candidate_actions=[
            CandidateAction("A", {"a": 1}),
            CandidateAction("B", {"b": 1}),
        ],
        outcome_variable="outcome",
        risk={},
        stakeholder_authority=dict(stakeholder_authority),
        policy="lexicographic",
    )


def _scenario_equal_authority():
    return _scenario(
        base_priorities={"Low": 5, "High": 1},
        stakeholder_authority={"Low": 1, "High": 1},
    )


def _scenario_high_authority():
    return _scenario(
        base_priorities={"Low": 1, "High": 5},
        stakeholder_authority={"Low": 1, "High": 1},
    )


def test_historical_default_omits_argumentation_and_abstains():
    coordinator = ReasoningCoordinator(_scenario_equal_authority())
    result = coordinator.fast_decide(policy="argumentation_first")
    assert "argumentation" not in result.stages
    assert result.argumentation is None
    # Historical behaviour: no argumentative status supplied -> abstention.
    assert result.decision is not None
    assert result.decision.abstained is True


def test_explanatory_mode_keeps_decision_and_attaches_record():
    coordinator = ReasoningCoordinator(
        _scenario_high_authority(),
        argumentation_mode=ArgumentationMode.EXPLANATORY,
    )
    result = coordinator.fast_decide(policy="lexicographic")
    assert result.status is ReasoningStatus.COMPLETE
    assert result.decision.selected.action_id == "A"
    assert result.argumentation is not None
    assert result.argumentation["candidate_status"] == {
        "A": "REJECTED",
        "B": "ACCEPTED",
    }
    assert "argumentation" in result.stages
    assert result.explanation["argumentation"] == result.argumentation


def test_deliberative_mode_changes_argumentation_first_selection():
    coordinator = ReasoningCoordinator(
        _scenario_high_authority(),
        argumentation_mode=ArgumentationMode.DELIBERATIVE,
    )
    result = coordinator.fast_decide(policy="argumentation_first")
    assert result.status is ReasoningStatus.COMPLETE
    assert result.decision.selected.action_id == "B"
    statuses = {
        evaluation.action_id: evaluation.argumentative_status
        for evaluation in result.decision.evaluations
    }
    assert statuses == {"A": "REJECTED", "B": "ACCEPTED"}


def test_deliberative_mode_does_not_change_policy_that_ignores_argumentation():
    coordinator = ReasoningCoordinator(
        _scenario_high_authority(),
        argumentation_mode=ArgumentationMode.DELIBERATIVE,
    )
    result = coordinator.fast_decide(policy="lexicographic")
    assert result.decision.selected.action_id == "A"


def test_restrictive_mode_excludes_argumentatively_rejected_candidate():
    coordinator = ReasoningCoordinator(
        _scenario_high_authority(),
        argumentation_mode=ArgumentationMode.RESTRICTIVE,
    )
    result = coordinator.fast_decide(policy="lexicographic")
    assert result.status is ReasoningStatus.COMPLETE
    assert result.decision.selected.action_id == "B"
    infeasible = {
        evaluation.action_id: evaluation
        for evaluation in result.decision.evaluations
        if not evaluation.feasible
    }
    assert set(infeasible) == {"A"}
    assert infeasible["A"].rejection_reason == "violates a hard constraint"
    assert result.argumentation["candidate_status"]["A"] == "REJECTED"


def test_preference_change_flips_argumentative_acceptance():
    coordinator = ReasoningCoordinator(
        _scenario_equal_authority(),
        argumentation_mode=ArgumentationMode.DELIBERATIVE,
    )
    result = coordinator.fast_decide(policy="argumentation_first")
    # Low now has the higher base authority, so n_a defeats n_b.
    assert result.decision.selected.action_id == "A"
    assert result.argumentation["candidate_status"] == {
        "A": "ACCEPTED",
        "B": "REJECTED",
    }


def test_argumentation_failure_is_explicit_and_never_silent():
    coordinator = ReasoningCoordinator(
        _scenario_high_authority(),
        argumentation_mode=ArgumentationMode.DELIBERATIVE,
        argumentation_semantics="not-a-semantics",
    )
    result = coordinator.fast_decide(policy="lexicographic")
    assert result.stages["argumentation"].status is ReasoningStatus.FAILED
    assert result.status is ReasoningStatus.PARTIAL
    assert result.decision is not None
    assert result.decision.selected.action_id == "A"
    assert any("argumentation" in error for error in result.errors)


def test_invalid_mode_is_rejected_explicitly():
    try:
        ReasoningCoordinator(_scenario_high_authority(), argumentation_mode="magic")
    except ValueError as exc:
        assert "argumentation_mode" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("invalid argumentation mode was accepted")


def test_restrictive_mode_abstains_when_all_candidates_rejected():
    model = CausalModel(
        [
            Variable("ctx", (0, 1), exogenous=True),
            Variable("a", (0, 1)),
            Variable("b", (0, 1)),
            Variable("outcome", (0, 1, 2)),
        ],
        [
            StructuralEquation("a", (), expression="0"),
            StructuralEquation("b", (), expression="0"),
            StructuralEquation("outcome", ("a", "b"), expression="a + b"),
        ],
        name="all_rejected",
    )
    scenario = Scenario(
        scenario_id="all_rejected",
        description="every candidate is argumentatively rejected",
        model=model,
        exogenous={"ctx": 1},
        norms=[
            Norm(["ctx=1"], "a=0", "r", "High", norm_id="n_not_a"),
            Norm(["ctx=1"], "b=0", "r", "High", norm_id="n_not_b"),
            Norm(["ctx=1"], "a=1", "r", "Low", norm_id="n_a"),
            Norm(["ctx=1"], "b=1", "r", "Low", norm_id="n_b"),
        ],
        contrariness={
            "a=1": {"a=0"},
            "a=0": {"a=1"},
            "b=1": {"b=0"},
            "b=0": {"b=1"},
        },
        base_priorities={"High": 5, "Low": 1},
        candidate_actions=[
            CandidateAction("A", {"a": 1}),
            CandidateAction("B", {"b": 1}),
        ],
        outcome_variable="outcome",
        risk={},
        stakeholder_authority={"High": 1, "Low": 1},
        policy="lexicographic",
    )
    coordinator = ReasoningCoordinator(
        scenario, argumentation_mode=ArgumentationMode.RESTRICTIVE
    )
    result = coordinator.fast_decide(policy="lexicographic")
    assert result.decision.abstained is True
    assert result.decision.selected is None
    assert result.argumentation["candidate_status"] == {
        "A": "REJECTED",
        "B": "REJECTED",
    }
