import pytest

from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, Literal
from jiminy.aspic.semantics import SemanticsLimit
from jiminy.aspic.theory import ArgumentationTheory


def make_theory(rules, contrariness, premises=("p",), rule_preferences=(), premise_preferences=()):
    return ArgumentationTheory(
        KnowledgeBase(premises=premises),
        rules,
        contrariness=Contrariness(contrariness),
        rule_preferences=rule_preferences,
        premise_preferences=premise_preferences,
    )


def mutual_attack_theory():
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["p"], "b"),
    ]
    return make_theory(rules, [("a", "b"), ("b", "a")])


def test_framework_and_traceability():
    theory = mutual_attack_theory()
    af = theory.framework()
    assert len(af.arguments) == 3  # p, a, b
    assert len(af.defeats) == 2
    assert af.by_id
    assert set(af.adjacency) == {a.id for a in af.arguments}
    for defeat in af.defeats:
        assert defeat.attacker.id in af.by_id
        assert defeat.target.id in af.by_id
        assert defeat.attack.witness.id in af.by_id
    data = af.to_dict()
    assert len(data["arguments"]) == 3
    assert len(data["defeats"]) == 2


def test_conflict_free():
    theory = mutual_attack_theory()
    args = theory.build_arguments()
    defeats = theory.defeats(args)
    a = next(x for x in args if x.conclusion == Literal("a"))
    b = next(x for x in args if x.conclusion == Literal("b"))
    assert theory.is_conflict_free({a}, defeats)
    assert not theory.is_conflict_free({a, b}, defeats)


def test_admissible():
    theory = mutual_attack_theory()
    args = theory.build_arguments()
    defeats = theory.defeats(args)
    a = next(x for x in args if x.conclusion == Literal("a"))
    b = next(x for x in args if x.conclusion == Literal("b"))
    assert theory.is_admissible({a}, args, defeats)
    assert theory.is_admissible({b}, args, defeats)
    assert not theory.is_admissible({a, b}, args, defeats)


def test_grounded_empty_on_mutual_attack():
    theory = mutual_attack_theory()
    ext = theory.grounded_extension()
    conclusions = {a.conclusion for a in ext}
    assert Literal("a") not in conclusions
    assert Literal("b") not in conclusions
    assert Literal("p") in conclusions


def test_complete_extensions_on_mutual_attack():
    theory = mutual_attack_theory()
    exts = theory.complete_extensions()
    assert len(exts) == 3
    assert {frozenset(x.conclusion for x in e if x.conclusion != Literal("p")) for e in exts} == {
        frozenset(),
        frozenset({Literal("a")}),
        frozenset({Literal("b")}),
    }


def test_preferred_extensions_are_not_merged():
    theory = mutual_attack_theory()
    exts = theory.preferred_extensions()
    assert len(exts) == 2
    assert all(len(e) == 2 for e in exts)  # p plus one of a/b
    assert any(Literal("a") in {x.conclusion for x in e} for e in exts)
    assert any(Literal("b") in {x.conclusion for x in e} for e in exts)


def test_stable_extensions_on_mutual_attack():
    theory = mutual_attack_theory()
    exts = theory.stable_extensions()
    assert len(exts) == 2


def test_no_stable_extension_on_odd_cycle():
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["p"], "b"),
        DefeasibleRule("d3", ["p"], "c"),
    ]
    theory = make_theory(rules, [("a", "b"), ("b", "c"), ("c", "a")])
    assert theory.stable_extensions() == []


def test_acceptance_skeptical_and_credulous():
    theory = mutual_attack_theory()
    result = theory.acceptance("preferred")
    a = next(x for x in result.credulous_arguments if x.conclusion == Literal("a"))
    b = next(x for x in result.credulous_arguments if x.conclusion == Literal("b"))
    assert a not in result.skeptical_arguments
    assert b not in result.skeptical_arguments
    assert Literal("a") in result.credulous_conclusions
    assert Literal("b") in result.credulous_conclusions
    assert Literal("a") not in result.skeptical_conclusions
    assert result.status[a.id] == "UNDECIDED"
    assert result.status[b.id] == "UNDECIDED"
    assert result.is_credulously_accepted("a")
    assert not result.is_skeptically_accepted("a")


def test_grounded_acceptance():
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["p"], "b"),
    ]
    # Pair (b, a) means a is a contrary of b, i.e. a attacks b.
    theory = make_theory(rules, [("b", "a")])
    result = theory.acceptance("grounded")
    assert result.is_skeptically_accepted("a")
    assert result.is_skeptically_accepted("p")
    assert not result.is_skeptically_accepted("b")


def test_semantics_limit_is_explicit():
    theory = mutual_attack_theory()
    args = theory.build_arguments()
    defeats = theory.defeats(args)
    with pytest.raises(SemanticsLimit):
        theory.extensions("preferred", arguments=args, defeats=defeats, max_subsets=1)
