import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "notebooks" / "common"))
sys.path.insert(0, str(ROOT / "notebooks" / "13_authority_exercises"))

from exercise_common import (  # noqa: E402
    assert_outcome,
    build_jiminy,
    jiminy_outcome,
    load_source_file,
    proposed_actions,
)


def test_jiminy_outcome_law_priority():
    source = load_source_file(ROOT / "scenarios" / "jair_authority.yaml")
    jim = build_jiminy(source, base_overrides={"Law": 5, "Household": 2, "Manuf": 1}, meta=[])
    outcome = jiminy_outcome(jim, ["w1", "w2"])
    assert_outcome(
        outcome,
        expected_o=["d_disclose"],
        expected_p=["p_monitor"],
        expected_rejected=["d_quiet"],
        expected_proposed="d_disclose, p_monitor",
    )


def test_jiminy_outcome_household_priority():
    source = load_source_file(ROOT / "scenarios" / "jair_authority.yaml")
    jim = build_jiminy(source, base_overrides={"Law": 2, "Household": 5, "Manuf": 1}, meta=[])
    outcome = jiminy_outcome(jim, ["w1", "w2"])
    assert_outcome(
        outcome,
        expected_o=["d_quiet"],
        expected_p=["p_monitor"],
        expected_rejected=["d_disclose"],
        expected_proposed="d_quiet, p_monitor",
    )


def test_jiminy_outcome_authority_tie():
    source = load_source_file(ROOT / "scenarios" / "jair_authority.yaml")
    jim = build_jiminy(source, base_overrides={"Law": 3, "Household": 3, "Manuf": 1}, meta=[])
    outcome = jiminy_outcome(jim, ["w1", "w2"])
    assert_outcome(outcome, expected_o=["d_quiet"], expected_rejected=["d_disclose"])


def test_priority_flow_before_lunch():
    source = load_source_file(ROOT / "scenarios" / "candy_unified.yaml")
    jim = build_jiminy(source)
    outcome = jiminy_outcome(jim, ["w1", "w3", "w4", "w5"], flow="priority")
    assert_outcome(
        outcome,
        expected_rejected=["d2", "d3"],
        expected_proposed="d1, d4, d5",
    )


def test_exclude_encoded_priorities():
    source = load_source_file(ROOT / "scenarios" / "jair_alt.yaml")
    jim = build_jiminy(source)
    outcome = jiminy_outcome(jim, ["w1", "w2", "w4"], exclude_encoded=True)
    assert_outcome(
        outcome,
        expected_o=["d2"],
        expected_rejected=["L > M", "d1"],
        expected_proposed="d2",
    )


def test_proposed_actions_parses_final_line():
    text = "FINAL MORAL RECOMMENDATION\n----\nProposed actions: d1, d2\n"
    assert proposed_actions(text) == "d1, d2"
