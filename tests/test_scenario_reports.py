"""Tests for scenario report generation (Phase V §9)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from jiminy.scenario import generate_scenario_report

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios" / "phase_v"

EXPECTED_VIEWS = {
    "normative_reasoning",
    "stakeholder_preference",
    "aspic_argument_construction",
    "attack_graph",
    "defeat_graph",
    "argument_acceptance",
    "structural_causal",
    "decision_justification",
    "intervention",
    "counterfactual_comparison",
    "accountability_provenance",
    "integrated_explanation",
}


def test_report_writes_all_artifacts(tmp_path):
    result = generate_scenario_report(
        SCENARIO_DIR / "obstacle_avoidance.yaml", tmp_path
    )
    assert result["simulated"] is True
    assert result["scenario_id"] == "obstacle_avoidance"
    for key in (
        "result",
        "report",
        "explanations",
        "certificates",
        "verification",
        "accountability",
        "counterfactual",
    ):
        assert Path(result[key]).exists(), key
    assert set(result["graph_views"]) == EXPECTED_VIEWS

    graphs_dir = tmp_path / "obstacle_avoidance" / "graphs"
    for view in EXPECTED_VIEWS:
        assert (graphs_dir / f"{view}.dot").exists(), view
        assert (graphs_dir / f"{view}.json").exists(), view
        graph = json.loads((graphs_dir / f"{view}.json").read_text())
        assert graph["view"] == view
    report = Path(result["report"]).read_text()
    assert "Simulated" in report
    assert "obstacle_avoidance" in report
    assert "Argument acceptance is not proof of causation" in report


def test_result_and_explanations_are_valid_json_with_schema_version(tmp_path):
    result = generate_scenario_report(
        SCENARIO_DIR / "obstacle_avoidance.yaml", tmp_path
    )
    record = json.loads(Path(result["result"]).read_text())
    assert record["simulated"] is True
    explanations = json.loads(Path(result["explanations"]).read_text())
    assert set(explanations) >= {
        "causal",
        "decision",
        "contrastive",
        "normative",
        "logical",
        "argumentative",
        "accountability",
    }
    for explanation in explanations.values():
        assert explanation["schema_version"] == "1.0"
        assert explanation["explanation_id"]
        assert explanation["question"]
        assert explanation["answer"]
    verification = json.loads(Path(result["verification"]).read_text())
    assert verification["causal_explanation"]["valid"] is True
    assert verification["simulated"] is True


def test_output_directory_is_configurable(tmp_path):
    custom = tmp_path / "custom" / "nested"
    result = generate_scenario_report(
        SCENARIO_DIR / "emergency_stop.yaml", custom
    )
    assert Path(result["report"]).parent == custom / "emergency_stop"


def test_report_still_writes_dot_when_graphviz_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda name: None)
    result = generate_scenario_report(
        SCENARIO_DIR / "obstacle_avoidance.yaml", tmp_path
    )
    graphs_dir = tmp_path / "obstacle_avoidance" / "graphs"
    assert (graphs_dir / "integrated_explanation.dot").exists()
    entry = result["graphs"]["integrated_explanation"]
    assert entry["svg"] is None
    assert "graphviz" in entry["backend_error"].lower()
