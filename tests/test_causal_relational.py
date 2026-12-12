"""Tests for the isolated first-order/relational causal layer (C29)."""

from __future__ import annotations

import pytest

from jiminy.causal.causes import actual_causes
from jiminy.causal.relational import (
    FirstOrderCausalError,
    FirstOrderCausalLimit,
    FirstOrderCausalModel,
    ObjectDomain,
    RelationalEquation,
    RelationalTerm,
    RelationalVariable,
)


def parameterized_fire():
    domains = [ObjectDomain("Location", ("l1", "l2"))]
    variables = [
        RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Match", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Fire", ("Location",), (0, 1)),
    ]
    equations = [
        RelationalEquation(
            RelationalTerm("Fire", ("x",)),
            [
                RelationalTerm("Lightning", ("x",)),
                RelationalTerm("Match", ("x",)),
            ],
            "Lightning(x) or Match(x)",
        )
    ]
    return FirstOrderCausalModel(
        domains, variables, equations, name="parameterized_fire"
    )


def test_grounds_parameterized_forest_fire():
    grounded = parameterized_fire().ground()
    assert grounded.validate() == []
    assert sorted(grounded.graph()) == [
        ("Lightning_l1", "Fire_l1"),
        ("Lightning_l2", "Fire_l2"),
        ("Match_l1", "Fire_l1"),
        ("Match_l2", "Fire_l2"),
    ]
    world = grounded.evaluate(
        exogenous={
            "Lightning_l1": 1,
            "Lightning_l2": 0,
            "Match_l1": 0,
            "Match_l2": 0,
        }
    )
    assert world["Fire_l1"] == 1
    assert world["Fire_l2"] == 0


def test_grounded_model_supports_actual_causation():
    grounded = parameterized_fire().ground()
    exogenous = {
        "Lightning_l1": 1,
        "Lightning_l2": 0,
        "Match_l1": 0,
        "Match_l2": 0,
    }
    result = actual_causes(grounded, exogenous, "Fire_l1", 1)
    variables = {cause.variables for cause in result.causes}
    assert ("Lightning_l1",) in variables


def test_grounds_two_parameter_relation():
    domains = [
        ObjectDomain("Person", ("alice", "bob")),
        ObjectDomain("Food", ("soup", "cake")),
    ]
    variables = [
        RelationalVariable("Likes", ("Person", "Food"), (0, 1), exogenous=True),
        RelationalVariable("Eats", ("Person", "Food"), (0, 1)),
    ]
    equations = [
        RelationalEquation(
            RelationalTerm("Eats", ("p", "f")),
            [RelationalTerm("Likes", ("p", "f"))],
            "Likes(p, f)",
        )
    ]
    grounded = FirstOrderCausalModel(domains, variables, equations).ground()
    assert grounded.validate() == []
    assert len(grounded.variables) == 8
    assert len(grounded.equations) == 4
    assert grounded.parents("Eats_alice_soup") == ("Likes_alice_soup",)


def test_unknown_parameter_type_is_rejected():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [RelationalVariable("Fire", ("Unknown",), (0, 1))]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, [])


def test_equation_arity_must_match_variable():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [
        RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Fire", ("Location",), (0, 1)),
    ]
    equations = [
        RelationalEquation(RelationalTerm("Fire", ("x", "y")), [], "1")
    ]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, equations)


def test_equation_target_must_not_be_exogenous():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True)]
    equations = [
        RelationalEquation(RelationalTerm("Lightning", ("x",)), [], "1")
    ]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, equations)


def test_unbound_expression_parameter_is_rejected():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [
        RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Fire", ("Location",), (0, 1)),
    ]
    equations = [
        RelationalEquation(
            RelationalTerm("Fire", ("x",)),
            [RelationalTerm("Lightning", ("x",))],
            "z",
        )
    ]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, equations)


def test_unknown_fluent_in_expression_is_rejected():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [
        RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Fire", ("Location",), (0, 1)),
    ]
    equations = [
        RelationalEquation(
            RelationalTerm("Fire", ("x",)),
            [RelationalTerm("Lightning", ("x",))],
            "Unknown(x)",
        )
    ]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, equations)


def test_overlapping_ground_equations_are_rejected():
    domains = [ObjectDomain("Location", ("l1", "l2"))]
    variables = [
        RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Fire", ("Location",), (0, 1)),
    ]
    # x and y vary independently, so Fire(x) would get several equations.
    equations = [
        RelationalEquation(
            RelationalTerm("Fire", ("x",)),
            [RelationalTerm("Lightning", ("y",))],
            "Lightning(y)",
        )
    ]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, equations).ground()


def test_ground_limits_are_explicit():
    with pytest.raises(FirstOrderCausalLimit):
        parameterized_fire().ground(max_variables=2)


def test_duplicate_domain_constants_are_rejected():
    with pytest.raises(FirstOrderCausalError):
        ObjectDomain("Location", ("l1", "l1"))


def test_expression_template_rejects_unsupported_constructs():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [
        RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True),
        RelationalVariable("Fire", ("Location",), (0, 1)),
    ]
    equations = [
        RelationalEquation(
            RelationalTerm("Fire", ("x",)),
            [RelationalTerm("Lightning", ("x",))],
            "Lightning(x).value",
        )
    ]
    with pytest.raises(FirstOrderCausalError):
        FirstOrderCausalModel(domains, variables, equations)


def test_empty_ground_model_is_valid():
    domains = [ObjectDomain("Location", ("l1",))]
    variables = [RelationalVariable("Lightning", ("Location",), (0, 1), exogenous=True)]
    grounded = FirstOrderCausalModel(domains, variables, []).ground()
    assert grounded.validate() == []
    assert grounded.graph() == []
    assert grounded.evaluate(exogenous={"Lightning_l1": 1}) == {"Lightning_l1": 1}
