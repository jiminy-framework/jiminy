"""Tests for the reproducible evaluation harness (Phase V §12)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from jiminy.evaluation import (
    CONFIGURATION_STAGES,
    EvaluationHarness,
    ExperimentConfig,
    capture_environment,
    new_experiment_id,
)

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios" / "phase_v"


def test_all_six_configurations_are_defined():
    assert set(CONFIGURATION_STAGES) == {"C0", "C1", "C2", "C3", "C4", "C5"}
    assert "decision" in CONFIGURATION_STAGES["C5"]
    assert CONFIGURATION_STAGES["C2"] == {"causal"}


def test_environment_capture_records_revision_and_python():
    env = capture_environment()
    assert "python" in env
    assert "platform" in env
    assert "git_revision" in env
    assert "packages" in env
    assert isinstance(env["packages"], dict)


def test_invalid_configuration_is_rejected():
    with pytest.raises(ValueError):
        ExperimentConfig(
            experiment_id="bad",
            configuration="C9",
            scenario_dir=str(SCENARIO_DIR),
        )


def test_harness_runs_c5_and_exports_json_and_csv(tmp_path):
    config = ExperimentConfig(
        experiment_id="exp-c5",
        configuration="C5",
        scenario_dir=str(SCENARIO_DIR),
        output_dir=str(tmp_path),
        seed=7,
        repeat=1,
    )
    result = EvaluationHarness(config).run()
    assert result["experiment_id"] == "exp-c5"
    assert result["configuration"] == "C5"
    assert result["environment"]["git_revision"]
    assert result["records"]
    for record in result["records"]:
        assert record["seed"] == 7
        assert record["configuration"] == "C5"
        assert record["simulated"] is True
        assert record["duration_seconds"] >= 0
        assert record["peak_memory_bytes"] > 0
        assert record["reasoning_completeness"] == 1.0
        assert record["decision_selected"] is not None or record["decision_abstained"]
        assert record["explanation_verification_status"] in {"VERIFIED", "FAILED", "UNVERIFIED"}
        assert not record["errors"]
    json_path = Path(result["files"]["json"])
    csv_path = Path(result["files"]["csv"])
    assert json_path.exists()
    assert csv_path.exists()
    data = json.loads(json_path.read_text())
    assert data["experiment_id"] == "exp-c5"
    with csv_path.open() as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == len(result["records"])
    assert "scenario_id" in rows[0]


def test_c2_causal_only_records_causal_metrics(tmp_path):
    config = ExperimentConfig(
        experiment_id="exp-c2",
        configuration="C2",
        scenario_dir=str(SCENARIO_DIR),
        output_dir=str(tmp_path),
        seed=1,
    )
    result = EvaluationHarness(config).run()
    assert result["records"]
    for record in result["records"]:
        assert record["reasoning_completeness"] == 1.0
        assert record["causal_causes"] >= 0
        assert "decision_selected" not in record or record["decision_selected"] is None


def test_c0_normative_only_has_no_causal_metrics(tmp_path):
    config = ExperimentConfig(
        experiment_id="exp-c0",
        configuration="C0",
        scenario_dir=str(SCENARIO_DIR),
        output_dir=str(tmp_path),
        seed=0,
    )
    result = EvaluationHarness(config).run()
    record = result["records"][0]
    assert "causal_causes" not in record
    assert "norm_compliance" in record
    assert record["reasoning_completeness"] == 1.0


def test_same_seed_is_reproducible(tmp_path):
    def run(experiment_id):
        config = ExperimentConfig(
            experiment_id=experiment_id,
            configuration="C5",
            scenario_dir=str(SCENARIO_DIR),
            output_dir=str(tmp_path / experiment_id),
            seed=42,
        )
        return EvaluationHarness(config).run()["records"]

    first = run("a")
    second = run("b")
    assert [r["decision_selected"] for r in first] == [
        r["decision_selected"] for r in second
    ]
    assert [r["causal_responsibility"] for r in first] == [
        r["causal_responsibility"] for r in second
    ]


def test_new_experiment_id_is_unique_and_identifies_configuration():
    first = new_experiment_id("C5", seed=1)
    second = new_experiment_id("C5", seed=2)
    assert first != second
    assert first.startswith("C5-")
