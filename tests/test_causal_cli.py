"""Smoke tests for the causal reasoning CLI."""

from __future__ import annotations

import json

from cli.causal_cli import EXIT_OK, EXIT_VERIFICATION_FAILED, main
from jiminy.causal.causes import actual_causes, responsibility_report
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


def write_model(tmp_path):
    path = tmp_path / "model.json"
    path.write_text(forest_fire_model().to_json(), encoding="utf-8")
    return str(path)


def test_validate_evaluate_do_counterfactual_causes(tmp_path, capsys):
    path = write_model(tmp_path)
    assert main(["validate", path]) == EXIT_OK
    assert main(["evaluate", path, "--exogenous", "L=1", "M=1"]) == EXIT_OK
    assert main(
        ["do", path, "--exogenous", "L=1", "M=1", "--intervention", "L=0"]
    ) == EXIT_OK
    assert main(
        [
            "counterfactual",
            path,
            "--observation",
            "L=1",
            "M=1",
            "F=1",
            "--intervention",
            "L=0",
            "--query",
            "F",
        ]
    ) == EXIT_OK
    assert main(
        ["causes", path, "--exogenous", "L=1", "M=1", "--outcome", "F", "--value", "1"]
    ) == EXIT_OK
    captured = capsys.readouterr()
    assert '"cause"' in captured.out or '"causes"' in captured.out
    assert '"responsibility"' in captured.out


def test_explain_and_sensitivity(tmp_path, capsys):
    path = write_model(tmp_path)
    assert main(
        [
            "explain",
            path,
            "--exogenous",
            "L=1",
            "M=1",
            "--outcome",
            "F",
            "--value",
            "1",
        ]
    ) == EXIT_OK
    captured = capsys.readouterr()
    assert '"minimal_explanations"' in captured.out
    assert '"assumptions"' in captured.out

    assert main(
        [
            "sensitivity",
            path,
            "--exogenous",
            "L=1",
            "M=1",
            "--outcome",
            "F",
        ]
    ) == EXIT_OK
    captured = capsys.readouterr()
    assert '"sensitivity"' in captured.out


def test_export_dot_and_json(tmp_path):
    path = write_model(tmp_path)
    dot = tmp_path / "model.dot"
    js = tmp_path / "exported.json"
    assert main(["export-dot", path, "--output", str(dot)]) == EXIT_OK
    assert main(["export-json", path, "--output", str(js)]) == EXIT_OK
    assert "digraph CausalModel" in dot.read_text()
    assert json.loads(js.read_text())["variables"]


def test_verify_command(tmp_path):
    model = forest_fire_model()
    path = write_model(tmp_path)
    exogenous = {"L": 1, "M": 1}
    causes = actual_causes(model, exogenous, "F", 1)
    responsibility = responsibility_report(model, exogenous, "F", 1)
    explanation = {
        "model_hash": model.hash(),
        "graph": [list(edge) for edge in model.graph()],
        "exogenous": exogenous,
        "outcome_variable": "F",
        "outcome_value": 1,
        "causes": [cause.as_dict() for cause in causes.causes],
        "responsibility": responsibility["responsibility"],
    }
    explanation_path = tmp_path / "explanation.json"
    explanation_path.write_text(json.dumps(explanation), encoding="utf-8")
    assert main(["verify", path, str(explanation_path)]) == EXIT_OK

    explanation["outcome_value"] = 0
    explanation_path.write_text(json.dumps(explanation), encoding="utf-8")
    assert main(["verify", path, str(explanation_path)]) == EXIT_VERIFICATION_FAILED
