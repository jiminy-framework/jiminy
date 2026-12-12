"""Tests for independent verification of causal models and explanations."""

from __future__ import annotations

import copy

from jiminy.causal.causes import actual_causes, blame, responsibility_report
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.verification import (
    verify_actual_causes,
    verify_blame,
    verify_causal_explanation,
    verify_counterfactual,
    verify_intervention,
    verify_model,
    verify_responsibility,
)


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


def firing_squad_model():
    return CausalModel(
        [
            Variable("U", (0, 1, 2), exogenous=True),
            Variable("L0", (0, 1)),
            Variable("L1", (0, 1)),
            Variable("L2", (0, 1)),
            Variable("D", (0, 1)),
        ],
        [
            StructuralEquation("L0", ("U",), expression="1 if U == 0 else 0"),
            StructuralEquation("L1", ("U",), expression="1 if U == 1 else 0"),
            StructuralEquation("L2", ("U",), expression="1 if U == 2 else 0"),
            StructuralEquation("D", ("L0", "L1", "L2"), expression="L0 or L1 or L2"),
        ],
    )


def make_explanation(model):
    exogenous = {"L": 1, "M": 1}
    causes = actual_causes(model, exogenous, "F", 1)
    responsibility = responsibility_report(model, exogenous, "F", 1)
    return {
        "model_hash": model.hash(),
        "graph": [list(edge) for edge in model.graph()],
        "exogenous": exogenous,
        "outcome_variable": "F",
        "outcome_value": 1,
        "interventions": {"L": 0},
        "intervention_value": 1,
        "counterfactual": {
            "observations": {"L": 1, "M": 1, "F": 1},
            "interventions": {"L": 0},
            "query": "F",
            "values": [1],
        },
        "causes": [cause.as_dict() for cause in causes.causes],
        "responsibility": responsibility["responsibility"],
    }


def test_valid_explanation_verifies():
    model = forest_fire_model()
    explanation = make_explanation(model)
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is True
    assert result["verification_status"] == "VERIFIED"
    assert result["errors"] == []
    assert result["checks"]["model_hash_matches"] is True
    assert result["checks"]["causes_match"] is True
    assert result["checks"]["responsibility_matches"]["L"] is True


def test_verify_model_reports_validity():
    model = forest_fire_model()
    report = verify_model(model)
    assert report["valid"] is True
    assert report["issues"] == []
    assert report["graph"] == [["L", "F"], ["M", "F"]]


def test_detects_wrong_model_hash():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["model_hash"] = "Mdeadbeef"
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("hash" in error for error in result["errors"])


def test_detects_wrong_graph():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["graph"] = [["L", "F"]]
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("graph" in error for error in result["errors"])


def test_detects_wrong_outcome():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["outcome_value"] = 0
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("outcome" in error for error in result["errors"])


def test_detects_wrong_intervention_result():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["intervention_value"] = 0
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("intervention" in error for error in result["errors"])


def test_detects_wrong_counterfactual():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["counterfactual"]["values"] = [0]
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("counterfactual" in error for error in result["errors"])


def test_detects_fabricated_cause():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["causes"].append(
        {
            "variables": ["M"],
            "values": [0],
            "outcome_variable": "F",
            "outcome_value": 1,
        }
    )
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("cause" in error for error in result["errors"])


def test_detects_wrong_responsibility():
    model = forest_fire_model()
    explanation = make_explanation(model)
    # Correct value is 0.5; claim 1.0.
    explanation["responsibility"]["L"] = 1.0
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("responsibility" in error for error in result["errors"])


def test_detects_wrong_witness_changes():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["causes"][0]["witness_changes"] = 0
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("witness" in error for error in result["errors"])


def test_detects_wrong_cause_responsibility():
    model = forest_fire_model()
    explanation = make_explanation(model)
    explanation["cause_responsibility"] = {"L": 1.0}
    result = verify_causal_explanation(model, explanation)
    assert result["verified"] is False
    assert any("cause responsibility" in error for error in result["errors"])


def test_standalone_intervention_and_counterfactual_verification():
    model = forest_fire_model()
    intervention = verify_intervention(model, {"L": 1, "M": 1}, {"L": 0}, "F", 1)
    assert intervention["verified"] is True
    assert intervention["actual"] == 1
    wrong = verify_intervention(model, {"L": 1, "M": 1}, {"L": 0}, "F", 0)
    assert wrong["verified"] is False

    counterfactual = verify_counterfactual(
        model,
        {"L": 1, "M": 1, "F": 1},
        {"L": 0},
        "F",
        [1],
    )
    assert counterfactual["verified"] is True
    assert verify_counterfactual(
        model, {"L": 1, "M": 1, "F": 1}, {"L": 0}, "F", [0]
    )["verified"] is False


def test_standalone_causes_and_responsibility_verification():
    model = forest_fire_model()
    result = actual_causes(model, {"L": 1, "M": 1}, "F", 1)
    expected = [cause.as_dict() for cause in result.causes]
    assert verify_actual_causes(model, {"L": 1, "M": 1}, "F", 1, expected)[
        "verified"
    ] is True
    fabricated = expected + [
        {
            "variables": ["M"],
            "values": [0],
            "outcome_variable": "F",
            "outcome_value": 1,
        }
    ]
    assert verify_actual_causes(model, {"L": 1, "M": 1}, "F", 1, fabricated)[
        "verified"
    ] is False

    assert verify_responsibility(
        model, {"L": 1, "M": 1}, "F", 1, {"L": 0.5, "M": 0.5, "F": 0.0}
    )["verified"] is True
    assert verify_responsibility(
        model, {"L": 1, "M": 1}, "F", 1, {"L": 1.0, "M": 1.0, "F": 0.0}
    )["verified"] is False


def test_standalone_blame_verification():
    model = firing_squad_model()
    prior = [({"U": u}, 1.0 / 3) for u in range(3)]
    assert verify_blame(model, prior, "D", 1, "L0", 1.0 / 3)["verified"] is True
    assert verify_blame(model, prior, "D", 1, "L0", 1.0)["verified"] is False


def test_explanation_blame_verification():
    model = firing_squad_model()
    prior = [({"U": u}, 1.0 / 3) for u in range(3)]
    exogenous = {"U": 0}
    explanation = {
        "model_hash": model.hash(),
        "graph": [list(edge) for edge in model.graph()],
        "exogenous": exogenous,
        "outcome_variable": "D",
        "outcome_value": 1,
        "causes": [
            cause.as_dict()
            for cause in actual_causes(model, exogenous, "D", 1).causes
        ],
        "responsibility": responsibility_report(model, exogenous, "D", 1)[
            "responsibility"
        ],
        "blame": {
            variable: blame(model, prior, "D", 1, variable)["blame"]
            for variable in model.variables
        },
        "blame_prior": [
            {"exogenous": dict(assignment), "probability": probability}
            for assignment, probability in prior
        ],
    }
    assert verify_causal_explanation(model, explanation)["verified"] is True
    explanation["blame"]["L0"] = 1.0
    assert verify_causal_explanation(model, explanation)["verified"] is False


def test_mutating_copy_does_not_affect_original():
    model = forest_fire_model()
    explanation = make_explanation(model)
    mutated = copy.deepcopy(explanation)
    mutated["outcome_value"] = 0
    assert verify_causal_explanation(model, explanation)["verified"] is True
    assert verify_causal_explanation(model, mutated)["verified"] is False
