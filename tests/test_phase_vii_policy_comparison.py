"""Phase VII decision-policy comparison regressions."""

from __future__ import annotations

from pathlib import Path

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction, policy_identifiers
from jiminy.end_to_end import Scenario
from jiminy.evaluation.policy_comparison import (
    compare_policies,
    evaluate_policy_on_scenario,
    run_policy_comparison,
    to_markdown,
)
from jiminy.norms import Norm

REPO_ROOT = Path(__file__).resolve().parents[1]


def _scenario():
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
        name="policy_comparison",
    )
    return Scenario(
        scenario_id="policy_comparison",
        description="policy comparison fixture",
        model=model,
        exogenous={"ctx": 1},
        norms=[
            Norm(["ctx=1"], "a=1", "r", "Low", norm_id="n_a"),
            Norm(["ctx=1"], "b=1", "r", "High", norm_id="n_b"),
        ],
        contrariness={"a=1": {"b=1"}, "b=1": {"a=1"}},
        base_priorities={"Low": 1, "High": 5},
        candidate_actions=[
            CandidateAction("A", {"a": 1}),
            CandidateAction("B", {"b": 1}),
        ],
        outcome_variable="outcome",
        risk={},
        stakeholder_authority={"Low": 1, "High": 1},
        policy="lexicographic",
    )


def _safe_scenario():
    model = CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("brake", (0, 1)),
            Variable("danger", (0, 1)),
            Variable("collision", (0, 1)),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation(
                "danger", ("obstacle",), expression="obstacle"
            ),
            StructuralEquation(
                "collision",
                ("danger", "brake"),
                expression="danger and (1 - brake)",
            ),
        ],
        name="safe",
    )
    return Scenario(
        scenario_id="safe",
        description="a safe candidate exists",
        model=model,
        exogenous={"obstacle": 1},
        norms=[
            Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
        ],
        contrariness={"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        base_priorities={"Safety": 5},
        candidate_actions=[
            CandidateAction("stop", {"brake": 1}),
            CandidateAction("go", {"brake": 0}),
        ],
        outcome_variable="collision",
        risk={},
        stakeholder_authority={"Safety": 5},
        policy="lexicographic",
    )


def test_all_nine_policies_are_evaluated_on_the_same_inputs():
    scenario = _scenario()
    result = compare_policies([scenario])
    assert result["policies"] == list(policy_identifiers())
    assert len(result["policies"]) == 9
    assert len(result["rows"]) == 9
    assert len(result["aggregates"]) == 9
    statuses = {
        row["argumentative_status_selected"] for row in result["rows"]
    }
    # Every policy receives the same argumentative status map.
    assert result["argumentation"][scenario.scenario_id]["candidate_status"] == {
        "A": "REJECTED",
        "B": "ACCEPTED",
    }


def test_conditional_and_over_all_metrics_have_explicit_denominators():
    result = compare_policies([_scenario()])
    for aggregate in result["aggregates"]:
        assert aggregate["decision_opportunities"] == 1
        assert aggregate["conditional_on_selection"]["count"] <= 1
        assert aggregate["over_all_opportunities"]["count"] == 1
        assert "harmful_abstention_rate" in aggregate["over_all_opportunities"]
        assert aggregate["latency_seconds"]["count"] == 1


def test_abstain_policy_is_flagged_as_harmful_when_a_safe_alternative_exists():
    scenario = _safe_scenario()
    row = evaluate_policy_on_scenario(
        scenario,
        "abstain",
        argumentative_status={"stop": "ACCEPTED", "go": "REJECTED"},
    )
    assert row["abstained"] is True
    assert row["harmful_abstention"] is True


def test_argumentation_first_selects_accepted_candidate():
    scenario = _scenario()
    row = evaluate_policy_on_scenario(
        scenario,
        "argumentation_first",
        argumentative_status={"A": "REJECTED", "B": "ACCEPTED"},
    )
    assert row["selected"] == "B"
    assert row["argumentative_justification"] is True


def test_markdown_render_contains_all_policies():
    result = compare_policies([_scenario()])
    markdown = to_markdown(result)
    for policy in policy_identifiers():
        assert policy in markdown
    assert "model-relative" in markdown


def test_run_policy_comparison_writes_json_and_markdown(tmp_path):
    result = run_policy_comparison(
        REPO_ROOT / "scenarios" / "phase_v", tmp_path
    )
    assert Path(result["files"]["json"]).exists()
    assert Path(result["files"]["markdown"]).exists()
    assert result["aggregates"]
    assert result["scenarios"]
