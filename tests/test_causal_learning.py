"""Tests for limited structure learning from deterministic data (C27)."""

from __future__ import annotations

import pytest

from jiminy.causal.learning import LearningError, learn_model
from jiminy.causal.model import Variable


def forest_fire_variables():
    return [
        Variable("L", (0, 1), exogenous=True),
        Variable("M", (0, 1), exogenous=True),
        Variable("F", (0, 1)),
    ]


def forest_fire_data():
    return [
        {"L": l, "M": m, "F": 1 if (l or m) else 0}
        for l in (0, 1)
        for m in (0, 1)
    ]


def chain_variables():
    return [
        Variable("A", (0, 1), exogenous=True),
        Variable("B", (0, 1)),
        Variable("C", (0, 1)),
    ]


def chain_data():
    return [{"A": a, "B": a, "C": a} for a in (0, 1)]


def test_learns_disjunctive_fire_with_known_order():
    model = learn_model(
        forest_fire_data(),
        forest_fire_variables(),
        order=["L", "M", "F"],
    )
    assert model.validate() == []
    assert sorted(model.graph()) == [("L", "F"), ("M", "F")]
    for row in forest_fire_data():
        world = model.evaluate(exogenous={"L": row["L"], "M": row["M"]})
        assert world == row


def test_learned_model_reproduces_chain_data():
    model = learn_model(chain_data(), chain_variables(), order=["A", "B", "C"])
    assert model.validate() == []
    for row in chain_data():
        world = model.evaluate(exogenous={"A": row["A"]})
        assert world == row


def test_constant_variable_learns_no_parents():
    variables = [
        Variable("A", (0, 1), exogenous=True),
        Variable("K", (0, 1)),
    ]
    data = [{"A": 0, "K": 1}, {"A": 1, "K": 1}]
    model = learn_model(data, variables, order=["A", "K"])
    assert model.validate() == []
    assert model.parents("K") == ()
    assert model.evaluate(exogenous={"A": 0})["K"] == 1


def test_non_deterministic_data_is_rejected():
    variables = [
        Variable("A", (0, 1), exogenous=True),
        Variable("B", (0, 1)),
    ]
    data = [{"A": 0, "B": 0}, {"A": 0, "B": 1}]
    with pytest.raises(LearningError):
        learn_model(data, variables, order=["A", "B"])


def test_max_parents_limit_is_explicit():
    with pytest.raises(LearningError):
        learn_model(
            forest_fire_data(),
            forest_fire_variables(),
            order=["L", "M", "F"],
            max_parents=1,
        )


def test_order_must_cover_all_variables():
    with pytest.raises(LearningError):
        learn_model(
            forest_fire_data(),
            forest_fire_variables(),
            order=["L", "F"],
        )


def test_order_must_be_topological():
    # B = A, so B needs A earlier in the order; reversing it must fail.
    with pytest.raises(LearningError):
        learn_model(chain_data(), chain_variables(), order=["B", "A", "C"])


def test_values_must_be_in_domains():
    variables = [
        Variable("A", (0, 1), exogenous=True),
        Variable("B", (0, 1)),
    ]
    with pytest.raises(LearningError):
        learn_model([{"A": 2, "B": 0}], variables, order=["A", "B"])


def test_rows_must_be_complete():
    variables = [
        Variable("A", (0, 1), exogenous=True),
        Variable("B", (0, 1)),
    ]
    with pytest.raises(LearningError):
        learn_model([{"A": 0}], variables, order=["A", "B"])


def test_empty_data_is_rejected():
    with pytest.raises(LearningError):
        learn_model([], chain_variables(), order=["A", "B", "C"])
