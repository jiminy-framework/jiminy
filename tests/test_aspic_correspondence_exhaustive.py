"""Exhaustive bounded tests for the restricted JIMINY–ASPIC+ correspondence.

These tests enumerate small theories and compare JIMINY's obligation set with
ASPIC+ skeptical acceptance under ``preferred`` semantics.  They are *bounded
exhaustive checks*, not a general mathematical proof; the general correspondence
is known to fail (see ``test_general_correspondence_counterexample``).
"""

from __future__ import annotations

import itertools

from jiminy.aspic.integration import from_jiminy
from jiminy.engine import Jiminy
from jiminy.norms import Norm


def _make_engine(heads, authority_order, contrariness):
    norms = [
        Norm(["w1"], head, "r", f"S{index}", norm_id=f"n{index}")
        for index, head in enumerate(heads)
    ]
    base_priorities = {
        f"S{index}": len(heads) - authority_order.index(head)
        for index, head in enumerate(heads)
    }
    return Jiminy(
        norms,
        contrariness or {},
        {},
        context_desc={"w1": "obstacle"},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities=base_priorities,
        meta_priorities=[],
    )


def _corresponds(jim, heads):
    _, _, obligations = jim.compute_jiminy({"w1"})
    theory = from_jiminy(jim, {"w1"}, preference_mode="stakeholder")
    acceptance = theory.acceptance("preferred")
    skeptical = {
        head for head in heads if acceptance.is_skeptically_accepted(head)
    }
    return set(obligations), skeptical


def _symmetric_contrariness(heads, mask, pairs):
    contrariness = {head: set() for head in heads}
    for index, (a, b) in enumerate(pairs):
        if (mask >> index) & 1:
            contrariness[a].add(b)
            contrariness[b].add(a)
    return contrariness


def _authority_respecting_edges(order):
    """Directed attacks from a higher-authority head to a lower one."""
    return [
        (order[i], order[j])
        for i in range(len(order))
        for j in range(i + 1, len(order))
    ]


def test_restricted_symmetric_correspondence_three_and_four_heads():
    for size in (3, 4):
        heads = [f"d{i}" for i in range(size)]
        pairs = list(itertools.combinations(heads, 2))
        for order in itertools.permutations(heads):
            for mask in range(1 << len(pairs)):
                contrariness = _symmetric_contrariness(heads, mask, pairs)
                jim = _make_engine(heads, list(order), contrariness)
                obligations, skeptical = _corresponds(jim, heads)
                assert obligations == skeptical, (
                    size,
                    order,
                    mask,
                    obligations,
                    skeptical,
                )


def test_authority_respecting_asymmetric_correspondence_three_and_four_heads():
    for size in (3, 4):
        heads = [f"d{i}" for i in range(size)]
        for order in itertools.permutations(heads):
            edges = _authority_respecting_edges(order)
            for mask in range(1 << len(edges)):
                contrariness = {head: set() for head in heads}
                for index, (attacker, attacked) in enumerate(edges):
                    if (mask >> index) & 1:
                        contrariness[attacker].add(attacked)
                jim = _make_engine(heads, list(order), contrariness)
                obligations, skeptical = _corresponds(jim, heads)
                assert obligations == skeptical, (
                    size,
                    order,
                    mask,
                    obligations,
                    skeptical,
                )


def test_general_correspondence_counterexample():
    # d0 > d1 > d2; a one-way contrary from d1 to d0 (lower attacks higher).
    heads = ["d0", "d1", "d2"]
    order = ["d0", "d1", "d2"]
    contrariness = {head: set() for head in heads}
    contrariness["d1"].add("d0")
    jim = _make_engine(heads, order, contrariness)
    obligations, skeptical = _corresponds(jim, heads)
    assert obligations == {"d0", "d1", "d2"}
    assert skeptical == {"d1", "d2"}
    assert obligations != skeptical
