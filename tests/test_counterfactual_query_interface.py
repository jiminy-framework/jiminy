"""Tests for the separated counterfactual query interface (C32)."""

from __future__ import annotations

import pytest

from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.preferences import PreferenceRelation
from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.coordination import (
    counterfactual_argumentative_premise_removal,
    counterfactual_argumentative_rule_modification,
    counterfactual_exogenous_context_modification,
    counterfactual_normative_policy_modification,
    counterfactual_preference_modification,
    counterfactual_structural_intervention,
    counterfactual_structural_mechanism_modification,
    run_counterfactual_query,
)
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.sensitivity import Perturbation
from jiminy.engine import Jiminy
from jiminy.norms import Norm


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


def simple_theory():
    return ArgumentationTheory(
        KnowledgeBase(axioms={"p"}),
        [DefeasibleRule("r1", ["p"], "a")],
    )


def preference_theory():
    return ArgumentationTheory(
        KnowledgeBase(premises={"p", "q"}),
        [
            DefeasibleRule("r1", ["p"], "a"),
            DefeasibleRule("r2", ["q"], "-a"),
        ],
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
        rule_preferences=PreferenceRelation([("r1", "r2")]),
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


def test_structural_intervention_does_not_change_outcome_when_redundant():
    result = counterfactual_structural_intervention(
        forest_fire_model(), {"L": 1, "M": 1}, {"L": 0}, "F"
    )
    assert result["engine"] == "structural"
    assert result["before"] == 1
    assert result["after"] == 1
    assert result["changed"] is False
    assert result["composition_claimed"] is False


def test_structural_mechanism_modification_changes_outcome():
    result = counterfactual_structural_mechanism_modification(
        forest_fire_model(),
        {"L": 1, "M": 1},
        Perturbation("replace_equation", "F", value=0),
        "F",
    )
    assert result["before"] == 1
    assert result["after"] == 0
    assert result["changed"] is True
    assert result["perturbation"]["kind"] == "replace_equation"


def test_exogenous_context_modification_changes_outcome():
    result = counterfactual_exogenous_context_modification(
        forest_fire_model(),
        {"L": 1, "M": 1},
        {"L": 0, "M": 0},
        "F",
    )
    assert result["before"] == 1
    assert result["after"] == 0
    assert result["changed"] is True


def test_argumentative_premise_removal_changes_acceptance():
    theory = simple_theory()
    result = counterfactual_argumentative_premise_removal(
        theory, "p", "a", semantics="preferred"
    )
    assert result["before"]["skeptically_accepted"] is True
    assert result["after"]["skeptically_accepted"] is False
    assert result["changed"] is True


def test_argumentative_rule_modification_changes_acceptance():
    theory = simple_theory()
    result = counterfactual_argumentative_rule_modification(
        theory, "r1", "a", semantics="preferred"
    )
    assert result["before"]["skeptically_accepted"] is True
    assert result["after"]["skeptically_accepted"] is False
    assert result["changed"] is True


def test_preference_modification_changes_acceptance():
    theory = preference_theory()
    before = theory.acceptance("preferred")
    assert before.is_skeptically_accepted("a") is True
    result = counterfactual_preference_modification(
        theory, [("r2", "r1")], "a", semantics="preferred"
    )
    assert result["before"]["skeptically_accepted"] is True
    assert result["after"]["skeptically_accepted"] is False
    assert result["changed"] is True


def test_normative_policy_modification_changes_obligations():
    jim = obstacle_jiminy()
    modified = Jiminy(
        [
            Norm(["danger=1"], "i_danger", "c", "Safety", norm_id="c1"),
            Norm(["i_danger"], "d_stop", "r", "Safety", norm_id="r1"),
        ],
        {"d_stop": {"d_move"}, "d_move": {"d_stop"}},
        {"d_stop": 10, "d_move": 1},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
    )
    result = counterfactual_normative_policy_modification(
        jim,
        {"danger=1", "moving=1"},
        modified_jim=modified,
    )
    assert result["engine"] == "normative"
    assert "d_move" in result["before"]["obligations"]
    assert "d_move" not in result["after"]["obligations"]
    assert result["changed"] is True


def test_run_counterfactual_query_dispatches_and_claims_no_equivalence():
    result = run_counterfactual_query(
        "structural_intervention",
        model=forest_fire_model(),
        exogenous={"L": 1, "M": 1},
        interventions={"L": 0},
        query="F",
    )
    assert result["kind"] == "structural_intervention"
    assert result["composition_claimed"] is False
    assert result["equivalence_claimed"] is False
    with pytest.raises(ValueError):
        run_counterfactual_query("bogus", model=forest_fire_model())


def test_premise_removal_is_not_a_structural_intervention():
    structural = counterfactual_structural_intervention(
        forest_fire_model(), {"L": 1, "M": 1}, {"L": 0}, "F"
    )
    argumentative = counterfactual_argumentative_premise_removal(
        simple_theory(), "p", "a", semantics="preferred"
    )
    assert structural["engine"] != argumentative["engine"]
    assert structural["kind"] != argumentative["kind"]
    assert "structural" in structural["question"].lower()
    assert "argument" in argumentative["question"].lower()
