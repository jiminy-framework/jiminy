"""Tests for the isolated first-order ASPIC+ layer."""

from __future__ import annotations

import pytest

from jiminy.aspic.first_order import (
    Atom,
    Constant,
    FirstOrderError,
    FirstOrderLimit,
    FirstOrderRule,
    Function,
    Variable,
    safe_ground,
    to_literal,
    unify_atoms,
    unify_terms,
)


def a(name="a"):
    return Constant(name)


def x(name="X"):
    return Variable(name)


def test_terms_and_groundness():
    assert a("a").is_ground() is True
    assert x("X").is_ground() is False
    assert Function("f", (a("a"),)).is_ground() is True
    assert Function("f", (x("X"),)).is_ground() is False
    assert Atom("p", (a("a"),)).is_ground() is True
    assert Atom("p", (x("X"),)).is_ground() is False


def test_unify_variable_with_constant():
    substitution = unify_terms(x("X"), a("a"))
    assert substitution == {"X": a("a")}


def test_unify_nested_function_terms():
    left = Function("f", (x("X"),))
    right = Function("f", (a("a"),))
    assert unify_terms(left, right) == {"X": a("a")}


def test_unify_atoms_with_shared_variables():
    left = Atom("p", (x("X"), x("Y")))
    right = Atom("p", (a("a"), a("b")))
    assert unify_atoms(left, right) == {"X": a("a"), "Y": a("b")}


def test_unify_rejects_mismatched_constants():
    assert unify_terms(a("a"), a("b")) is None


def test_unify_rejects_mismatched_function_symbols():
    assert unify_terms(Function("f", (a("a"),)), Function("g", (a("a"),))) is None


def test_unify_rejects_mismatched_predicates():
    assert unify_atoms(Atom("p", (a("a"),)), Atom("q", (a("a"),))) is None


def test_occurs_check_rejects_cyclic_unification():
    assert unify_terms(x("X"), Function("f", (x("X"),))) is None


def test_safe_grounding_produces_ground_rules():
    facts = [Atom("p", (a("a"),)), Atom("p", (a("b"),))]
    rules = [FirstOrderRule("r1", [Atom("p", (x("X"),))], Atom("q", (x("X"),)))]
    grounded = safe_ground(rules, facts)
    assert {(r.consequent.predicate, r.consequent.terms) for r in grounded} == {
        ("q", (a("a"),)),
        ("q", (a("b"),)),
    }
    assert all(rule.consequent.is_ground() for rule in grounded)


def test_safe_grounding_joins_two_antecedents():
    facts = [
        Atom("p", (a("a"),)),
        Atom("p", (a("b"),)),
        Atom("r", (a("a"),)),
    ]
    rules = [
        FirstOrderRule(
            "r1",
            [Atom("p", (x("X"),)), Atom("r", (x("X"),))],
            Atom("q", (x("X"),)),
        )
    ]
    grounded = safe_ground(rules, facts)
    assert [rule.consequent.terms for rule in grounded] == [(a("a"),)]


def test_unsafe_rule_is_rejected():
    # Y occurs only in the consequent, so the rule cannot be safely grounded.
    rules = [
        FirstOrderRule("r1", [Atom("p", (x("X"),))], Atom("q", (x("Y"),)))
    ]
    with pytest.raises(FirstOrderError):
        safe_ground(rules, [Atom("p", (a("a"),))])


def test_non_ground_facts_are_rejected():
    rules = [FirstOrderRule("r1", [Atom("p", (x("X"),))], Atom("q", (x("X"),)))]
    with pytest.raises(FirstOrderError):
        safe_ground(rules, [Atom("p", (x("X"),))])


def test_grounding_limit_is_explicit():
    facts = [Atom("p", (a("a"),)), Atom("p", (a("b"),))]
    rules = [FirstOrderRule("r1", [Atom("p", (x("X"),))], Atom("q", (x("X"),)))]
    with pytest.raises(FirstOrderLimit):
        safe_ground(rules, facts, max_groundings=1)


def test_ground_atom_converts_to_propositional_literal():
    literal = to_literal(Atom("p", (a("a"),)))
    assert str(literal) == "p(a)"
    with pytest.raises(FirstOrderError):
        to_literal(Atom("p", (x("X"),)))
