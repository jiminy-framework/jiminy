"""Tests for configurable transposition closure and postulate scope."""

from __future__ import annotations

import pytest

from jiminy.aspic.language import (
    Contrariness,
    KnowledgeBase,
    Literal,
    StrictRule,
)
from jiminy.aspic.theory import ArgumentationTheory, transposition_closure


def test_transposition_precondition_false_without_closure():
    theory = ArgumentationTheory(
        KnowledgeBase(axioms={"a", "b"}),
        [StrictRule("s1", ["a", "b"], "c")],
    )
    report = theory.rationality_postulates(
        theory.grounded_extension(), semantics="grounded"
    )
    assert (
        report["preconditions"]["strict_rules_closed_under_transposition"]
        is False
    )


def test_transposition_closure_generates_rules_with_provenance():
    theory = ArgumentationTheory(
        KnowledgeBase(axioms={"a", "b"}),
        [StrictRule("s1", ["a", "b"], "c")],
        transposition=True,
    )
    keys = {(frozenset(r.antecedents), r.consequent) for r in theory.strict_rules}
    # Transposition of a,b -> c on a: b,-c -> -a.
    assert (frozenset({Literal("b"), Literal("-c")}), Literal("-a")) in keys
    # Transposition on b: a,-c -> -b.
    assert (frozenset({Literal("a"), Literal("-c")}), Literal("-b")) in keys
    assert theory.transposition_enabled is True
    assert theory.transposition_complete is True
    assert theory.metadata["transposition"]["generated"]
    report = theory.rationality_postulates(
        theory.grounded_extension(), semantics="grounded"
    )
    assert report["preconditions"]["strict_rules_closed_under_transposition"] is True


def test_transposition_closure_is_idempotent():
    rules = [StrictRule("s1", ["a", "b"], "c")]
    closed, provenance, complete = transposition_closure(rules)
    assert complete is True
    closed_again, provenance_again, complete_again = transposition_closure(closed)
    assert set(closed_again) == set(closed)
    assert provenance_again == []
    assert complete_again is True


def test_transposition_limit_raises_explicitly():
    rules = [StrictRule("s1", ["a", "b", "c"], "d")]
    with pytest.raises(ValueError):
        transposition_closure(rules, max_generated=1)


def test_strict_closure_counterexample():
    theory = ArgumentationTheory(
        KnowledgeBase(axioms={"a"}),
        [StrictRule("s1", ["a"], "b")],
    )
    a = next(x for x in theory.build_arguments() if x.conclusion == Literal("a"))
    report = theory.rationality_postulates({a}, semantics="preferred")
    assert report["postulates"]["strict_closure"] is False


def test_direct_consistency_consistent_and_inconsistent():
    consistent = ArgumentationTheory(
        KnowledgeBase(axioms={"p"}),
        [],
        contrariness=Contrariness([("p", "-p")]),
    )
    p = next(
        x for x in consistent.build_arguments() if x.conclusion == Literal("p")
    )
    assert consistent.rationality_postulates({p})["postulates"][
        "direct_consistency"
    ]

    inconsistent = ArgumentationTheory(
        KnowledgeBase(axioms={"p", "-p"}),
        [],
        contrariness=Contrariness([("p", "-p")]),
    )
    args = inconsistent.build_arguments()
    p = next(x for x in args if x.conclusion == Literal("p"))
    np = next(x for x in args if x.conclusion == Literal("-p"))
    assert not inconsistent.rationality_postulates({p, np})["postulates"][
        "direct_consistency"
    ]


def test_postulates_for_all_extensions():
    theory = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [
            # Deliberately not using DefeasibleRule here would be strict; use
            # a defeasible rule via the public constructor for realism.
        ],
    )
    # A trivially consistent theory: the single extension satisfies closure.
    report = theory.rationality_postulates_all("preferred")
    assert report["extension_count"] >= 1
    assert report["postulates_hold_for_all_extensions"]["subargument_closure"] is True
    assert theory.postulate_holds_for_all_extensions(
        "subargument_closure", "preferred"
    )
    with pytest.raises(ValueError):
        theory.postulate_holds_for_all_extensions("not_a_postulate")


def test_postulates_all_reports_no_extensions():
    from jiminy.aspic.language import DefeasibleRule

    theory = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["p"], "b"),
            DefeasibleRule("d3", ["p"], "c"),
        ],
        contrariness=Contrariness([("b", "a"), ("c", "b"), ("a", "c")]),
    )
    report = theory.rationality_postulates_all("stable")
    assert report["no_extensions"] is True
    assert report["reports"] == []
    assert report["all_hold_for_all_extensions"] is False
