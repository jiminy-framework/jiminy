"""Tests for independently checkable causal certificates."""

from __future__ import annotations

from jiminy.causal.causes import actual_causes, blame
from jiminy.causal.certificates import (
    build_blame_certificate,
    build_cause_certificate,
    build_counterfactual_certificate,
    build_intervention_certificate,
    build_responsibility_certificate,
    verify_blame_certificate,
    verify_cause_certificate,
    verify_causes_complete,
    verify_counterfactual_certificate,
    verify_intervention_certificate,
    verify_responsibility_certificate,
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


def causes(model):
    return actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes


def cause_certificate(model):
    cause = next(c for c in causes(model) if c.variables == ("L",))
    return build_cause_certificate(
        model,
        {"L": 1, "M": 1},
        "F",
        1,
        cause.variables,
        cause.alternative_values,
        cause.witness_variables,
        cause.witness_values,
    )


def test_positive_cause_witness_certificate():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    assert certificate["proves"]["positive_witness"] is True
    assert certificate["proves"]["minimality"] is False
    assert certificate["proves"]["completeness"] is False
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is True
    assert result["proves"]["positive_witness"] is True
    assert result["proves"]["minimality"] is False
    assert result["checks"]["ac1"] is True
    assert result["checks"]["ac2a"] is True
    assert result["checks"]["ac2b"] is True


def test_cause_certificate_rejects_wrong_alternative():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["alternative_values"] = [1]
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False
    assert any("AC2(a)" in error for error in result["errors"])


def test_cause_certificate_rejects_wrong_witness():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["witness"]["values"] = [1]
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False


def test_cause_certificate_rejects_wrong_responsibility():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["responsibility"] = 1.0
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False
    assert any("responsibility" in error for error in result["errors"])


def test_cause_certificate_rejects_wrong_cause_values():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["cause"]["values"] = [0]
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False
    assert any("AC1" in error for error in result["errors"])


def test_complete_causes_certificate_positive_and_negative():
    model = forest_fire_model()
    claimed = [cause.as_dict() for cause in causes(model)]
    result = verify_causes_complete(model, {"L": 1, "M": 1}, "F", 1, claimed)
    assert result["verified"] is True
    assert result["proves"]["completeness"] is True
    assert result["proves"]["minimality"] is True
    assert result["verification_kind"] == "exhaustive_recomputation"

    missing = verify_causes_complete(
        model, {"L": 1, "M": 1}, "F", 1, claimed[:1]
    )
    assert missing["verified"] is False


def test_intervention_certificate_positive_and_negative():
    model = forest_fire_model()
    certificate = build_intervention_certificate(
        model, {"L": 1, "M": 1}, {"L": 0}, "F"
    )
    assert certificate["value"] == 1
    assert verify_intervention_certificate(model, certificate)["verified"] is True
    certificate["value"] = 0
    assert verify_intervention_certificate(model, certificate)["verified"] is False


def test_counterfactual_certificate_positive_and_negative():
    model = forest_fire_model()
    certificate = build_counterfactual_certificate(
        model, {"L": 1, "M": 1, "F": 1}, {"L": 0}, "F"
    )
    assert certificate["values"] == [1]
    assert certificate["unique"] is True
    result = verify_counterfactual_certificate(model, certificate)
    assert result["verified"] is True
    assert result["proves"]["completeness"] is True
    certificate["values"] = [0]
    assert verify_counterfactual_certificate(model, certificate)["verified"] is False


def test_responsibility_certificate_positive_and_negative():
    model = forest_fire_model()
    certificate = build_responsibility_certificate(
        model, {"L": 1, "M": 1}, "F", 1, "L", causes(model)
    )
    assert abs(certificate["responsibility"] - 0.5) < 1e-9
    result = verify_responsibility_certificate(model, certificate)
    assert result["verified"] is True
    assert result["proves"]["minimality"] is False
    certificate["responsibility"] = 1.0
    assert verify_responsibility_certificate(model, certificate)["verified"] is False


def test_blame_certificate_positive_and_negative():
    model = forest_fire_model()
    prior = [({"L": 1, "M": 1}, 1.0)]
    certificate = build_blame_certificate(model, prior, "F", 1, "L")
    assert abs(certificate["blame"] - 0.5) < 1e-9
    assert verify_blame_certificate(model, certificate)["verified"] is True
    certificate["blame"] = 1.0
    assert verify_blame_certificate(model, certificate)["verified"] is False
