"""Tests for finite deterministic structural causal models."""

from __future__ import annotations

import pytest

from jiminy.causal.model import (
    CausalLimit,
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
    evaluate_expression,
    expression_names,
    validate_expression,
)


def forest_fire_model():
    return CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [
            StructuralEquation("F", ("L", "M"), expression="L or M"),
        ],
        name="forest_fire",
    )


def test_evaluate_and_interventions():
    model = forest_fire_model()
    world = model.evaluate(exogenous={"L": 1, "M": 1})
    assert world == {"L": 1, "M": 1, "F": 1}

    assert model.do({"L": 0}, exogenous={"L": 1, "M": 1})["F"] == 1
    assert model.do({"L": 0, "M": 0}, exogenous={"L": 1, "M": 1})["F"] == 0
    # Intervention does not change upstream variables.
    assert model.do({"F": 0}, exogenous={"L": 1, "M": 1})["L"] == 1


def test_expression_evaluator():
    assert evaluate_expression("a + 2 * b", {"a": 1, "b": 3}) == 7
    assert evaluate_expression("a > 0 and b == 1", {"a": 1, "b": 1}) is True
    assert evaluate_expression("x if flag else y", {"x": 1, "y": 2, "flag": 0}) == 2
    with pytest.raises(CausalModelError):
        evaluate_expression("__import__('os')", {})
    with pytest.raises(CausalModelError):
        evaluate_expression("unknown + 1", {})


def test_expression_names_reports_referenced_variables():
    assert expression_names("a + 2 * b") == frozenset({"a", "b"})
    assert expression_names("a > 0 and b == 1") == frozenset({"a", "b"})
    assert expression_names("1 if flag else 0") == frozenset({"flag"})


def test_validate_expression_rejects_unsupported_constructs():
    with pytest.raises(CausalModelError):
        validate_expression("__import__('os')")
    with pytest.raises(CausalModelError):
        validate_expression("a.b")
    validate_expression("a + b")
    validate_expression("a if flag else b")


def test_model_rejects_unsupported_expression_constructs():
    with pytest.raises(CausalModelError):
        CausalModel(
            [Variable("C", (0, 1))],
            [StructuralEquation("C", (), expression="__import__('os')")],
        )


def test_equation_must_only_reference_declared_parents():
    with pytest.raises(CausalModelError):
        CausalModel(
            [
                Variable("A", (0, 1), exogenous=True),
                Variable("B", (0, 1), exogenous=True),
                Variable("C", (0, 1)),
            ],
            [StructuralEquation("C", ("A",), expression="A + B")],
        )


def test_equation_must_not_reference_unknown_variables():
    with pytest.raises(CausalModelError):
        CausalModel(
            [Variable("C", (0, 1))],
            [StructuralEquation("C", (), expression="unknown + 1")],
        )


def test_validation_rejects_cycles():
    with pytest.raises(CausalModelError):
        CausalModel(
            [Variable("A", (0, 1)), Variable("B", (0, 1))],
            [
                StructuralEquation("A", ("B",), expression="B"),
                StructuralEquation("B", ("A",), expression="A"),
            ],
        )


def test_validation_rejects_missing_equation():
    with pytest.raises(CausalModelError):
        CausalModel([Variable("A", (0, 1))], [])


def test_validation_rejects_duplicate_variables_and_equations():
    with pytest.raises(CausalModelError):
        CausalModel(
            [Variable("A", (0, 1)), Variable("A", (0, 1))], []
        )
    with pytest.raises(CausalModelError):
        CausalModel(
            [Variable("A", (0, 1))],
            [
                StructuralEquation("A", (), expression="0"),
                StructuralEquation("A", (), expression="1"),
            ],
        )


def test_domain_violation_is_reported():
    model = CausalModel(
        [Variable("A", (0, 1))],
        [StructuralEquation("A", (), expression="2")],
    )
    with pytest.raises(CausalModelError):
        model.evaluate(exogenous={})


def test_counterfactual_with_abduction():
    model = CausalModel(
        [
            Variable("U", (0, 1), exogenous=True),
            Variable("X", (0, 1)),
            Variable("Y", (0, 1)),
        ],
        [
            StructuralEquation("X", ("U",), expression="U"),
            StructuralEquation("Y", ("X",), expression="X"),
        ],
    )
    result = model.counterfactual(
        observations={"Y": 1}, interventions={"X": 0}, query="Y"
    )
    assert result["exogenous_assignments"] == [{"U": 1}]
    assert result["values"] == [0]
    assert result["unique"] is True


def test_abduction_reports_all_consistent_units():
    model = CausalModel(
        [
            Variable("U", (0, 1), exogenous=True),
            Variable("Y", (0, 1)),
        ],
        [StructuralEquation("Y", ("U",), expression="U or 1")],
    )
    solutions = model.abduct({"Y": 1})
    assert solutions == [{"U": 0}, {"U": 1}]


def test_exogenous_enumeration_limit():
    model = CausalModel(
        [
            Variable("U1", tuple(range(20)), exogenous=True),
            Variable("U2", tuple(range(20)), exogenous=True),
            Variable("Y", tuple(range(20))),
        ],
        [StructuralEquation("Y", ("U1", "U2"), expression="U1 + U2")],
    )
    with pytest.raises(CausalLimit):
        list(model.exogenous_assignments(limit=10))


def test_serialization_roundtrip_and_dot():
    model = forest_fire_model()
    data = model.to_dict()
    restored = CausalModel.from_dict(data)
    assert restored.hash() == model.hash()
    assert restored.evaluate(exogenous={"L": 1, "M": 0})["F"] == 1
    dot = model.to_dot()
    assert "digraph CausalModel" in dot
    assert '"L" -> "F"' in dot
    assert model.graph() == [("L", "F"), ("M", "F")]
    assert model.topological_order() == ("F",)
