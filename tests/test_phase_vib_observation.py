"""Phase VI-B observation-quality and partial causal evaluation regressions."""

from __future__ import annotations

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.observation import (
    ObservationQuality,
    PossibleWorldStatus,
    conservative_outcome,
    evaluate_possible_worlds,
    observation_set_from_mapping,
    possible_values,
    validate_observations,
)


def model():
    return CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("sensor_ok", (0, 1), exogenous=True),
            Variable("brake", (0, 1)),
            Variable("danger", (0, 1)),
            Variable("harm", (0, 1)),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation(
                "danger",
                ("obstacle", "sensor_ok"),
                expression="obstacle and sensor_ok",
            ),
            StructuralEquation(
                "harm", ("danger", "brake"), expression="danger and (1 - brake)"
            ),
        ],
        name="observation",
    )


def test_unknown_observation_is_not_treated_as_false():
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.UNKNOWN},
    )
    result = evaluate_possible_worlds(model(), observations, query="harm")
    assert result.status is PossibleWorldStatus.COMPLETE
    assert result.determinate is False
    assert {world["obstacle"] for world in result.worlds} == {0, 1}
    assert 1 in result.values


def test_known_observations_give_one_world():
    observations = observation_set_from_mapping(
        {"obstacle": 1, "sensor_ok": 1}
    )
    result = evaluate_possible_worlds(model(), observations, query="harm")
    assert result.status is PossibleWorldStatus.COMPLETE
    assert result.determinate is True
    assert result.values == [1]
    assert result.evaluations == 1


def test_invalid_observation_is_rejected_not_imputed():
    observations = observation_set_from_mapping(
        {"obstacle": 7, "sensor_ok": 1}
    )
    assert validate_observations(model(), observations)
    result = evaluate_possible_worlds(model(), observations, query="harm")
    assert result.status is PossibleWorldStatus.INVALID
    assert result.errors


def test_unavailable_mechanism_is_inconclusive():
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.UNAVAILABLE},
    )
    result = evaluate_possible_worlds(model(), observations, query="harm")
    assert result.status is PossibleWorldStatus.INCONCLUSIVE


def test_resource_limit_is_explicit():
    observations = observation_set_from_mapping(
        {},
        qualities={
            "obstacle": ObservationQuality.UNKNOWN,
            "sensor_ok": ObservationQuality.UNKNOWN,
        },
    )
    result = evaluate_possible_worlds(
        model(), observations, query="harm", max_worlds=1
    )
    assert result.status is PossibleWorldStatus.RESOURCE_LIMIT
    assert "max_worlds" in result.errors[0]


def test_uncertain_and_conflicting_alternatives_are_preserved():
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.CONFLICTING},
        alternatives={"obstacle": (0, 1)},
    )
    assert possible_values(model(), observations.observations["obstacle"]) == (0, 1)
    result = evaluate_possible_worlds(model(), observations, query="harm")
    assert result.status is PossibleWorldStatus.COMPLETE
    assert result.determinate is False


def test_conservative_outcome_reports_worst_case():
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.UNKNOWN},
    )
    result = evaluate_possible_worlds(model(), observations, query="harm")
    assert conservative_outcome(result, "lower_is_better") == 1
    assert conservative_outcome(result, "higher_is_better") == 0
