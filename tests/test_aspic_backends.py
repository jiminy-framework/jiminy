"""Differential tests for the pluggable semantics backends."""

from __future__ import annotations

import random

import pytest

from jiminy.aspic.backends import (
    BackendLimit,
    BackendUnavailable,
    NativeBackend,
    ReferenceBackend,
    compute_extensions,
    get_backend,
)
from jiminy.aspic.semantics import SemanticsLimit

from reference_semantics import all_directed_graphs, reference_extensions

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


def normalize(extensions):
    return sorted(tuple(sorted(node.id for node in ext)) for ext in extensions)


def check(nodes, edges):
    defeats = [Edge(a, b) for (a, b) in edges]
    reference = ReferenceBackend()
    native = NativeBackend()
    for semantics in SEMANTICS:
        expected = normalize(reference_extensions(semantics, nodes, edges))
        ref = normalize(reference.extensions(semantics, nodes, defeats))
        nat = normalize(native.extensions(semantics, nodes, defeats))
        assert ref == expected
        assert nat == expected, (
            f"native mismatch semantics={semantics} nodes={nodes} "
            f"edges={sorted(map(str, edges))}: expected={expected} actual={nat}"
        )


@pytest.mark.parametrize("size", [0, 1, 2, 3])
def test_native_matches_reference_exhaustively(size):
    nodes = [Node(i) for i in range(size)]
    for edges in all_directed_graphs(nodes, include_self_loops=True):
        check(nodes, edges)


def test_native_matches_reference_on_random_frameworks():
    rng = random.Random(20261212)
    for size in (4, 5, 6):
        nodes = [Node(i) for i in range(size)]
        for _ in range(80):
            edges = {
                (a, b)
                for a in nodes
                for b in nodes
                if rng.random() < 0.3
            }
            check(nodes, edges)


def test_get_backend_and_compute_extensions():
    nodes = [Node(0), Node(1)]
    defeats = [Edge(nodes[0], nodes[1])]
    assert get_backend("reference").name == "reference"
    assert get_backend("native").name == "native"
    result = compute_extensions("native", "preferred", nodes, defeats)
    assert normalize(result) == normalize(reference_extensions("preferred", nodes, {(nodes[0], nodes[1])}))
    with pytest.raises(ValueError):
        get_backend("not-a-backend")


def test_sat_backend_reports_absence_explicitly():
    try:
        backend = get_backend("sat")
    except BackendUnavailable as exc:
        assert "python-sat" in str(exc) or "pysat" in str(exc)
        return
    # If a solver is installed, it must agree with the native backend.
    nodes = [Node(0), Node(1), Node(2)]
    edges = {(nodes[0], nodes[1]), (nodes[1], nodes[2]), (nodes[2], nodes[0])}
    defeats = [Edge(a, b) for (a, b) in edges]
    sat = normalize(backend.extensions("stable", nodes, defeats))
    native = normalize(NativeBackend().extensions("stable", nodes, defeats))
    assert sat == native


def test_sat_backend_matches_reference_on_random_frameworks():
    try:
        backend = get_backend("sat")
    except BackendUnavailable:
        pytest.skip("optional python-sat solver is not installed")
    rng = random.Random(20261213)
    for size in (2, 3, 4, 5):
        nodes = [Node(i) for i in range(size)]
        for _ in range(40):
            edges = {
                (a, b)
                for a in nodes
                for b in nodes
                if rng.random() < 0.35
            }
            defeats = [Edge(a, b) for (a, b) in edges]
            expected = normalize(reference_extensions("stable", nodes, edges))
            sat = normalize(backend.extensions("stable", nodes, defeats))
            assert sat == expected, (
                f"sat mismatch nodes={size} "
                f"edges={sorted((a.id, b.id) for a, b in edges)}: "
                f"expected={expected} actual={sat}"
            )


def test_theory_backend_agreement():
    from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
    from jiminy.aspic.theory import ArgumentationTheory

    theory = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["p"], "b"),
            DefeasibleRule("d3", ["p"], "c"),
        ],
        contrariness=Contrariness([("b", "a"), ("c", "b"), ("a", "c")]),
    )
    for semantics in SEMANTICS:
        ref = theory.extensions(semantics, backend="reference")
        nat = theory.extensions(semantics, backend="native")
        assert normalize(ref) == normalize(nat)


def test_native_limit_is_explicit():
    nodes = [Node(i) for i in range(4)]
    defeats = []
    with pytest.raises(BackendLimit):
        NativeBackend().extensions(
            "conflict_free", nodes, defeats, max_subsets=2
        )


def test_reference_limit_is_explicit():
    nodes = [Node(i) for i in range(4)]
    defeats = []
    with pytest.raises(SemanticsLimit):
        ReferenceBackend().extensions(
            "conflict_free", nodes, defeats, max_subsets=2
        )
