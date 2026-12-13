"""Tests for finite cyclic/temporal SCMs (C25)."""

from __future__ import annotations

import pytest

from jiminy.causal.model import StructuralEquation, Variable
from jiminy.causal.temporal import (
    AmbiguousFixedPointError,
    CyclicModel,
    CyclicModelError,
    TemporalLimit,
)


def chain_model():
    return CyclicModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
            Variable("C", (0, 1)),
        ],
        [
            StructuralEquation("B", ("A",), expression="A"),
            StructuralEquation("C", ("B",), expression="B"),
        ],
        name="chain",
    )


def two_cycle():
    # X = not Y, Y = not X: two fixed points, (0,1) and (1,0).
    return CyclicModel(
        [
            Variable("X", (0, 1)),
            Variable("Y", (0, 1)),
        ],
        [
            StructuralEquation("X", ("Y",), expression="0 if Y else 1"),
            StructuralEquation("Y", ("X",), expression="0 if X else 1"),
        ],
        name="two_cycle",
    )


def monotone_cycle():
    # X = Y, Y = X: fixed points (0,0) and (1,1); the least is (0,0).
    return CyclicModel(
        [
            Variable("X", (0, 1)),
            Variable("Y", (0, 1)),
        ],
        [
            StructuralEquation("X", ("Y",), expression="Y"),
            StructuralEquation("Y", ("X",), expression="X"),
        ],
        name="monotone_cycle",
    )


def fixed_point_set(result):
    return {
        tuple(sorted(world.items())) for world in result["fixed_points"]
    }


def test_cycles_detected():
    assert chain_model().cycles() == []
    assert two_cycle().cycles()


def test_reject_acyclic_matches_topological_evaluation():
    result = chain_model().evaluate({"A": 1}, policy="reject")
    assert result["world"] == {"A": 1, "B": 1, "C": 1}
    assert result["complete"] is True


def test_reject_raises_on_cycle():
    with pytest.raises(CyclicModelError):
        two_cycle().evaluate({}, policy="reject")


def test_fixed_point_returns_all_fixed_points():
    result = two_cycle().evaluate({}, policy="fixed_point")
    assert fixed_point_set(result) == {
        (("X", 0), ("Y", 1)),
        (("X", 1), ("Y", 0)),
    }
    assert result["complete"] is True


def test_unique_raises_on_ambiguous_fixed_points():
    with pytest.raises(AmbiguousFixedPointError):
        two_cycle().evaluate({}, policy="unique")


def test_least_fixed_point_converges():
    result = monotone_cycle().evaluate({}, policy="least_fixed_point")
    assert result["world"] == {"X": 0, "Y": 0}
    assert result["iterations"] > 0


def test_least_fixed_point_non_convergence_raises():
    with pytest.raises(TemporalLimit):
        two_cycle().evaluate(
            {}, policy="least_fixed_point", max_iterations=10
        )


def test_least_fixed_point_rejects_out_of_domain_value():
    # An equation that produces a value outside the target's domain must not be
    # returned as a fixed point by the least-fixed-point policy.
    model = CyclicModel(
        [
            Variable("X", (0, 1), exogenous=True),
            Variable("Y", (0, 1)),
        ],
        [StructuralEquation("Y", (), expression="2")],
        name="out_of_domain",
    )
    with pytest.raises(CyclicModelError):
        model.evaluate({"X": 0}, policy="least_fixed_point")


def test_fixed_point_enumeration_limit_is_explicit():
    with pytest.raises(TemporalLimit):
        two_cycle().evaluate({}, policy="fixed_point", max_assignments=1)


def test_unknown_parent_is_rejected():
    with pytest.raises(CyclicModelError):
        CyclicModel(
            [Variable("X", (0, 1))],
            [StructuralEquation("X", ("Z",), expression="Z")],
        )


def test_endogenous_variable_requires_equation():
    with pytest.raises(CyclicModelError):
        CyclicModel([Variable("X", (0, 1))], [])


def test_unknown_policy_is_rejected():
    with pytest.raises(ValueError):
        chain_model().evaluate({"A": 1}, policy="bogus")
