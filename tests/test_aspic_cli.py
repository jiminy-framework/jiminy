"""Smoke tests for the ASPIC+ command-line interface."""

from __future__ import annotations

import json
import os

from cli.aspic_cli import (
    EXIT_ERROR,
    EXIT_LIMIT,
    EXIT_OK,
    EXIT_VERIFICATION_FAILED,
    main,
)
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.serialization import theory_to_json
from jiminy.aspic.theory import ArgumentationTheory


def make_theory():
    return ArgumentationTheory(
        KnowledgeBase(premises={"p", "q"}),
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
        ],
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
        rule_preferences=[("d1", "d2")],
    )


def write_theory(tmp_path):
    path = tmp_path / "theory.json"
    path.write_text(theory_to_json(make_theory()), encoding="utf-8")
    return str(path)


def test_validate_arguments_attacks_defeats_semantics(tmp_path, capsys):
    path = write_theory(tmp_path)
    assert main(["validate", path]) == EXIT_OK
    assert main(["arguments", path]) == EXIT_OK
    assert main(["attacks", path]) == EXIT_OK
    assert main(["defeats", path]) == EXIT_OK
    assert main(["semantics", path, "--semantics", "preferred"]) == EXIT_OK
    captured = capsys.readouterr()
    assert '"semantics": "preferred"' in captured.out
    assert '"no_extensions": false' in captured.out


def test_native_backend_cli(tmp_path, capsys):
    path = write_theory(tmp_path)
    assert main(
        ["semantics", path, "--semantics", "preferred", "--backend", "native"]
    ) == EXIT_OK
    captured = capsys.readouterr()
    assert '"extensions"' in captured.out


def test_explain_and_verify(tmp_path, capsys):
    path = write_theory(tmp_path)
    assert main(
        ["explain", path, "--conclusion", "a", "--semantics", "preferred", "--verify"]
    ) == EXIT_OK
    explanation = json.loads(capsys.readouterr().out)
    assert explanation["verified"] is True

    explanation_path = tmp_path / "explanation.json"
    explanation_path.write_text(json.dumps(explanation), encoding="utf-8")
    assert main(["verify", path, str(explanation_path)]) == EXIT_OK

    explanation["supporting_premises"].append("fabricated")
    explanation_path.write_text(json.dumps(explanation), encoding="utf-8")
    assert main(["verify", path, str(explanation_path)]) == EXIT_VERIFICATION_FAILED


def test_export_dot_and_json(tmp_path):
    path = write_theory(tmp_path)
    dot = tmp_path / "framework.dot"
    js = tmp_path / "framework.json"
    assert main(["export-dot", path, "--output", str(dot)]) == EXIT_OK
    assert main(["export-json", path, "--output", str(js)]) == EXIT_OK
    assert "digraph ASPIC" in dot.read_text()
    assert json.loads(js.read_text())["arguments"]


def test_semantics_limit_exit_code(tmp_path):
    path = write_theory(tmp_path)
    assert main(
        ["semantics", path, "--semantics", "preferred", "--max-subsets", "1"]
    ) == EXIT_LIMIT


def test_invalid_theory_exit_code(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not valid json", encoding="utf-8")
    assert main(["validate", str(path)]) == EXIT_ERROR


def test_convert_command(tmp_path):
    scenario = os.path.join(
        os.path.dirname(__file__), "../scenarios/agrobot.yaml"
    )
    output = tmp_path / "converted.json"
    assert main(
        [
            "convert",
            scenario,
            "--context",
            "w1",
            "w4",
            "--output",
            str(output),
        ]
    ) == EXIT_OK
    payload = json.loads(output.read_text())
    assert payload["theory"]["rules"]
    assert payload["diagnostics"]["source"] == "jiminy"
    assert payload["diagnostics"]["warnings"]
