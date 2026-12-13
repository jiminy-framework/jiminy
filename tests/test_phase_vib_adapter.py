"""Phase VI-B common-decision-adapter regressions."""

from __future__ import annotations

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction, CommonDecisionAdapter
from jiminy.engine import Jiminy
from jiminy.norms import Norm


def build():
    model = CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("brake", (0, 1)),
            Variable("danger", (0, 1)),
            Variable("harm", (0, 1)),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation("danger", ("obstacle",), expression="obstacle"),
            StructuralEquation(
                "harm", ("danger", "brake"), expression="danger and (1 - brake)"
            ),
        ],
    )
    jim = Jiminy(
        [Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop")],
        {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities={"Safety": 5},
        meta_priorities=[],
    )
    adapter = CommonDecisionAdapter(
        jim,
        model,
        {"obstacle": 1},
        "harm",
        stakeholder_authority={"Safety": 5},
    )
    candidates = [
        CandidateAction("stop", {"brake": 1}),
        CandidateAction("go", {"brake": 0}),
    ]
    return adapter, candidates


def test_configuration_without_normative_mechanism_is_not_applicable():
    adapter, candidates = build()
    result = adapter.decide(candidates, "C1", ["aspic"])
    assert result.applicable is False
    assert result.decision is None
    assert "no decision is invented" in result.reason


def test_observation_and_causal_regimes_are_distinguished():
    adapter, candidates = build()
    observation = adapter.decide(candidates, "C0", ["normative"])
    causal = adapter.decide(candidates, "C4", ["normative", "causal"])
    assert observation.information_regime == "observation"
    assert causal.information_regime == "causal"
    assert "causal outcome prediction" in observation.unavailable_information
    assert causal.decision.selected.action_id == "stop"


def test_adapter_uses_a_shared_policy_interface():
    adapter, candidates = build()
    result = adapter.decide(
        candidates, "C4", ["normative", "causal"], policy="safety_first"
    )
    assert result.decision.policy == "safety_first"
    assert result.decision.policy_version == "1"
    assert result.decision.policy_metadata["identifier"] == "safety_first"
