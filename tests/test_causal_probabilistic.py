"""Tests for finite probabilistic SCMs (C24)."""

from __future__ import annotations

import pytest

from jiminy.causal.model import (
    CausalLimit,
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
)
from jiminy.causal.probabilistic import ProbabilisticModel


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


def uniform_prior():
    return [
        ({"L": l, "M": m}, 0.25)
        for l in (0, 1)
        for m in (0, 1)
    ]


def test_prior_must_be_a_valid_distribution():
    model = forest_fire_model()
    with pytest.raises(ValueError):
        ProbabilisticModel(model, [({"L": 1, "M": 1}, 0.5)])
    with pytest.raises(ValueError):
        ProbabilisticModel(
            model,
            [({"L": 0, "M": 0}, -0.1), ({"L": 0, "M": 1}, 1.1)],
        )


def test_prior_must_cover_exogenous_variables():
    model = forest_fire_model()
    with pytest.raises(ValueError):
        ProbabilisticModel(model, [({"L": 1}, 1.0)])


def test_probability_of_outcome():
    probabilistic = ProbabilisticModel(forest_fire_model(), uniform_prior())
    assert probabilistic.probability_of_outcome("F", 1) == pytest.approx(0.75)
    assert probabilistic.probability_of_outcome("F", 0) == pytest.approx(0.25)


def test_interventional_probability():
    probabilistic = ProbabilisticModel(forest_fire_model(), uniform_prior())
    # do(L=0): F = M, so P(F=1) = P(M=1) = 0.5.
    assert probabilistic.interventional_probability(
        {"L": 0}, "F", 1
    ) == pytest.approx(0.5)
    assert probabilistic.interventional_probability(
        {"L": 0}, "F", 0
    ) == pytest.approx(0.5)


def test_counterfactual_probability_hand_computed():
    # Uniform prior over (L, M).  Observe F=1; under do(L=0), F=M.
    # Consistent worlds: (0,1)->F=1, (1,0)->F=0, (1,1)->F=1.
    # Conditional P(F=1 | F=1) = (0.25 + 0.25) / 0.75 = 2/3.
    probabilistic = ProbabilisticModel(forest_fire_model(), uniform_prior())
    result = probabilistic.counterfactual_probability(
        {"F": 1}, {"L": 0}, "F"
    )
    assert result["conditional_prior"] == pytest.approx(0.75)
    assert result["probability"][1] == pytest.approx(2.0 / 3.0)
    assert result["probability"][0] == pytest.approx(1.0 / 3.0)


def test_counterfactual_with_zero_probability_observation_raises():
    probabilistic = ProbabilisticModel(forest_fire_model(), uniform_prior())
    with pytest.raises(CausalModelError):
        probabilistic.counterfactual_probability(
            {"F": 1, "L": 0, "M": 0}, {"L": 1}, "F"
        )


def test_prior_limit_is_explicit():
    model = forest_fire_model()
    with pytest.raises(CausalLimit):
        ProbabilisticModel(model, uniform_prior(), max_worlds=1)


def test_unknown_variables_are_rejected():
    probabilistic = ProbabilisticModel(forest_fire_model(), uniform_prior())
    with pytest.raises(CausalModelError):
        probabilistic.probability_of_outcome("nope", 1)
    with pytest.raises(CausalModelError):
        probabilistic.interventional_probability({"nope": 0}, "F", 1)
    with pytest.raises(CausalModelError):
        probabilistic.counterfactual_probability(
            {"F": 1}, {"nope": 0}, "F"
        )
