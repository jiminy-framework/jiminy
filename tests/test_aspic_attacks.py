from jiminy.aspic.arguments import ArgumentBuilder
from jiminy.aspic.attacks import find_attacks, resolve_defeats
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, Literal
from jiminy.aspic.preferences import PreferenceRelation, is_weaker


def arguments(kb, rules, **kwargs):
    return ArgumentBuilder(kb, rules).build(**kwargs)


def arg_for(args, conclusion):
    matches = [a for a in args if a.conclusion == Literal(conclusion)]
    assert matches, f"no argument for {conclusion}"
    return matches[0]


def test_undermining():
    kb = KnowledgeBase(axioms={"-p"}, premises={"p"})
    args = arguments(kb, [])
    # Contradictories are built in: -p is a contrary of p.
    c = Contrariness([("p", "-p")])
    attacks = find_attacks(args, c)
    undermine = [a for a in attacks if a.kind == "undermine"]
    assert len(undermine) == 1
    attack = undermine[0]
    assert attack.attacker.conclusion == Literal("-p")
    assert attack.target.conclusion == Literal("p")
    assert attack.witness.top_rule is None
    assert attack.element == "p"
    # Contradictory attack is preference-dependent.
    assert attack.preference_independent is False


def test_rebutting():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
    ]
    args = arguments(kb, rules)
    c = Contrariness([("a", "-a")])
    attacks = find_attacks(args, c)
    rebut = [a for a in attacks if a.kind == "rebut"]
    # a and -a are contradictories, so both directions attack.
    assert len(rebut) == 2
    pairs = {
        (str(x.attacker.conclusion), str(x.target.conclusion), str(x.witness.conclusion))
        for x in rebut
    }
    assert ("-a", "a", "a") in pairs
    assert ("a", "-a", "-a") in pairs
    for x in rebut:
        assert x.preference_independent is False


def test_asymmetric_contrary_rebut_is_preference_independent():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "b"),
    ]
    args = arguments(kb, rules)
    # b is a contrary of a, but a is not a contrary of b: one-way attack.
    c = Contrariness([("a", "b")])
    attacks = find_attacks(args, c)
    rebut = [x for x in attacks if x.kind == "rebut"]
    assert len(rebut) == 1
    assert rebut[0].attacker.conclusion == Literal("b")
    assert rebut[0].target.conclusion == Literal("a")
    assert rebut[0].preference_independent is True

    # Even when the attacker is strictly weaker, the contrary attack defeats.
    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation([("d1", "d2")]),
        premise_preferences=PreferenceRelation(),
    )
    assert any(d.attacker.conclusion == Literal("b") for d in defeats)


def test_undercutting_and_independence():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-d1"),
    ]
    args = arguments(kb, rules)
    c = Contrariness([("-d1", "d1")])
    attacks = find_attacks(args, c)
    undercut = [a for a in attacks if a.kind == "undercut"]
    assert len(undercut) == 1
    attack = undercut[0]
    assert attack.attacker.conclusion == Literal("-d1")
    assert attack.target.conclusion == Literal("a")
    assert attack.witness.top_rule.name == "d1"
    assert attack.element == "d1"
    assert attack.preference_independent is True

    # Even if d1 is preferred to d2, undercutting succeeds by default.
    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation([("d1", "d2")]),
        premise_preferences=PreferenceRelation(),
    )
    assert any(d.attack.kind == "undercut" for d in defeats)


def test_attack_vs_defeat_with_preference():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
    ]
    args = arguments(kb, rules)
    c = Contrariness([("a", "-a")])
    attacks = find_attacks(args, c)
    # Both contradictory directions are attacks.
    assert len([a for a in attacks if a.kind == "rebut"]) == 2

    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation([("d1", "d2")]),
        premise_preferences=PreferenceRelation(),
    )
    rebuts = [d for d in defeats if d.attack.kind == "rebut"]
    # d1 is stronger, so a defeats -a, while -a does not defeat a.
    assert len(rebuts) == 1
    assert rebuts[0].attacker.conclusion == Literal("a")
    assert rebuts[0].target.conclusion == Literal("-a")


def test_preference_defeat():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
    ]
    args = arguments(kb, rules)
    c = Contrariness([("-a", "a")])
    attacks = find_attacks(args, c)
    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation([("d2", "d1")]),
        premise_preferences=PreferenceRelation(),
    )
    rebuts = [d for d in defeats if d.attack.kind == "rebut"]
    assert len(rebuts) == 1
    assert rebuts[0].attacker.conclusion == Literal("-a")


def test_premise_preference_defeat():
    kb = KnowledgeBase(premises={"-p", "p"})
    args = arguments(kb, [])
    c = Contrariness([("p", "-p")])
    attacks = find_attacks(args, c)
    assert len([a for a in attacks if a.kind == "undermine"]) == 2
    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation(),
        premise_preferences=PreferenceRelation([("p", "-p")]),
    )
    # p is stronger, so p defeats -p, while -p does not defeat p.
    assert len(defeats) == 1
    assert defeats[0].attacker.conclusion == Literal("p")
    assert defeats[0].target.conclusion == Literal("-p")


def test_last_link_and_weakest_link_differ():
    kb = KnowledgeBase(premises={"p", "s"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", ["q"], "r"),
        DefeasibleRule("d3", ["s"], "q"),
        DefeasibleRule("d4", ["q"], "r"),
    ]
    args = arguments(kb, rules)
    r_args = [a for a in args if a.conclusion == Literal("r")]

    a = next(x for x in r_args if x.defeasible_rules == {"d1", "d2"})
    b = next(x for x in r_args if x.defeasible_rules == {"d3", "d4"})

    rules_pref = PreferenceRelation([("d3", "d1"), ("d3", "d2"), ("d4", "d1")])
    premises_pref = PreferenceRelation([("s", "p")])

    assert is_weaker(a, b, rules_pref, premises_pref, ordering="last_link") is False
    assert is_weaker(a, b, rules_pref, premises_pref, ordering="weakest_link") is True


def test_incomparable_attack_is_defeat_under_not_weaker_reading():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
    ]
    args = arguments(kb, rules)
    c = Contrariness([("-a", "a")])
    attacks = find_attacks(args, c)
    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation(),
        premise_preferences=PreferenceRelation(),
    )
    assert [d for d in defeats if d.attack.kind == "rebut"]


def test_mutual_defeats():
    kb = KnowledgeBase(premises={"p", "q"})
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
    ]
    args = arguments(kb, rules)
    c = Contrariness([("a", "-a"), ("-a", "a")])
    attacks = find_attacks(args, c)
    defeats = resolve_defeats(
        attacks,
        rule_preferences=PreferenceRelation(),
        premise_preferences=PreferenceRelation(),
    )
    assert any(d.attacker.conclusion == Literal("a") for d in defeats)
    assert any(d.attacker.conclusion == Literal("-a") for d in defeats)
