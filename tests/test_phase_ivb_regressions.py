"""Regression tests for the Phase IV-B engineering defects H01–H08."""

from __future__ import annotations

import pytest

from jiminy.aspic.language import DefeasibleRule, KnowledgeBase
from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.aspic_bridge import (
    causal_literal,
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from jiminy.causal.model import (
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
)
from jiminy.causal.temporal import CyclicModel, CyclicModelError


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


# ---------------------------------------------------------------------------
# H01 — unknown observation variables during causal abduction
# ---------------------------------------------------------------------------
def test_abduction_rejects_unknown_observation_variable():
    model = forest_fire_model()
    with pytest.raises(CausalModelError, match="unknown observation"):
        model.abduct({"Z": 1})


def test_counterfactual_rejects_unknown_observation_variable():
    model = forest_fire_model()
    with pytest.raises(CausalModelError, match="unknown observation"):
        model.counterfactual({"Z": 1}, {"L": 0}, query="F")


def test_abduction_rejects_out_of_domain_observation_value():
    model = forest_fire_model()
    with pytest.raises(CausalModelError, match="outside its domain"):
        model.abduct({"F": 2})


# ---------------------------------------------------------------------------
# H02 — collisions in causal literal generation
# ---------------------------------------------------------------------------
def test_causal_literal_distinguishes_sanitised_collisions():
    first = causal_literal("observed", "V", "a b")
    second = causal_literal("observed", "V", "a_b")
    assert first != second


def test_causal_literal_distinguishes_value_types():
    assert causal_literal("observed", "V", 1) != causal_literal(
        "observed", "V", "1"
    )
    assert causal_literal("observed", "V", 1) == causal_literal(
        "observed", "V", 1
    )


def test_causal_literal_distinguishes_contexts():
    first = causal_literal("intervention", "V", 1, context="do_a=b")
    second = causal_literal("intervention", "V", 1, context="do_a_b")
    assert first != second


def test_alternative_intervention_literals_are_distinct():
    model = CausalModel(
        [
            Variable("x", ("y_z", "a"), exogenous=True),
            Variable("x_y", ("z", "b"), exogenous=True),
            Variable("v", (0, 1)),
        ],
        [StructuralEquation("v", (), expression="1")],
    )
    # Under the old sanitiser both contexts collapsed to "do_x_y_z".
    first = claims_from_model(
        model,
        {"x": "y_z", "x_y": "z"},
        variables=["v"],
        interventions={"x": "y_z"},
    )
    second = claims_from_model(
        model,
        {"x": "y_z", "x_y": "z"},
        variables=["v"],
        interventions={"x_y": "z"},
    )
    literals = {
        claim.literal for claim in first if claim.kind == "intervention"
    } | {
        claim.literal for claim in second if claim.kind == "intervention"
    }
    assert len(literals) == 2


def test_observed_literal_is_backwards_compatible():
    # Existing reports/tests rely on the bare integer encoding.
    assert causal_literal("observed", "F", 1) == "causal:observed:F=1"


# ---------------------------------------------------------------------------
# H03 — merging theories with an axiom/premise overlap
# ---------------------------------------------------------------------------
def test_merge_theories_resolves_axiom_premise_overlap():
    first = ArgumentationTheory(
        KnowledgeBase(axioms={"shared"}),
        [DefeasibleRule("r1", ["shared"], "a")],
    )
    second = ArgumentationTheory(
        KnowledgeBase(premises={"shared"}),
        [DefeasibleRule("r2", ["shared"], "b")],
    )
    merged = merge_theories(first, second)
    assert "shared" in merged.knowledge_base.axioms
    assert "shared" not in merged.knowledge_base.premises
    assert merged.metadata["axiom_premise_conflicts"] == ["shared"]
    conclusions = {str(a.conclusion) for a in merged.build_arguments()}
    assert {"a", "b"} <= conclusions


def test_merge_theories_preserves_premise_descriptions():
    first = ArgumentationTheory(
        KnowledgeBase(premises={"p"}, premise_descriptions={"p": "first"}),
        [DefeasibleRule("r1", ["p"], "a")],
    )
    second = ArgumentationTheory(
        KnowledgeBase(premises={"q"}, premise_descriptions={"q": "second"}),
        [DefeasibleRule("r2", ["q"], "b")],
    )
    merged = merge_theories(first, second)
    assert merged.knowledge_base.description_of("p") == "first"
    assert merged.knowledge_base.description_of("q") == "second"


# ---------------------------------------------------------------------------
# H04 — undeclared dependencies in Python-function structural equations
# ---------------------------------------------------------------------------
def test_function_equation_rejects_undeclared_dependency():
    model = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
            Variable("C", (0, 1)),
        ],
        [
            StructuralEquation("B", ("A",), expression="A"),
            # C reads A but declares no parents: an undeclared dependency.
            StructuralEquation("C", (), function=lambda environment: environment["A"]),
        ],
    )
    with pytest.raises(CausalModelError, match="undeclared dependency"):
        model.evaluate(exogenous={"A": 1})


def test_function_equation_accepts_declared_dependencies():
    model = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
        ],
        [
            StructuralEquation(
                "B", ("A",), function=lambda environment: 1 - environment["A"]
            )
        ],
    )
    assert model.evaluate(exogenous={"A": 0})["B"] == 1
    assert model.evaluate(exogenous={"A": 1})["B"] == 0


def test_function_equation_rejects_unknown_dependency():
    model = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
        ],
        [
            StructuralEquation(
                "B", (), function=lambda environment: environment.get("Z", 0)
            )
        ],
    )
    with pytest.raises(CausalModelError, match="undeclared dependency"):
        model.evaluate(exogenous={"A": 1})


# ---------------------------------------------------------------------------
# H08 — preconditions and guarantees of least-fixed-point computation
# ---------------------------------------------------------------------------
def test_least_fixed_point_reports_guarantees_on_monotone_model():
    model = CyclicModel(
        [
            Variable("X", (0, 1)),
            Variable("Y", (0, 1)),
        ],
        [
            StructuralEquation("X", ("Y",), expression="Y"),
            StructuralEquation("Y", ("X",), expression="X"),
        ],
    )
    result = model.evaluate({}, policy="least_fixed_point", require_monotone=True)
    assert result["world"] == {"X": 0, "Y": 0}
    assert result["guarantees"]["is_fixed_point"] is True
    assert result["guarantees"]["monotonicity"] == "verified"
    assert result["guarantees"]["is_least"] is True


def test_check_monotone_detects_non_monotone_cycle():
    model = CyclicModel(
        [Variable("X", (0, 1, 2))],
        [StructuralEquation("X", ("X",), expression="0 if X == 2 else 1")],
    )
    report = model.check_monotone({})
    assert report["monotone"] is False
    assert report["complete"] is True


def test_require_monotone_rejects_non_monotone_but_convergent_model():
    model = CyclicModel(
        [Variable("X", (0, 1, 2))],
        [StructuralEquation("X", ("X",), expression="0 if X == 2 else 1")],
    )
    with pytest.raises(CyclicModelError, match="monotone"):
        model.evaluate({}, policy="least_fixed_point", require_monotone=True)

    result = model.evaluate({}, policy="least_fixed_point")
    assert result["world"] == {"X": 1}
    assert result["guarantees"]["monotonicity"] == "not_verified"
    assert result["guarantees"]["is_least"] is False
