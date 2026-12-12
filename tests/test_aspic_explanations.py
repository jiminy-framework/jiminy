from jiminy.aspic.explanations import (
    explain_conclusion,
    sensitivity_analysis,
    why_accepted,
    why_rejected,
)
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, Literal
from jiminy.aspic.preferences import PreferenceRelation
from jiminy.aspic.serialization import (
    framework_to_json,
    theory_from_json,
    theory_to_json,
    theory_to_yaml,
    write_dot,
)
from jiminy.aspic.theory import ArgumentationTheory


def make_theory(rule_preferences=()):
    return ArgumentationTheory(
        KnowledgeBase(premises={"p", "q"}),
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
        ],
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
        rule_preferences=PreferenceRelation(rule_preferences),
    )


def test_why_accepted_and_supporting_trace():
    theory = make_theory([("d1", "d2")])
    info = why_accepted(theory, "a", semantics="preferred")
    assert info["accepted"] is True
    assert info["skeptically_accepted"] is True
    assert "p" in info["supporting_premises"]
    assert "d1" in info["applied_rules"]
    assert info["defeats_by"]
    assert info["semantics"] == "preferred"
    assert info["verifiable"] is True


def test_why_rejected_and_attack_trace():
    theory = make_theory([("d1", "d2")])
    info = why_rejected(theory, "-a", semantics="preferred")
    assert info["rejected"] is True
    assert info["attackers"]
    assert info["defeats_against"]
    assert any(x["kind"] == "rebut" for x in info["defeats_against"])
    assert info["verifiable"] is True


def test_explain_conclusion_is_structured_and_narrative():
    theory = make_theory([("d1", "d2")])
    info = explain_conclusion(theory, "a", semantics="preferred")
    assert info["accepted"] is True
    assert info["extensions"]
    assert info["argument_ids"]
    assert info["statuses"] == ["IN"]
    assert info["narrative"]
    assert info["verifiable"] is True


def test_sensitivity_analysis_finds_premise_removal():
    theory = make_theory([("d1", "d2")])
    changes = sensitivity_analysis(theory, "a", semantics="preferred")
    assert any(
        c["change"] == "remove_premise" and c["element"] == "p" for c in changes
    )
    assert all(c["verifiable"] for c in changes)


def test_json_roundtrip_preserves_theory():
    theory = make_theory([("d1", "d2")])
    text = theory_to_json(theory)
    restored = theory_from_json(text)
    assert restored.knowledge_base.axioms == theory.knowledge_base.axioms
    assert restored.knowledge_base.premises == theory.knowledge_base.premises
    assert restored.rules == theory.rules
    assert restored.contrariness.pairs == theory.contrariness.pairs
    assert restored.rule_preferences.pairs == theory.rule_preferences.pairs
    assert restored.premise_preferences.pairs == theory.premise_preferences.pairs
    assert {
        a.conclusion for a in restored.build_arguments()
    } == {a.conclusion for a in theory.build_arguments()}


def test_yaml_roundtrip_preserves_theory():
    from jiminy.aspic.serialization import theory_from_yaml

    theory = make_theory([("d1", "d2")])
    restored = theory_from_yaml(theory_to_yaml(theory))
    assert restored.rules == theory.rules
    assert restored.contrariness.pairs == theory.contrariness.pairs


def test_framework_json_and_dot_export(tmp_path):
    theory = make_theory([("d1", "d2")])
    framework = theory.framework()
    data = framework_to_json(framework)
    assert '"arguments"' in data
    assert '"defeats"' in data
    dot_path = tmp_path / "aspic.dot"
    write_dot(framework, str(dot_path))
    dot = dot_path.read_text()
    assert "digraph ASPIC" in dot
    assert "->" in dot
