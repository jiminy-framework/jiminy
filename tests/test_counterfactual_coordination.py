"""Tests for coordinated structural + argumentative counterfactual queries."""

from __future__ import annotations

from jiminy.causal.coordination import coordinate_counterfactual
from jiminy.causal.model import CausalModel, StructuralEquation, Variable


def forest_fire_model():
    return CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L or M")],
        name="forest_fire",
    )


def test_coordination_runs_both_steps_and_claims_no_equivalence():
    model = forest_fire_model()
    result = coordinate_counterfactual(
        model,
        {"L": 1, "M": 1},
        observations={"L": 1, "M": 1, "F": 1},
        interventions={"L": 0},
        query="F",
    )
    assert result["query"] == "F"
    assert result["structural_counterfactual"]["values"] == [1]
    assert result["structural_counterfactual"]["unique"] is True
    assert result["causal_claim"]["kind"] == "counterfactual"
    assert "argumentative_sensitivity" in result
    assert isinstance(result["argumentative_sensitivity"], list)
    assert len(result["steps"]) == 3
    assert any("no equivalence is claimed" in a for a in result["assumptions"])
    assert "not a composed semantics" in result["note"]


def test_coordination_accepts_a_base_theory():
    from jiminy.aspic.language import DefeasibleRule, KnowledgeBase
    from jiminy.aspic.theory import ArgumentationTheory

    base = ArgumentationTheory(
        KnowledgeBase(axioms={"w1"}),
        [DefeasibleRule("r_base", ["w1"], "d_base")],
    )
    result = coordinate_counterfactual(
        forest_fire_model(),
        {"L": 1, "M": 1},
        observations={"F": 1},
        interventions={"L": 0},
        query="F",
        base_theory=base,
    )
    assert result["argumentative_theory_hash"].startswith("T")
    assert isinstance(result["argumentative_sensitivity"], list)
