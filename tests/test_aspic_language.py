import pytest

from jiminy.aspic.language import (
    Contrariness,
    DefeasibleRule,
    KnowledgeBase,
    Literal,
    Rule,
    StrictRule,
)


def test_literal_negation():
    a = Literal("a")
    na = Literal("-a")
    assert a.negated == na
    assert na.negated == a
    assert Literal("¬a") == na
    assert a.atom == "a"
    assert na.atom == "a"


def test_literal_rejects_invalid_values():
    with pytest.raises(ValueError):
        Literal("")
    with pytest.raises(ValueError):
        Literal("-")
    with pytest.raises(ValueError):
        Literal("--a")


def test_rule_validation_and_kind():
    r = StrictRule("s1", ["a", "b"], "c")
    d = DefeasibleRule("d1", ["a"], "-c")
    assert r.kind == "strict"
    assert d.kind == "defeasible"
    assert r.is_strict
    assert d.is_defeasible
    assert r.antecedents == (Literal("a"), Literal("b"))

    with pytest.raises(ValueError):
        Rule("", ["a"], "b", "strict")
    with pytest.raises(ValueError):
        Rule("r1", ["a"], "b", "other")


def test_rule_names_must_be_unique_in_theory_but_rules_are_hashable():
    a = DefeasibleRule("d1", ["p"], "q")
    b = DefeasibleRule("d1", ["p"], "q")
    assert a == b
    assert len({a, b}) == 1


def test_kb_disjointness_and_lookup():
    kb = KnowledgeBase(axioms={"a"}, premises={"b"})
    assert kb.is_axiom(Literal("a"))
    assert kb.is_premise(Literal("b"))
    assert not kb.is_premise(Literal("a"))
    assert kb.all() == {Literal("a"), Literal("b")}

    with pytest.raises(ValueError):
        KnowledgeBase(axioms={"a"}, premises={"a"})


def test_contrary_lookup_and_symmetry():
    c = Contrariness([("a", "-a"), ("-a", "a"), ("d1", "d2")])
    assert c.of("a") == {"-a"}
    assert c.is_contrary("a", "-a")
    assert c.is_contrary("-a", "a")
    assert c.is_contrary("d1", "d2")
    assert not c.is_contrary("d2", "d1")


def test_contrariness_from_mapping():
    c = Contrariness.from_mapping({"a": {"-a"}, "b": {"c"}})
    assert c.of("a") == {"-a"}
    # Classical negation is built in: -b is also a contrary of b.
    assert c.of("b") == {"c", "-b"}
    assert c.of("unknown") == {"-unknown"}

    explicit = Contrariness.from_mapping(
        {"a": {"-a"}, "b": {"c"}}, include_contradictories=False
    )
    assert explicit.of("b") == {"c"}
    assert explicit.of("unknown") == set()


def test_from_attack_mapping_reverses_direction():
    # JIMINY mapping: a attacks b means a is a contrary of b.
    c = Contrariness.from_attack_mapping({"a": {"b"}})
    assert c.is_contrary("b", "a")
    assert not c.is_contrary("a", "b")
    assert c.is_contradictory("x", "-x")
    assert not c.is_contradictory("a", "b")
