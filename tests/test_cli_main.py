"""Tests for the consolidated CLI (Phase V §10)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

import cli.main as cli_main
from cli.main import EXIT_BACKEND, EXIT_OK, EXIT_USAGE, build_parser, main

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios" / "phase_v"
OBSTACLE = SCENARIO_DIR / "obstacle_avoidance.yaml"


def run_json(capsys, argv):
    code = main(["--json", *argv])
    captured = capsys.readouterr()
    payload = json.loads(captured.out) if captured.out.strip() else None
    return code, payload


def test_import_does_not_execute_and_exposes_main():
    assert callable(cli_main.main)
    parser = build_parser()
    args = parser.parse_args(["scenario", "list"])
    assert args.command == "scenario"


def test_legacy_cli_is_import_safe():
    import cli.jiminy_cli as legacy

    assert callable(legacy.main)


def test_no_arguments_returns_usage_error():
    assert main([]) == EXIT_USAGE


def test_validate_valid_scenario(capsys):
    code, payload = run_json(capsys, ["scenario", "validate", str(OBSTACLE)])
    assert code == EXIT_OK
    assert payload["valid"] is True
    assert payload["results"][str(OBSTACLE)]["scenario_id"] == "obstacle_avoidance"


def test_validate_missing_file_returns_usage_error(capsys):
    code, payload = run_json(
        capsys, ["scenario", "validate", str(SCENARIO_DIR / "missing.yaml")]
    )
    assert code == EXIT_USAGE
    assert payload["valid"] is False


def test_run_returns_scenario_record(capsys):
    code, payload = run_json(capsys, ["scenario", "run", str(OBSTACLE)])
    assert code == EXIT_OK
    assert payload["scenario_id"] == "obstacle_avoidance"
    assert payload["simulated"] is True
    assert payload["decision"]["selected"] == "stop"


def test_decide_returns_selected_action(capsys):
    code, payload = run_json(capsys, ["decide", str(OBSTACLE)])
    assert code == EXIT_OK
    assert payload["selected"] == "stop"
    assert payload["policy"] == "pareto_unique"


def test_reason_all_engines(capsys):
    code, payload = run_json(capsys, ["reason", str(OBSTACLE), "--engine", "all"])
    assert code == EXIT_OK
    assert "normative" in payload
    assert "aspic" in payload
    assert "causal" in payload
    assert payload["causal"]["causes"]


def test_explain_generates_versioned_explanations(capsys, tmp_path):
    output = tmp_path / "explanations.json"
    code, payload = run_json(
        capsys, ["explain", str(OBSTACLE), "--output", str(output)]
    )
    assert code == EXIT_OK
    assert output.exists()
    explanations = payload["explanations"]
    assert {"causal", "decision", "contrastive", "argumentative"} <= set(
        explanations
    )
    for explanation in explanations.values():
        assert explanation["schema_version"] == "1.0"
        assert explanation["explanation_id"]


def test_verify_reports_verified(capsys):
    code, payload = run_json(capsys, ["verify", str(OBSTACLE)])
    assert code == EXIT_OK
    assert payload["verified"] is True
    assert payload["explanation"]["status"] == "VERIFIED"


def test_visualize_dot(capsys, tmp_path):
    output = tmp_path / "causal.dot"
    code, payload = run_json(
        capsys,
        [
            "visualize",
            str(OBSTACLE),
            "--view",
            "structural_causal",
            "--format",
            "dot",
            "--output",
            str(output),
        ],
    )
    assert code == EXIT_OK
    assert output.exists()
    assert payload["nodes"] >= 3
    assert "digraph" in output.read_text()


def test_visualize_unknown_view_is_usage_error(capsys):
    code, payload = run_json(
        capsys, ["visualize", str(OBSTACLE), "--view", "nope"]
    )
    assert code == EXIT_USAGE


def test_visualize_missing_graphviz_returns_backend_error(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda name: None)
    code = main(
        [
            "--json",
            "visualize",
            str(OBSTACLE),
            "--view",
            "structural_causal",
            "--format",
            "svg",
            "--output",
            str(tmp_path / "causal.svg"),
        ]
    )
    assert code == EXIT_BACKEND


def test_counterfactual(capsys):
    code, payload = run_json(
        capsys, ["counterfactual", str(OBSTACLE), "--action", "go"]
    )
    assert code == EXIT_OK
    assert payload["action"] == "go"
    assert payload["values"] == [1]
    assert payload["composition_claimed"] is False


def test_accountability(capsys):
    code, payload = run_json(capsys, ["accountability", str(OBSTACLE)])
    assert code == EXIT_OK
    assert payload["accountability_record"]
    assert payload["verification"]["all_verified"] is True


def test_replay(capsys):
    code, payload = run_json(capsys, ["replay", str(OBSTACLE)])
    assert code == EXIT_OK
    assert payload["replayable"] is True


def test_scenario_report(capsys, tmp_path):
    code, payload = run_json(
        capsys,
        [
            "scenario",
            "report",
            str(OBSTACLE),
            "--output-dir",
            str(tmp_path),
        ],
    )
    assert code == EXIT_OK
    assert Path(payload["report"]).exists()
    assert payload["simulated"] is True


def test_benchmark_c2(capsys, tmp_path):
    code, payload = run_json(
        capsys,
        [
            "benchmark",
            "--config",
            "C2",
            "--scenario-dir",
            str(SCENARIO_DIR),
            "--output-dir",
            str(tmp_path),
            "--seed",
            "1",
        ],
    )
    assert code == EXIT_OK
    assert payload["configuration"] == "C2"
    assert payload["records"] == 10
    assert payload["summary"]["errors"] == 0
    assert Path(payload["files"]["json"]).exists()
    assert Path(payload["files"]["csv"]).exists()
