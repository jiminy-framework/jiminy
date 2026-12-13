"""Tests for the versioned scenario file schema and runner (Phase V §8)."""

from __future__ import annotations

from pathlib import Path

import pytest

from jiminy.scenario import (
    SCENARIO_SCHEMA_VERSION,
    ScenarioSchemaError,
    compare_to_expected,
    load_scenario_file,
    run_scenario_file,
    scenario_from_dict,
    scenario_json_schema,
    scenario_to_dict,
    validate_scenario,
)

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios" / "phase_v"


def scenario_files():
    return sorted(SCENARIO_DIR.glob("*.yaml"))


def test_there_are_ten_persisted_scenarios():
    files = scenario_files()
    assert len(files) == 10
    assert {path.stem for path in files} == {
        "obstacle_avoidance",
        "hri_handover",
        "sensor_failure",
        "conflicting_stakeholders",
        "emergency_stop",
        "conflicting_objectives",
        "multiple_causes",
        "preventive_intervention",
        "norm_violation_without_harm",
        "harm_without_norm_violation",
    }


@pytest.mark.parametrize("path", scenario_files(), ids=lambda p: p.stem)
def test_every_scenario_loads_validates_and_runs(path):
    scenario = load_scenario_file(path)
    assert scenario.scenario_id == path.stem
    record = run_scenario_file(path)
    assert record["simulated"] is True
    assert record["scenario_id"] == scenario.scenario_id
    assert record["scenario_source"] == str(path)
    assert record["scenario_schema_version"] == SCENARIO_SCHEMA_VERSION
    expected = scenario_from_dict(
        __import__("yaml").safe_load(path.read_text())
    )
    assert expected.scenario_id == scenario.scenario_id


@pytest.mark.parametrize("path", scenario_files(), ids=lambda p: p.stem)
def test_scenario_expected_properties_match(path):
    import yaml

    data = yaml.safe_load(path.read_text())
    record = run_scenario_file(path)
    result = compare_to_expected(record, data.get("expected", {}))
    assert result["match"] is True, result["errors"]


def test_scenario_json_schema_is_versioned():
    schema = scenario_json_schema()
    assert schema["version"] == SCENARIO_SCHEMA_VERSION
    assert "causal_model" in schema["properties"]
    assert schema["properties"]["schema_version"]["enum"] == ["1.0"]


def test_unsupported_schema_version_is_rejected():
    import yaml

    data = yaml.safe_load(scenario_files()[0].read_text())
    data["schema_version"] = "9.9"
    issues = validate_scenario(data)
    assert any("schema_version" in issue for issue in issues)
    with pytest.raises(ScenarioSchemaError):
        scenario_from_dict(data)


def test_unknown_outcome_variable_is_rejected():
    import yaml

    data = yaml.safe_load(scenario_files()[0].read_text())
    data["outcome_variable"] = "does_not_exist"
    issues = validate_scenario(data)
    assert any("does_not_exist" in issue for issue in issues)


def test_missing_required_key_is_rejected():
    import yaml

    data = yaml.safe_load(scenario_files()[0].read_text())
    del data["candidate_actions"]
    issues = validate_scenario(data)
    assert any("candidate_actions" in issue for issue in issues)


def test_duplicate_candidate_action_ids_are_rejected():
    import yaml

    data = yaml.safe_load(scenario_files()[0].read_text())
    data["candidate_actions"].append(dict(data["candidate_actions"][0]))
    issues = validate_scenario(data)
    assert any("duplicate" in issue for issue in issues)


def test_round_trip_preserves_scenario():
    scenario = load_scenario_file(scenario_files()[0])
    data = scenario_to_dict(scenario)
    restored = scenario_from_dict(data)
    assert restored.scenario_id == scenario.scenario_id
    assert restored.description == scenario.description
    assert restored.outcome_variable == scenario.outcome_variable
    assert restored.policy == scenario.policy
    assert {norm.id for norm in restored.norms} == {
        norm.id for norm in scenario.norms
    }
    assert {action.action_id for action in restored.candidate_actions} == {
        action.action_id for action in scenario.candidate_actions
    }
    assert restored.model.hash() == scenario.model.hash()
    assert restored.contrariness == scenario.contrariness
