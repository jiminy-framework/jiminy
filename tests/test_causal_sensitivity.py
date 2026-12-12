"""Tests for formal model/graph perturbation sensitivity (C31)."""

from __future__ import annotations

import pytest

from jiminy.causal.model import (
    CausalLimit,
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
)
from jiminy.causal.sensitivity import (
    Perturbation,
    apply_perturbation,
    remove_edge,
    replace_equation,
    sensitivity_analysis,
)


def chain_model():
    return CausalModel(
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


def test_remove_edge_returns_new_model_without_modifying_input():
    model = chain_model()
    original_parents = model.parents("C")
    perturbed = remove_edge(model, "B", "C", {"A": 1})
    assert model.parents("C") == original_parents
    assert "B" not in perturbed.parents("C")
    assert perturbed.validate() == []
    # B is held at its actual value (1), so C stays 1 regardless of A.
    assert perturbed.evaluate(exogenous={"A": 0})["C"] == 1
    assert perturbed.evaluate(exogenous={"A": 1})["C"] == 1


def test_replace_equation_with_constant_changes_downstream():
    model = chain_model()
    perturbed = replace_equation(model, "B", 0)
    assert perturbed.evaluate(exogenous={"A": 1})["B"] == 0
    assert perturbed.evaluate(exogenous={"A": 1})["C"] == 0
    # The input model is unchanged.
    assert model.evaluate(exogenous={"A": 1})["C"] == 1


def test_sensitivity_analysis_reports_equation_perturbation():
    model = chain_model()
    report = sensitivity_analysis(
        model,
        {"A": 1},
        "C",
        1,
        perturbations=[Perturbation("replace_equation", "B", value=0)],
    )
    assert report["actual_outcome"] == 1
    entry = report["perturbations"][0]
    assert entry["outcome_changed"] is True
    assert entry["outcome"] == 0
    assert entry["causes"] == []
    assert {tuple(c["variables"]) for c in entry["removed_causes"]} >= {
        ("A",),
        ("B",),
    }


def test_sensitivity_analysis_reports_edge_removal():
    model = chain_model()
    report = sensitivity_analysis(
        model,
        {"A": 1},
        "C",
        1,
        perturbations=[Perturbation("remove_edge", "C", parent="B")],
    )
    entry = report["perturbations"][0]
    assert entry["outcome_changed"] is False
    assert entry["outcome"] == 1
    assert entry["causes"] == []  # C is constant 1 after removing B -> C
    assert {tuple(c["variables"]) for c in entry["removed_causes"]} >= {
        ("A",),
        ("B",),
    }


def test_default_perturbations_cover_edges_and_equations():
    model = chain_model()
    report = sensitivity_analysis(model, {"A": 1}, "C", 1)
    kinds = {entry["perturbation"]["kind"] for entry in report["perturbations"]}
    assert "remove_edge" in kinds
    assert "replace_equation" in kinds


def test_sensitivity_analysis_rejects_unknown_variables():
    model = chain_model()
    with pytest.raises(CausalModelError):
        remove_edge(model, "A", "nope", {"A": 1})
    with pytest.raises(CausalModelError):
        remove_edge(model, "A", "C", {"A": 1})  # A is not a parent of C
    with pytest.raises(CausalModelError):
        replace_equation(model, "A", 0)  # A is exogenous
    with pytest.raises(CausalModelError):
        apply_perturbation(model, Perturbation("bogus", "C"), {"A": 1})


def test_sensitivity_limit_is_explicit():
    model = chain_model()
    with pytest.raises(CausalLimit):
        sensitivity_analysis(
            model,
            {"A": 1},
            "C",
            1,
            perturbations=[Perturbation("replace_equation", "B", value=0)],
            max_worlds=0,
        )


def test_edge_removal_matches_hand_built_model():
    # Independent verification: build the expected perturbed model from scratch.
    model = chain_model()
    expected = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
            Variable("C", (0, 1)),
        ],
        [
            StructuralEquation("B", ("A",), expression="A"),
            StructuralEquation("C", (), function=lambda environment: 1),
        ],
    )
    perturbed = remove_edge(model, "B", "C", {"A": 1})
    for a in (0, 1):
        assert (
            perturbed.evaluate(exogenous={"A": a})["C"]
            == expected.evaluate(exogenous={"A": a})["C"]
        )
