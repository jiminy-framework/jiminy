"""Tests for Halpern–Pearl actual causation and Chockler–Halpern responsibility."""

from __future__ import annotations

import pytest

from jiminy.causal.causes import (
    actual_causes,
    blame,
    causal_explanation,
    causal_responsibility,
    cause_responsibility,
    minimal_causal_explanations,
    responsibility_report,
)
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


def conjunctive_fire_model():
    return CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L and M")],
        name="conjunctive_fire",
    )


def preemption_model():
    # Suzy throws (S), Billy throws (B), Suzy's hit (SH), Billy's hit (BH).
    # Suzy's hit inhibits Billy's hit: BH = B and not SH.
    return CausalModel(
        [
            Variable("S", (0, 1), exogenous=True),
            Variable("B", (0, 1), exogenous=True),
            Variable("SH", (0, 1)),
            Variable("BH", (0, 1)),
            Variable("F", (0, 1)),
        ],
        [
            StructuralEquation("SH", ("S",), expression="S"),
            StructuralEquation("BH", ("B", "SH"), expression="B and not SH"),
            StructuralEquation("F", ("SH", "BH"), expression="SH or BH"),
        ],
        name="preemption",
    )


def firing_squad_model(n=3):
    variables = [Variable("U", tuple(range(n)), exogenous=True)]
    variables += [Variable(f"L{i}", (0, 1)) for i in range(n)]
    variables.append(Variable("D", (0, 1)))
    equations = [
        StructuralEquation(f"L{i}", ("U",), expression=f"1 if U == {i} else 0")
        for i in range(n)
    ]
    equations.append(
        StructuralEquation(
            "D",
            tuple(f"L{i}" for i in range(n)),
            expression=" or ".join(f"L{i}" for i in range(n)),
        )
    )
    return CausalModel(variables, equations, name="firing_squad")


def test_forest_fire_overdetermination():
    model = forest_fire_model()
    result = actual_causes(model, {"L": 1, "M": 1}, "F", 1)
    variable_sets = [set(cause.variables) for cause in result.causes]
    assert {"L"} in variable_sets
    assert {"M"} in variable_sets
    assert {"L", "M"} not in variable_sets  # not minimal
    assert all("F" not in variables for variables in variable_sets)


def test_forest_fire_overdetermination_responsibility_is_one_half():
    # Chockler–Halpern (2004): when either fire suffices, each cause has
    # degree of responsibility 1/2 because one change (extinguishing the
    # other fire) is needed to make it critical.
    model = forest_fire_model()
    report = responsibility_report(model, {"L": 1, "M": 1}, "F", 1)
    assert report["responsibility"]["L"] == 0.5
    assert report["responsibility"]["M"] == 0.5
    assert report["responsibility"]["F"] == 0.0
    for cause in actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes:
        assert cause.witness_changes == 1
        assert cause_responsibility(cause) == 0.5


def test_conjunctive_fire_responsibility_is_one():
    # When both are needed, each is critical and has responsibility 1.
    model = conjunctive_fire_model()
    report = responsibility_report(model, {"L": 1, "M": 1}, "F", 1)
    assert report["responsibility"]["L"] == 1.0
    assert report["responsibility"]["M"] == 1.0
    for cause in actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes:
        assert cause.witness_changes == 0


def test_preemption_suzy_is_cause_billy_is_not():
    model = preemption_model()
    result = actual_causes(model, {"S": 1, "B": 1}, "F", 1)
    variables = {frozenset(cause.variables) for cause in result.causes}
    assert frozenset({"S"}) in variables
    assert frozenset({"B"}) not in variables
    assert frozenset({"SH"}) in variables
    assert causal_responsibility(
        model, {"S": 1, "B": 1}, "F", 1, "S", causes=result.causes
    ) == 1.0
    assert causal_responsibility(
        model, {"S": 1, "B": 1}, "F", 1, "B", causes=result.causes
    ) == 0.0


def test_irrelevant_variable_is_not_a_cause():
    model = CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("Z", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L",), expression="L")],
    )
    result = actual_causes(model, {"L": 1, "Z": 1}, "F", 1)
    variable_sets = [set(cause.variables) for cause in result.causes]
    assert {"L"} in variable_sets
    assert all("Z" not in variables for variables in variable_sets)


def test_minimal_causal_explanations_include_witnesses():
    model = forest_fire_model()
    explanations = minimal_causal_explanations(model, {"L": 1, "M": 1}, "F", 1)
    assert explanations
    for explanation in explanations:
        assert explanation["cause"]["variables"]
        assert "counterfactual" in explanation
        assert explanation["counterfactual"]["witness_changes"] == 1
        assert explanation["responsibility"] == 0.5


def test_causal_explanation_is_self_contained():
    model = forest_fire_model()
    explanation = causal_explanation(model, {"L": 1, "M": 1}, "F", 1)
    assert explanation["model_hash"] == model.hash()
    assert explanation["outcome_variable"] == "F"
    assert explanation["outcome_value"] == 1
    assert explanation["responsibility"]["L"] == 0.5
    assert explanation["minimal_explanations"]


def test_self_causation_can_be_included_explicitly():
    model = forest_fire_model()
    result = actual_causes(
        model, {"L": 1, "M": 1}, "F", 1, exclude_outcome=False
    )
    assert any("F" in cause.variables for cause in result.causes)


def test_outcome_false_in_actual_world_has_no_causes():
    model = forest_fire_model()
    result = actual_causes(model, {"L": 0, "M": 0}, "F", 1)
    assert result.causes == []


def test_blame_is_expected_responsibility_under_prior():
    # Firing squad: exactly one marksman has live bullets, uniformly unknown.
    # Each marksman's responsibility is 1 in the world where he is the one,
    # and 0 otherwise, so each has blame 1/n.
    model = firing_squad_model(3)
    prior = [({"U": u}, 1.0 / 3) for u in range(3)]
    for i in range(3):
        result = blame(model, prior, "D", 1, f"L{i}")
        assert result["blame"] == pytest.approx(1.0 / 3)
        assert len(result["contributions"]) == 3


def test_blame_rejects_invalid_prior():
    model = firing_squad_model(3)
    with pytest.raises(ValueError):
        blame(model, [({"U": 0}, 0.5)], "D", 1, "L0")
    with pytest.raises(ValueError):
        blame(model, [({"U": 0}, -0.1), ({"U": 1}, 1.1)], "D", 1, "L0")


def prisoner_model():
    # Halpern (2016), Example 2.8.1: D = (A and B) or C.
    return CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1), exogenous=True),
            Variable("C", (0, 1), exogenous=True),
            Variable("D", (0, 1)),
        ],
        [StructuralEquation("D", ("A", "B", "C"), expression="(A and B) or C")],
        name="prisoner",
    )


def test_updated_definition_removes_conjunctive_cause():
    # Halpern (2016), Example 2.8.1: with A=1, B=0, C=1, D=1, the original
    # definition wrongly makes A a cause; the updated AC2(bu) does not.
    model = prisoner_model()
    exogenous = {"A": 1, "B": 0, "C": 1}

    original = actual_causes(model, exogenous, "D", 1)
    original_vars = {cause.variables for cause in original.causes}
    assert ("A",) in original_vars
    assert ("C",) in original_vars

    updated = actual_causes(model, exogenous, "D", 1, variant="updated")
    updated_vars = {cause.variables for cause in updated.causes}
    assert ("C",) in updated_vars
    assert ("A",) not in updated_vars


def test_updated_quantifier_structure_matches_primary_definition():
    # Independent check of AC2(bu) as stated by Halpern (2015, arXiv:1505.00162):
    # sufficiency must hold for every W' subset of W *and* every Z' subset of Z.
    # Model: A = not X, B = X and Y, O = A or B, actual X=0, Y=1, O=1.
    # A W'-only reading admits Y as a cause (via W={X}); the published updated
    # definition does not, because restoring Z'={B} to its actual value breaks
    # sufficiency.
    model = CausalModel(
        [
            Variable("X", (0, 1), exogenous=True),
            Variable("Y", (0, 1), exogenous=True),
            Variable("A", (0, 1)),
            Variable("B", (0, 1)),
            Variable("O", (0, 1)),
        ],
        [
            StructuralEquation("A", ("X",), expression="1 - X"),
            StructuralEquation("B", ("X", "Y"), expression="X and Y"),
            StructuralEquation("O", ("A", "B"), expression="A or B"),
        ],
        name="flip",
    )
    updated = actual_causes(model, {"X": 0, "Y": 1}, "O", 1, variant="updated")
    updated_vars = {cause.variables for cause in updated.causes}
    assert ("A",) in updated_vars
    assert ("X",) in updated_vars
    assert ("Y",) not in updated_vars


def test_default_variant_is_original():
    model = prisoner_model()
    exogenous = {"A": 1, "B": 0, "C": 1}
    default = actual_causes(model, exogenous, "D", 1)
    explicit = actual_causes(model, exogenous, "D", 1, variant="original")
    assert [c.as_dict() for c in default.causes] == [
        c.as_dict() for c in explicit.causes
    ]


def test_unknown_variant_is_rejected():
    model = prisoner_model()
    with pytest.raises(ValueError):
        actual_causes(model, {"A": 1, "B": 0, "C": 1}, "D", 1, variant="bogus")


def bogus_prevention_model():
    # Halpern (2016), Example 3.4.1 / Halpern & Hitchcock (2015).
    # A = assassin does not put poison, B = bodyguard puts antidote,
    # VS = victim survives.
    return CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1), exogenous=True),
            Variable("VS", (0, 1)),
        ],
        [StructuralEquation("VS", ("A", "B"), expression="A or B")],
        name="bogus_prevention",
    )


def test_normality_removes_bogus_prevention_cause():
    model = bogus_prevention_model()
    exogenous = {"A": 1, "B": 1}
    # Without normality, the original/updated HP definition makes both A and B
    # causes (published result).
    plain = actual_causes(model, exogenous, "VS", 1)
    plain_vars = {cause.variables for cause in plain.causes}
    assert ("A",) in plain_vars
    assert ("B",) in plain_vars

    # Published normality: A is typically 1 and B typically 0, so the actual
    # world (A=1, B=1, VS=1) and the witness (A=0, B=0, VS=0) are incomparable.
    # Only worlds at least as normal as the actual world qualify for AC2+(a);
    # the witness does not, so neither A nor B is a cause.
    def at_least_as_normal(world, actual):
        return world == actual

    normal = actual_causes(
        model, exogenous, "VS", 1, at_least_as_normal=at_least_as_normal
    )
    assert normal.causes == []


def test_normality_keeps_causes_when_witness_is_normal():
    model = forest_fire_model()
    result = actual_causes(
        model,
        {"L": 1, "M": 1},
        "F",
        1,
        at_least_as_normal=lambda world, actual: True,
    )
    variables = {cause.variables for cause in result.causes}
    assert ("L",) in variables
    assert ("M",) in variables
