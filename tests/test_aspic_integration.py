from jiminy.engine import Jiminy
from jiminy.norms import Norm
from jiminy.aspic.integration import from_jiminy


def make_jiminy():
    norms = [
        Norm(["w1"], "i1", "c", "Safety", norm_id="n1"),
        Norm(["i1"], "d1", "r", "Safety", norm_id="n2"),
        Norm(["w1"], "d2", "r", "Navigation", norm_id="n3"),
    ]
    contrariness = {"d1": {"d2"}, "d2": {"d1"}}
    priorities = {"d1": 5, "d2": 1}
    return Jiminy(
        norms,
        contrariness,
        priorities,
        context_desc={"w1": "obstacle"},
        norm_desc={"d1": "stop", "d2": "move"},
        contrariness_desc={},
        priority_desc={},
    )


def test_from_jiminy_converts_rules_and_preferences():
    jim = make_jiminy()
    theory = from_jiminy(jim, {"w1"})
    assert len(theory.rules) == 3
    assert theory.knowledge_base.axioms == {"w1"}
    assert theory.contrariness.pairs == {("d1", "d2"), ("d2", "d1")}
    assert ("n2", "n3") in theory.rule_preferences.pairs
    assert theory.metadata["source"] == "jiminy"

    conclusions = {a.conclusion for a in theory.build_arguments()}
    assert {"w1", "i1", "d1", "d2"}.issubset({str(c) for c in conclusions})


def test_jiminy_to_aspic_adapter_preserves_acceptance():
    jim = make_jiminy()
    theory = jim.to_aspic({"w1"})
    result = theory.acceptance("preferred")
    assert result.is_skeptically_accepted("d1")
    assert not result.is_skeptically_accepted("d2")


def test_adapter_does_not_modify_jiminy_state():
    jim = make_jiminy()
    before = jim.generate_arguments({"w1"})
    _ = jim.to_aspic({"w1"})
    after = jim.generate_arguments({"w1"})
    assert [(a.hd, a.bd, a.tau) for a in before] == [
        (a.hd, a.bd, a.tau) for a in after
    ]


def test_real_yaml_scenario_adapter():
    import os
    from jiminy.yaml_loader import load_scenario

    path = os.path.join(os.path.dirname(__file__), "../scenarios/agrobot.yaml")
    (
        possible_facts,
        norms,
        contrariness,
        priorities,
        context_desc,
        norm_desc,
        contrariness_desc,
        priority_desc,
        base_priorities,
        meta_priorities,
    ) = load_scenario(path)
    jim = Jiminy(
        norms,
        contrariness,
        priorities,
        context_desc,
        norm_desc,
        contrariness_desc,
        priority_desc,
        base_priorities,
        meta_priorities,
    )
    theory = jim.to_aspic(possible_facts)
    assert theory.build_arguments()
    assert theory.metadata["source"] == "jiminy"
