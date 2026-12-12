import pytest

from jiminy.aspic.arguments import (
    ArgumentBuilder,
    ArgumentConstructionLimit,
    CyclicArgumentError,
)
from jiminy.aspic.language import DefeasibleRule, KnowledgeBase, Literal, StrictRule


def build(kb, rules, **kwargs):
    return ArgumentBuilder(kb, rules).build(**kwargs)


def test_premise_arguments():
    kb = KnowledgeBase(axioms={"a"}, premises={"b"})
    args = build(kb, [])

    by_conclusion = {a.conclusion: a for a in args}
    assert set(by_conclusion) == {Literal("a"), Literal("b")}
    assert by_conclusion[Literal("a")].top_rule is None
    assert by_conclusion[Literal("a")].premises == {Literal("a")}
    assert by_conclusion[Literal("a")].ordinary_premises == set()
    assert by_conclusion[Literal("b")].ordinary_premises == {Literal("b")}
    assert by_conclusion[Literal("b")].is_strict
    assert by_conclusion[Literal("b")].is_firm is False


def test_strict_chain_and_subarguments():
    kb = KnowledgeBase(axioms={"p"})
    rules = [
        StrictRule("s1", ["p"], "q"),
        StrictRule("s2", ["q"], "r"),
    ]
    args = build(kb, rules)
    by_conclusion = {a.conclusion: a for a in args}

    r = by_conclusion[Literal("r")]
    q = by_conclusion[Literal("q")]
    p = by_conclusion[Literal("p")]

    assert r.top_rule == rules[1]
    assert r.children == (q,)
    assert set(r.subarguments) == {r, q, p}
    assert r.premises == {Literal("p")}
    assert r.rules == {rules[0], rules[1]}
    assert r.defeasible_rules == set()
    assert r.last_defeasible_rules == set()
    assert r.is_strict
    assert r.is_firm


def test_defeasible_chain_and_ldr():
    kb = KnowledgeBase(premises={"p"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", ["q"], "r"),
    ]
    args = build(kb, rules)
    by_conclusion = {a.conclusion: a for a in args}

    q = by_conclusion[Literal("q")]
    r = by_conclusion[Literal("r")]

    assert q.last_defeasible_rules == {rules[0].name}
    assert r.last_defeasible_rules == {rules[1].name}
    assert r.defeasible_rules == {rules[0].name, rules[1].name}
    assert r.premises == {Literal("p")}
    assert r.ordinary_premises == {Literal("p")}
    assert r.is_strict is False


def test_strict_top_rule_inherits_last_defeasible_rules():
    kb = KnowledgeBase(premises={"p"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        StrictRule("s1", ["q"], "r"),
    ]
    args = build(kb, rules)
    r = next(a for a in args if a.conclusion == Literal("r"))
    assert r.top_rule == rules[1]
    assert r.last_defeasible_rules == {"d1"}
    assert r.is_strict is False


def test_rule_without_antecedents():
    kb = KnowledgeBase()
    rules = [StrictRule("s0", [], "t")]
    args = build(kb, rules)
    assert len(args) == 1
    a = args[0]
    assert a.conclusion == Literal("t")
    assert a.premises == set()
    assert a.top_rule == rules[0]
    assert a.is_strict


def test_cycle_rejected_by_default():
    kb = KnowledgeBase(premises={"p"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", ["q"], "p"),
    ]
    with pytest.raises(CyclicArgumentError):
        build(kb, rules)


def test_cycle_quotient_mode_is_finite_and_flagged():
    kb = KnowledgeBase(premises={"p"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", ["q"], "p"),
    ]
    builder = ArgumentBuilder(kb, rules)
    args = builder.build(cycle_policy="quotient")
    assert builder.cycle_detected is True
    assert args
    assert len({a.id for a in args}) == len(args)


def test_canonical_cyclic_theory_quotient_is_experimental_approximation():
    # Canonical rule-derivation cycle: p => q and q => p with premise p.
    # ASPIC+ arguments are finite rule sequences, so the full set of finite
    # arguments is infinite.  The quotient policy is a documented experimental
    # approximation, not a published semantics for cyclic rule theories.
    kb = KnowledgeBase(premises={"p"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", ["q"], "p"),
    ]
    builder = ArgumentBuilder(kb, rules)
    result = builder.build_result(cycle_policy="quotient")
    assert result.cycle_detected is True
    assert result.complete is False
    assert result.limit_reached is False
    assert "experimental approximation" in result.reason
    conclusions = {str(argument.conclusion) for argument in result.arguments}
    assert {"p", "q"} <= conclusions
    assert any(
        argument.top_rule is None and str(argument.conclusion) == "p"
        for argument in result.arguments
    )


def test_cycle_unroll_exceeding_depth_raises_explicitly():
    kb = KnowledgeBase(premises={"p"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", ["q"], "p"),
    ]
    builder = ArgumentBuilder(kb, rules)
    with pytest.raises(ArgumentConstructionLimit):
        builder.build(cycle_policy="unroll", max_depth=2)
    diagnostics = builder.diagnostics()
    assert diagnostics["cycle_detected"] is True
    assert diagnostics["limit_reached"] is True
    assert diagnostics["complete"] is False


def test_acyclic_theory_unroll_is_complete():
    kb = KnowledgeBase(axioms={"p"})
    rules = [
        StrictRule("s1", ["p"], "q"),
        StrictRule("s2", ["q"], "r"),
    ]
    builder = ArgumentBuilder(kb, rules)
    result = builder.build_result(cycle_policy="unroll")
    assert result.complete is True
    assert result.cycle_detected is False
    assert {str(a.conclusion) for a in result.arguments} == {"p", "q", "r"}


def test_construction_limit_is_explicit():
    kb = KnowledgeBase(axioms={"a"}, premises={"b"})
    with pytest.raises(ArgumentConstructionLimit):
        build(kb, [], max_arguments=1)


def test_duplicate_rule_names_are_rejected():
    kb = KnowledgeBase(axioms={"p"})
    rules = [
        StrictRule("r1", ["p"], "q"),
        StrictRule("r1", ["p"], "r"),
    ]
    with pytest.raises(ValueError):
        build(kb, rules)


def test_argument_ids_are_deterministic():
    kb = KnowledgeBase(axioms={"p"})
    rules = [StrictRule("s1", ["p"], "q")]
    first = build(kb, rules)
    second = build(kb, rules)
    assert [a.id for a in first] == [a.id for a in second]
