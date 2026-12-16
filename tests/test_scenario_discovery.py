"""Tests for TUI scenario discovery and classification."""

from __future__ import annotations

import shutil

import yaml

from jiminy.interfaces.tui.app.scenario_loader import (
    detect_schema,
    discover_causal_models,
    discover_scenarios,
)


def test_detect_schema_distinguishes_legacy_and_versioned():
    assert detect_schema("scenarios/agrobot.yaml") == "legacy"
    assert detect_schema("scenarios/phase_v/emergency_stop.yaml") == "v1.0"


def test_discover_scenarios_classifies_and_groups(tmp_path):
    legacy = tmp_path / "legacy.yaml"
    legacy.write_text(
        yaml.safe_dump(
            {
                "description": "legacy demo",
                "context": [{"id": "w1", "description": "fact"}],
                "norms": [
                    {
                        "id": "n1",
                        "body": ["w1"],
                        "conclusion": "d1",
                        "type": "r",
                        "stakeholder": "S",
                    }
                ],
                "contrariness": {},
                "priorities": {},
            }
        ),
        encoding="utf-8",
    )
    versioned_dir = tmp_path / "v"
    versioned_dir.mkdir()
    shutil.copy(
        "scenarios/phase_v/emergency_stop.yaml",
        versioned_dir / "emergency_stop.yaml",
    )
    invalid = tmp_path / "broken.yaml"
    invalid.write_text(
        "schema_version: '1.0'\nscenario_id: broken\n", encoding="utf-8"
    )

    entries = discover_scenarios(tmp_path)
    by_name = {entry.path.name: entry for entry in entries}

    assert by_name["legacy.yaml"].schema == "legacy"
    assert by_name["legacy.yaml"].label == "legacy demo"
    assert by_name["emergency_stop.yaml"].schema == "v1.0"
    assert by_name["emergency_stop.yaml"].group == "v"
    assert by_name["broken.yaml"].schema == "invalid"
    assert by_name["broken.yaml"].error


def test_discovery_suppresses_legacy_loader_stdout(capsys):
    entries = discover_scenarios("scenarios")
    captured = capsys.readouterr()
    assert "[INFO]" not in captured.out
    assert any(
        entry.path.name == "agrobot.yaml" and entry.schema == "legacy"
        for entry in entries
    )
    assert any(
        entry.path.name == "emergency_stop.yaml" and entry.schema == "v1.0"
        for entry in entries
    )


def test_discover_causal_models_marks_invalid(tmp_path):
    shutil.copy(
        "scenarios/causal/forest_fire.json", tmp_path / "forest_fire.json"
    )
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")

    entries = discover_causal_models(tmp_path)
    by_name = {entry.path.name: entry for entry in entries}

    assert by_name["forest_fire.json"].valid is True
    assert by_name["forest_fire.json"].label == "forest_fire"
    assert by_name["broken.json"].valid is False
    assert by_name["broken.json"].error
