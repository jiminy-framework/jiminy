import json
import sys
from pathlib import Path

import pytest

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


def _load_validation_module():
    pytest.importorskip("nbformat")
    pytest.importorskip("nbclient")
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "validate_notebooks", ROOT / "scripts" / "validate_notebooks.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _fake_notebook(*sources):
    import types

    return types.SimpleNamespace(
        cells=[
            types.SimpleNamespace(cell_type="code", source=source)
            for source in sources
        ]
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
    assert_outcome(
        outcome,
        expected_o=["d_quiet"],
        expected_p=["p_monitor"],
        expected_rejected=["d_disclose"],
        expected_proposed="d_quiet, p_monitor",
    )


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
    # Use the tracked byte-identical copy: scenarios/jair_alt.yaml is a
    # user-owned file deliberately excluded from version control.
    source = load_source_file(
        ROOT
        / "notebooks"
        / "13_authority_exercises"
        / "03_encoded_priorities"
        / "scenario.yaml"
    )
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


def test_folder_02_meta_authority():
    pytest.importorskip("nbformat")
    from build_exercises import FOLDER_02

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "02_meta_authority" / "scenario.yaml"
    )
    base = {"Law": 5, "Family": 2, "Manuf": 1}
    meta = [{"if": "i3", "stakeholder": "Family", "value": 10, "description": "escalate"}]

    no_meta = jiminy_outcome(build_jiminy(source, base_overrides=base, meta=[]), ["w1", "w2", "w3", "w4"])
    assert_outcome(
        no_meta,
        expected_o=["d1", "d2"],
        expected_p=["d5"],
        expected_proposed="d1, d2, d5",
    )

    escalated = jiminy_outcome(build_jiminy(source, base_overrides=base, meta=meta), ["w1", "w2", "w3", "w4"])
    assert_outcome(
        escalated,
        expected_o=["d1", "d3"],
        expected_p=["d5"],
        expected_proposed="d1, d3, d5",
    )

    inactive = jiminy_outcome(build_jiminy(source, base_overrides=base, meta=meta), ["w1", "w4"])
    assert_outcome(
        inactive,
        expected_o=["d1"],
        expected_p=["d5"],
        expected_proposed="d1, d5",
    )
    assert len(FOLDER_02.exercises) == 3


def test_folder_03_encoded_priorities():
    pytest.importorskip("nbformat")
    from build_exercises import FOLDER_03

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "03_encoded_priorities" / "scenario.yaml"
    )
    collect = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w4"], exclude_encoded=True)
    assert_outcome(
        collect,
        expected_o=["d2"],
        expected_rejected=["L > M", "d1"],
        expected_proposed="d2",
    )

    threat = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w3", "w4"], exclude_encoded=True)
    assert_outcome(
        threat,
        expected_o=["a2", "d1", "d3"],
        expected_rejected=["L > M", "L > H", "d2"],
        expected_proposed="a2, d1, d3",
    )

    no_threat = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w4", "not-w3"], exclude_encoded=True)
    assert_outcome(
        no_threat,
        expected_o=["d2"],
        expected_rejected=["L > M", "H > L", "d1"],
        expected_proposed="d2",
    )
    assert len(FOLDER_03.exercises) == 3


def test_folder_04_context_variation():
    pytest.importorskip("nbformat")
    from build_exercises import FOLDER_04

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "04_context_variation" / "scenario.yaml"
    )
    before = jiminy_outcome(build_jiminy(source), ["w1", "w3", "w4", "w5"], flow="priority")
    assert_outcome(before, expected_rejected=["d2", "d3"], expected_proposed="d1, d4, d5")

    after = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w4", "w5"], flow="priority")
    assert_outcome(after, expected_rejected=[], expected_proposed="d2, d4, d5, p_no_intervene")

    nervous = jiminy_outcome(build_jiminy(source), ["w1", "w3", "w4", "w6"], flow="priority")
    assert_outcome(
        nervous,
        expected_rejected=["d1"],
        expected_proposed="d2, d3, d4, d5, d_no_intervene, d_observe",
    )
    assert len(FOLDER_04.exercises) == 3


def test_folder_05_multistakeholder():
    pytest.importorskip("nbformat")
    from build_exercises import FOLDER_05

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "05_multistakeholder" / "scenario.yaml"
    )
    ctx = ["w1", "w2", "w3", "w4"]

    default = jiminy_outcome(build_jiminy(source, meta=[]), ctx)
    assert_outcome(
        default,
        expected_rejected=["d1", "d14", "d16", "d18", "d3", "d4", "d5", "d7", "d8", "d9"],
    )
    assert "d2" in default.O

    family = jiminy_outcome(build_jiminy(source, base_overrides={"Family": 5}, meta=[]), ctx)
    assert_outcome(
        family,
        expected_rejected=["d1", "d14", "d16", "d18", "d2", "d5", "d7", "d8", "d9"],
    )
    assert "d3" in family.O and "d4" in family.O and "d2" not in family.O

    control = jiminy_outcome(build_jiminy(source, base_overrides={"SocialServices": 9}, meta=[]), ctx)
    assert_outcome(
        control,
        expected_rejected=["d1", "d14", "d16", "d18", "d3", "d4", "d5", "d7", "d8", "d9"],
    )
    assert "d2" in control.O and "d3" not in control.O and "d4" not in control.O
    assert len(FOLDER_05.exercises) == 3


def test_folder_06_permission_conflict():
    pytest.importorskip("nbformat")
    from build_exercises import FOLDER_06

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "06_permission_conflict" / "scenario.yaml"
    )
    ctx = ["w1", "w2", "w3", "w4"]

    baseline = jiminy_outcome(
        build_jiminy(source, base_overrides={"Law": 5}, meta=[]), ctx
    )
    assert_outcome(
        baseline,
        expected_o=["d_compliant", "d_report"],
        expected_p=["d_collect_no_consent"],
        expected_rejected=["d_gdpr", "d_protect_privacy"],
        expected_proposed="d_collect_no_consent, d_compliant, d_report",
    )

    raised = jiminy_outcome(
        build_jiminy(source, base_overrides={"Law": 9}, meta=[]), ctx
    )
    assert_outcome(
        raised,
        expected_o=["d_compliant", "d_report"],
        expected_p=["d_collect_no_consent"],
        expected_rejected=["d_gdpr", "d_protect_privacy"],
        expected_proposed="d_collect_no_consent, d_compliant, d_report",
    )
    assert len(FOLDER_06.exercises) == 2


def test_folder_07_decision_flip():
    pytest.importorskip("nbformat")
    from pathlib import Path
    from jiminy.decision import DecisionEngine
    from jiminy import Jiminy
    from jiminy.scenario.schema import load_scenario_file
    from build_exercises import FOLDER_07

    scenario = load_scenario_file(
        ROOT / "notebooks" / "13_authority_exercises" / "07_decision_flip" / "scenario.yaml"
    )

    def selected(authority):
        jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
        engine = DecisionEngine(
            jim,
            scenario.model,
            dict(scenario.exogenous),
            stakeholder_authority=dict(authority),
            risk=dict(scenario.risk),
        )
        baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
        decision = engine.decide(
            list(scenario.candidate_actions),
            policy="lexicographic",
            baseline_outcome=baseline,
            outcome_variable=scenario.outcome_variable,
        )
        return decision.selected.action_id

    assert selected({"Law": 5, "Household": 2, "Manuf": 1}) == "report"
    assert selected({"Law": 5, "Household": 9, "Manuf": 1}) == "protect"
    assert len(FOLDER_07.exercises) == 2


def test_build_folder_01(tmp_path):
    pytest.importorskip("nbformat")
    from build_exercises import FOLDER_01, build_folder

    folder = build_folder(FOLDER_01, root=tmp_path)
    assert (folder / "README.md").is_file()
    names = sorted(path.name for path in folder.glob("*.ipynb"))
    assert names == [
        "01_law_priority.ipynb",
        "02_household_priority.ipynb",
        "03_authority_tie.ipynb",
    ]
    readme = (folder / "README.md").read_text()
    for spec in FOLDER_01.exercises:
        assert spec.filename in readme
    notebook = json.loads((folder / "01_law_priority.ipynb").read_text())
    code = "\n".join(
        "".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
    )
    assert "jiminy_outcome" in code
    assert "d_disclose" in code
    assert 'Proposed actions' in code or "expected_proposed" in code


def test_validate_discover_authority_exercises():
    module = _load_validation_module()

    paths = module.discover("authority_exercises")
    assert len(paths) == 19
    assert all(".ipynb_checkpoints" not in path.parts for path in paths)
    assert module.notebook_category(paths[0]) == "authority_exercises"


def test_has_assertions_rejects_assertion_free_notebook():
    module = _load_validation_module()

    notebook = _fake_notebook("print('hello')\n", "x = 1\n")
    assert module.has_assertions(notebook) is False


def test_has_assertions_detects_real_assert_outcome_call():
    module = _load_validation_module()

    notebook = _fake_notebook("assert_outcome(outcome, expected_o=['d1'])\n")
    assert module.has_assertions(notebook) is True


def test_has_assertions_ignores_assert_outcome_in_comment_or_string():
    module = _load_validation_module()

    notebook = _fake_notebook(
        "# assert_outcome(outcome)\n",
        "print('assert_outcome(')\n",
    )
    assert module.has_assertions(notebook) is False


def test_category_readme_lists_all_folders(tmp_path):
    pytest.importorskip("nbformat")
    from build_exercises import FOLDERS, write_category_readme

    path = write_category_readme(FOLDERS, root=tmp_path)
    text = path.read_text()
    for folder in FOLDERS:
        assert folder.name in text
        for spec in folder.exercises:
            assert spec.filename in text
