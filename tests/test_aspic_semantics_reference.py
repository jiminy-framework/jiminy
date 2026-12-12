"""Differential tests: production Dung semantics vs an independent reference.

The reference evaluator in ``reference_semantics.py`` does not import the
production implementation.  Exhaustive comparison is performed for every
directed graph on up to three arguments (including self-loops); larger
frameworks are checked on deterministic random samples and named cases.
"""

from __future__ import annotations

import random

import pytest

from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.semantics import extensions as production_extensions
from jiminy.aspic.theory import ArgumentationTheory

from reference_semantics import (
    all_directed_graphs,
    reference_acceptance,
    reference_extensions,
)

SEMANTICS = [
    "conflict_free",
    "admissible",
    "complete",
    "grounded",
    "preferred",
    "stable",
    "naive",
]


class Node:
    __slots__ = ("id",)

    def __init__(self, identifier):
        self.id = identifier

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        return isinstance(other, Node) and self.id == other.id

    def __repr__(self):
        return f"N{self.id}"


class Edge:
    __slots__ = ("attacker", "target")

    def __init__(self, attacker, target):
        self.attacker = attacker
        self.target = target

    def __repr__(self):
        return f"E({self.attacker}->{self.target})"


def normalize(extensions):
    return sorted(tuple(sorted(node.id for node in ext)) for ext in extensions)


def production(nodes, edges, semantics):
    return production_extensions(
        semantics, nodes, [Edge(a, b) for (a, b) in edges], max_subsets=1_000_000
    )


def check_framework(nodes, edges):
    for semantics in SEMANTICS:
        expected = normalize(reference_extensions(semantics, nodes, edges))
        actual = normalize(production(nodes, edges, semantics))
        assert actual == expected, (
            f"semantics={semantics} nodes={nodes} edges={sorted(map(str, edges))}\n"
            f"expected={expected}\nactual={actual}"
        )


@pytest.mark.parametrize("size", [0, 1, 2, 3])
def test_exhaustive_small_frameworks(size):
    nodes = [Node(i) for i in range(size)]
    count = 0
    for edges in all_directed_graphs(nodes, include_self_loops=True):
        check_framework(nodes, edges)
        count += 1
    assert count == 2 ** (size * size)


def test_named_edge_cases():
    # Empty framework.
    check_framework([], set())

    # Self-attack.
    a = Node("a")
    check_framework([a], {(a, a)})

    # Symmetric attack (two-cycle).
    a, b = Node("a"), Node("b")
    check_framework([a, b], {(a, b), (b, a)})

    # Odd cycle (three-cycle): no stable extension.
    a, b, c = Node("a"), Node("b"), Node("c")
    odd = {(a, b), (b, c), (c, a)}
    check_framework([a, b, c], odd)
    assert reference_extensions("stable", [a, b, c], odd) == []
    assert reference_extensions("preferred", [a, b, c], odd) == [frozenset()]

    # Even cycle (four-cycle): two stable extensions.
    a, b, c, d = Node("a"), Node("b"), Node("c"), Node("d")
    even = {(a, b), (b, c), (c, d), (d, a)}
    check_framework([a, b, c, d], even)
    stable = reference_extensions("stable", [a, b, c, d], even)
    assert len(stable) == 2

    # Disconnected components.
    a, b, c, d = Node("a"), Node("b"), Node("c"), Node("d")
    disconnected = {(a, b), (c, d)}
    check_framework([a, b, c, d], disconnected)

    # Multiple preferred extensions: two mutual attacks.
    a, b = Node("a"), Node("b")
    preferred = reference_extensions("preferred", [a, b], {(a, b), (b, a)})
    assert len(preferred) == 2

    # Multiple stable extensions: two mutual attacks.
    stable = reference_extensions("stable", [a, b], {(a, b), (b, a)})
    assert len(stable) == 2


def test_random_frameworks_differential():
    rng = random.Random(20261211)
    for size in (4, 5):
        nodes = [Node(i) for i in range(size)]
        for _ in range(150):
            edges = {
                (a, b)
                for a in nodes
                for b in nodes
                if rng.random() < 0.35
            }
            check_framework(nodes, edges)


def test_acceptance_without_extensions_is_explicit():
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["p"], "b"),
        DefeasibleRule("d3", ["p"], "c"),
    ]
    # a attacks b, b attacks c, c attacks a.
    theory = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        rules,
        contrariness=Contrariness([("b", "a"), ("c", "b"), ("a", "c")]),
    )
    result = theory.acceptance("stable")
    assert result.no_extensions is True
    assert result.extensions == ()
    assert result.extensions_exist is False
    assert not result.is_skeptically_accepted("a")
    assert result.is_vacuously_skeptically_accepted("a")
    reference = reference_acceptance(
        "stable",
        [Node("a"), Node("b"), Node("c")],
        {(Node("a"), Node("b")), (Node("b"), Node("c")), (Node("c"), Node("a"))},
    )
    assert reference["no_extensions"] is True
    assert reference["skeptical"] == frozenset()


def test_theory_extensions_match_reference_on_named_frameworks():
    # Mutual attack between a and b.
    theory = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["p"], "b"),
        ],
        contrariness=Contrariness([("a", "b"), ("b", "a")]),
    )
    arguments = theory.build_arguments()
    by_conclusion = {str(a.conclusion): a for a in arguments}
    nodes = list(by_conclusion.values())
    edges = {
        (by_conclusion["a"], by_conclusion["b"]),
        (by_conclusion["b"], by_conclusion["a"]),
    }
    # p is unattacked, a and b attack each other.
    for semantics in SEMANTICS:
        expected = normalize(reference_extensions(semantics, nodes, edges))
        actual = normalize(theory.extensions(semantics))
        assert actual == expected
