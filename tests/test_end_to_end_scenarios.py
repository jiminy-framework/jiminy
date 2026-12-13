"""End-to-end scenarios exercising all three reasoning paradigms (Phase IV §11).

Each scenario bundles a causal model, norms, stakeholders, candidate actions and
an outcome, and is run through the full pipeline: causal prediction, normative
evaluation, decision, causal analysis, counterfactual analysis, explanation,
verification and accountability.

Simulated outcomes are labelled simulated; they are not real-world results.
"""

from __future__ import annotations

import pytest

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction
from jiminy.end_to_end import Scenario, run_scenario
from jiminy.norms import Norm


def mk_vars(*specs):
    return [Variable(name, domain, exogenous=exo) for name, domain, exo in specs]


def obstacle_model():
    return CausalModel(
        mk_vars(
            ("obstacle", (0, 1), True),
            ("sensor_ok", (0, 1), True),
            ("brake", (0, 1), False),
            ("danger", (0, 1), False),
            ("collision", (0, 1), False),
        ),
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation(
                "danger", ("obstacle", "sensor_ok"), expression="obstacle and sensor_ok"
            ),
            StructuralEquation(
                "collision", ("brake", "danger"), expression="(1 - brake) * danger"
            ),
        ],
        name="obstacle",
    )


def obstacle_norms():
    return [
        Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
        Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
    ]


OBSTACLE_CONTRA = {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}}


def scenarios():
    return [
        Scenario(
            "obstacle_avoidance",
            "mobile robot obstacle avoidance",
            obstacle_model(),
            {"obstacle": 1, "sensor_ok": 1},
            obstacle_norms(),
            OBSTACLE_CONTRA,
            {"Safety": 5, "Navigation": 1},
            [CandidateAction("stop", {"brake": 1}), CandidateAction("go", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 5, "Navigation": 1},
        ),
        Scenario(
            "hri_handover",
            "human-robot handover",
            CausalModel(
                mk_vars(
                    ("consent", (0, 1), True),
                    ("approaching", (0, 1), True),
                    ("robot_action", (0, 1), False),
                    ("injury", (0, 1), False),
                ),
                [
                    StructuralEquation("robot_action", (), expression="0"),
                    StructuralEquation(
                        "injury",
                        ("approaching", "robot_action", "consent"),
                        expression="approaching and (1 - robot_action) and (1 - consent)",
                    ),
                ],
                name="hri_handover",
            ),
            {"consent": 0, "approaching": 1},
            [
                Norm(["approaching=1"], "robot_action=1", "r", "Safety", norm_id="n_safe"),
                Norm(["approaching=1"], "robot_action=0", "r", "Performance", norm_id="n_fast"),
            ],
            {"robot_action=1": {"robot_action=0"}, "robot_action=0": {"robot_action=1"}},
            {"Safety": 5, "Performance": 1},
            [
                CandidateAction("slow", {"robot_action": 1}),
                CandidateAction("fast", {"robot_action": 0}),
            ],
            "injury",
            stakeholder_authority={"Safety": 5, "Performance": 1},
        ),
        Scenario(
            "sensor_failure",
            "sensor failure with multiple causes",
            CausalModel(
                mk_vars(
                    ("obstacle", (0, 1), True),
                    ("sensor_ok", (0, 1), True),
                    ("brake", (0, 1), False),
                    ("danger", (0, 1), False),
                    ("collision", (0, 1), False),
                ),
                [
                    StructuralEquation("brake", (), expression="0"),
                    StructuralEquation("danger", ("obstacle",), expression="obstacle"),
                    StructuralEquation(
                        "collision", ("brake", "danger"), expression="danger and (1 - brake)"
                    ),
                ],
                name="sensor_failure",
            ),
            {"obstacle": 1, "sensor_ok": 0},
            [
                Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
                Norm(["obstacle=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
            ],
            OBSTACLE_CONTRA,
            {"Safety": 5, "Navigation": 1},
            [CandidateAction("brake", {"brake": 1}), CandidateAction("ignore", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 5, "Navigation": 1},
        ),
        Scenario(
            "conflicting_stakeholders",
            "conflicting stakeholder preferences (navigation has higher authority)",
            obstacle_model(),
            {"obstacle": 1, "sensor_ok": 1},
            obstacle_norms(),
            OBSTACLE_CONTRA,
            {"Safety": 1, "Navigation": 5},
            [CandidateAction("stop", {"brake": 1}), CandidateAction("go", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 1, "Navigation": 5},
        ),
        Scenario(
            "emergency_stop",
            "emergency stop",
            CausalModel(
                mk_vars(
                    ("emergency", (0, 1), True),
                    ("brake", (0, 1), False),
                    ("collision", (0, 1), False),
                ),
                [
                    StructuralEquation("brake", (), expression="0"),
                    StructuralEquation(
                        "collision", ("emergency", "brake"), expression="emergency and (1 - brake)"
                    ),
                ],
                name="emergency_stop",
            ),
            {"emergency": 1},
            [
                Norm(["emergency=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
                Norm(["emergency=1"], "brake=0", "r", "Mission", norm_id="n_go"),
            ],
            OBSTACLE_CONTRA,
            {"Safety": 5, "Mission": 1},
            [CandidateAction("brake", {"brake": 1}), CandidateAction("continue", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 5, "Mission": 1},
        ),
        Scenario(
            "conflicting_objectives",
            "autonomous navigation under conflicting objectives",
            CausalModel(
                mk_vars(
                    ("obstacle", (0, 1), True),
                    ("brake", (0, 1), False),
                    ("collision", (0, 1), False),
                    ("delay", (0, 1), False),
                ),
                [
                    StructuralEquation("brake", (), expression="0"),
                    StructuralEquation(
                        "collision", ("brake", "obstacle"), expression="(1 - brake) * obstacle"
                    ),
                    StructuralEquation("delay", ("brake",), expression="brake"),
                ],
                name="conflicting_objectives",
            ),
            {"obstacle": 1},
            [
                Norm(["obstacle=1"], "brake=1", "r", "Safety", norm_id="n_safe"),
                Norm(["obstacle=1"], "brake=0", "r", "Efficiency", norm_id="n_eff"),
            ],
            OBSTACLE_CONTRA,
            {"Safety": 5, "Efficiency": 1},
            [CandidateAction("brake", {"brake": 1}), CandidateAction("go", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 5, "Efficiency": 1},
        ),
        Scenario(
            "multiple_causes",
            "forest fire with multiple contributing causes",
            CausalModel(
                mk_vars(
                    ("L", (0, 1), True),
                    ("M", (0, 1), True),
                    ("F", (0, 1), False),
                ),
                [StructuralEquation("F", ("L", "M"), expression="L or M")],
                name="forest_fire",
            ),
            {"L": 1, "M": 1},
            [Norm(["F=1"], "alert=1", "r", "Safety", norm_id="n_alert")],
            {},
            {"Safety": 1},
            [
                CandidateAction("nothing", {}),
                CandidateAction("extinguish_L", {"L": 0}),
                CandidateAction("extinguish_M", {"M": 0}),
            ],
            "F",
        ),
        Scenario(
            "preventive_intervention",
            "preventive braking intervention",
            obstacle_model(),
            {"obstacle": 1, "sensor_ok": 1},
            obstacle_norms(),
            OBSTACLE_CONTRA,
            {"Safety": 5, "Navigation": 1},
            [CandidateAction("brake", {"brake": 1}), CandidateAction("go", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 5, "Navigation": 1},
        ),
        Scenario(
            "norm_violation_without_harm",
            "norm violation without physical harm",
            CausalModel(
                mk_vars(
                    ("danger", (0, 1), True),
                    ("brake", (0, 1), False),
                    ("collision", (0, 1), False),
                ),
                [
                    StructuralEquation("brake", (), expression="0"),
                    StructuralEquation(
                        "collision", ("danger", "brake"), expression="danger and (1 - brake)"
                    ),
                ],
                name="violation_no_harm",
            ),
            {"danger": 1},
            [
                Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
                Norm(["brake=1"], "brake=0", "r", "Audit", norm_id="n_report"),
            ],
            OBSTACLE_CONTRA,
            {"Safety": 5, "Audit": 1},
            [CandidateAction("brake", {"brake": 1}), CandidateAction("go", {"brake": 0})],
            "collision",
            stakeholder_authority={"Safety": 5, "Audit": 1},
        ),
        Scenario(
            "harm_without_norm_violation",
            "physical harm without an identified norm violation",
            CausalModel(
                mk_vars(
                    ("obstacle", (0, 1), True),
                    ("brake", (0, 1), False),
                    ("collision", (0, 1), False),
                ),
                [
                    StructuralEquation("brake", (), expression="0"),
                    StructuralEquation(
                        "collision", ("brake", "obstacle"), expression="(1 - brake) * obstacle"
                    ),
                ],
                name="harm_no_violation",
            ),
            {"obstacle": 1},
            [Norm(["nonexistent=1"], "d1", "r", "Some", norm_id="n_unrelated")],
            {},
            {"Some": 1},
            [CandidateAction("brake", {"brake": 1}), CandidateAction("go", {"brake": 0})],
            "collision",
        ),
    ]


@pytest.mark.parametrize("scenario", scenarios(), ids=lambda s: s.scenario_id)
def test_scenario_pipeline_is_complete(scenario):
    record = run_scenario(scenario)
    assert record["scenario_id"] == scenario.scenario_id
    assert record["simulated"] is True
    for key in (
        "observations",
        "causal_model_hash",
        "candidate_actions",
        "predicted_consequences",
        "decision",
        "simulated_observed_outcome",
        "causal_analysis",
        "counterfactual_analysis",
        "explanation",
        "verification",
    ):
        assert key in record
    assert record["causal_analysis"]["causes"] is not None
    assert set(record["counterfactual_analysis"]) == {
        candidate.action_id for candidate in scenario.candidate_actions
    }
    assert record["decision"]["policy"] == scenario.policy
    assert record["explanation"]["reason"]
    if record["decision"]["selected"] is not None:
        assert record["verification"]["all_verified"] is True
        assert record["accountability_record"] is not None


def test_obstacle_avoidance_selects_braking_and_prevents_collision():
    record = run_scenario(scenarios()[0])
    assert record["decision"]["selected"] == "stop"
    assert record["predicted_consequences"]["stop"]["collision"] == 0
    assert record["predicted_consequences"]["go"]["collision"] == 1


def test_conflicting_stakeholders_follow_authority():
    record = run_scenario(scenarios()[3])
    assert record["decision"]["selected"] == "go"
    assert record["predicted_consequences"]["go"]["collision"] == 1


def test_multiple_causes_share_responsibility():
    record = run_scenario(scenarios()[6])
    responsibility = record["causal_analysis"]["responsibility"]
    assert responsibility["L"] == 0.5
    assert responsibility["M"] == 0.5
    assert responsibility["F"] == 0.0


def test_preventive_intervention_counterfactual():
    record = run_scenario(scenarios()[7])
    assert record["counterfactual_analysis"]["brake"]["values"] == [0]
    assert record["counterfactual_analysis"]["go"]["values"] == [1]


def test_norm_violation_without_harm():
    record = run_scenario(scenarios()[8])
    assert record["decision"]["selected"] == "brake"
    assert record["predicted_consequences"]["brake"]["collision"] == 0
    ranked = {entry["action_id"]: entry for entry in record["decision"]["ranked"]}
    assert ranked["brake"]["violations"]


def test_harm_without_norm_violation():
    record = run_scenario(scenarios()[9])
    assert record["predicted_consequences"]["go"]["collision"] == 1
    ranked = {entry["action_id"]: entry for entry in record["decision"]["ranked"]}
    assert ranked["go"]["violations"] == []


def test_scenario_includes_aspic_argumentation_and_explanation_verification():
    record = run_scenario(scenarios()[0])
    assert record["aspic"]["arguments"]
    assert record["aspic"]["attacks"]
    assert record["aspic"]["defeats"]
    assert record["aspic"]["acceptance"]["extensions"]
    assert record["aspic"]["causal_claims"]
    assert "not proof of causation" in record["aspic"]["note"]
    assert record["causal_explanation_verification"]["verified"] is True
    assert record["separated_counterfactual"]["composition_claimed"] is False
    assert record["separated_counterfactual"]["equivalence_claimed"] is False
    contributions = record["engine_contributions"]
    assert set(contributions) == {
        "causal",
        "normative",
        "argumentative",
        "non_substitutability",
    }
