"""Phase VI-B reasoning-coordinator and budget regressions."""

from __future__ import annotations

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.observation import ObservationQuality, observation_set_from_mapping
from jiminy.decision import CandidateAction
from jiminy.end_to_end import Scenario
from jiminy.norms import Norm
from jiminy.reasoning import (
    ReasoningBudget,
    ReasoningCoordinator,
    ReasoningStatus,
)


def scenario():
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
                "danger",
                ("obstacle", "sensor_ok"),
                expression="obstacle and sensor_ok",
            ),
            StructuralEquation(
                "collision",
                ("danger", "brake"),
                expression="danger and (1 - brake)",
            ),
        ],
        name="coordinator",
    )
    norms = [
        Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
        Norm(["obstacle=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
    ]
    return Scenario(
        scenario_id="coordinator",
        description="coordinator test",
        model=model,
        exogenous={"obstacle": 1, "sensor_ok": 1},
        norms=norms,
        contrariness={"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        base_priorities={"Safety": 5, "Navigation": 1},
        candidate_actions=[
            CandidateAction("stop", {"brake": 1}),
            CandidateAction("go", {"brake": 0}),
        ],
        outcome_variable="collision",
        risk={},
        stakeholder_authority={"Safety": 5, "Navigation": 1},
        policy="pareto_unique",
    )


def test_fast_path_complete_observations_selects_and_explains():
    coordinator = ReasoningCoordinator(scenario())
    result = coordinator.fast_decide()
    assert result.status is ReasoningStatus.COMPLETE
    assert result.decision is not None
    assert result.decision.selected.action_id == "stop"
    assert "decision" in result.stages
    assert "explanation" in result.stages
    assert result.explanation["payload"]["policy"] == "pareto_unique"


def test_fast_path_partial_observations_is_explicitly_inconclusive():
    coordinator = ReasoningCoordinator(scenario())
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.UNKNOWN},
    )
    result = coordinator.fast_decide(observations=observations)
    assert result.status is ReasoningStatus.INCONCLUSIVE
    assert result.decision is None
    assert result.possible_worlds["determinate"] is False


def test_fast_path_conservative_decision_under_partial_observations():
    coordinator = ReasoningCoordinator(scenario())
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.UNKNOWN},
    )
    result = coordinator.fast_decide(
        observations=observations,
        conservative=True,
        fallback_policy="conservative",
    )
    assert result.status is ReasoningStatus.COMPLETE
    assert result.decision is not None
    assert result.decision.policy == "conservative"


def test_budget_timeout_is_explicit_and_never_complete():
    coordinator = ReasoningCoordinator(
        scenario(), budget=ReasoningBudget(deadline_seconds=0)
    )
    result = coordinator.fast_decide()
    assert result.status is ReasoningStatus.TIMEOUT
    assert result.decision is None
    assert result.stages["decision"].status is ReasoningStatus.TIMEOUT


def test_deep_path_stages_are_independent_and_budgeted():
    coordinator = ReasoningCoordinator(scenario())
    fast = coordinator.fast_decide()
    assert fast.decision is not None
    deep = coordinator.deep_analyze(
        fast.decision,
        stages=(
            "responsibility",
            "certificate",
            "completeness",
            "accountability",
            "replay",
        ),
    )
    assert deep.status is ReasoningStatus.COMPLETE
    for stage in (
        "responsibility",
        "certificate",
        "completeness",
        "accountability",
        "replay",
    ):
        assert stage in deep.stages
        assert deep.stages[stage].status is ReasoningStatus.COMPLETE
    assert deep.stages["replay"].value["verified"] is True


def test_blame_requires_explicit_prior():
    coordinator = ReasoningCoordinator(scenario())
    fast = coordinator.fast_decide()
    deep = coordinator.deep_analyze(
        fast.decision, stages=("blame",), prior=None
    )
    assert deep.stages["blame"].status is ReasoningStatus.INCONCLUSIVE
    assert deep.status is ReasoningStatus.INCONCLUSIVE


def test_incomplete_search_is_not_presented_as_complete():
    coordinator = ReasoningCoordinator(
        scenario(), budget=ReasoningBudget(max_causal_worlds=5)
    )
    fast = coordinator.fast_decide()
    deep = coordinator.deep_analyze(
        fast.decision, stages=("actual_causes",)
    )
    assert deep.stages["actual_causes"].status is ReasoningStatus.RESOURCE_LIMIT
    assert deep.status is ReasoningStatus.PARTIAL
