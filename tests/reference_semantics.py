"""Independent reference evaluator for small abstract argumentation frameworks.

This module deliberately does not import ``jiminy.aspic.semantics``.  It works
on plain hashable nodes and a set of directed edges ``(attacker, target)`` and
implements each Dung semantics directly from its definition.  It is used to
differentially test the production semantics implementation.
"""

from __future__ import annotations

from itertools import combinations
from typing import Dict, FrozenSet, Iterable, List, Set, Tuple


Node = object
Edge = Tuple[Node, Node]
Framework = Tuple[List[Node], Set[Edge]]


def _subsets(nodes: List[Node]) -> Iterable[FrozenSet[Node]]:
    for size in range(len(nodes) + 1):
        for combo in combinations(nodes, size):
            yield frozenset(combo)


def _conflict_free(S: FrozenSet[Node], edges: Set[Edge]) -> bool:
    return not any((a, b) in edges for a in S for b in S)


def _attacked_by(S: FrozenSet[Node], target: Node, edges: Set[Edge]) -> bool:
    return any((member, target) in edges for member in S)


def _defended(S: FrozenSet[Node], target: Node, edges: Set[Edge]) -> bool:
    attackers = [source for (source, victim) in edges if victim == target]
    return all(
        any((member, attacker) in edges for member in S) for attacker in attackers
    )


def _admissible(S: FrozenSet[Node], edges: Set[Edge]) -> bool:
    return _conflict_free(S, edges) and all(_defended(S, a, edges) for a in S)


def _all_admissible(nodes: List[Node], edges: Set[Edge]) -> List[FrozenSet[Node]]:
    return [S for S in _subsets(nodes) if _admissible(S, edges)]


def _all_complete(nodes: List[Node], edges: Set[Edge]) -> List[FrozenSet[Node]]:
    complete = []
    for S in _all_admissible(nodes, edges):
        defended = frozenset(a for a in nodes if _defended(S, a, edges))
        if defended <= S:
            complete.append(S)
    return complete


def _maximal(sets: List[FrozenSet[Node]]) -> List[FrozenSet[Node]]:
    return [S for S in sets if not any(S < T for T in sets)]


def reference_extensions(
    semantics: str, nodes: List[Node], edges: Set[Edge]
) -> List[FrozenSet[Node]]:
    """Return the extensions of ``(nodes, edges)`` under ``semantics``.

    The implementations below are direct transcriptions of the Dung
    definitions and share no code with the production evaluator.
    """
    nodes = list(nodes)
    if semantics == "conflict_free":
        return [S for S in _subsets(nodes) if _conflict_free(S, edges)]
    if semantics == "naive":
        return _maximal(
            [S for S in _subsets(nodes) if _conflict_free(S, edges)]
        )
    if semantics == "admissible":
        return _all_admissible(nodes, edges)
    if semantics == "complete":
        return _all_complete(nodes, edges)
    if semantics == "grounded":
        complete = _all_complete(nodes, edges)
        if not complete:
            return [frozenset()]
        grounded = frozenset.intersection(*complete)
        return [grounded]
    if semantics == "preferred":
        return _maximal(_all_admissible(nodes, edges))
    if semantics == "stable":
        result = []
        for S in _subsets(nodes):
            if not _conflict_free(S, edges):
                continue
            if all(_attacked_by(S, a, edges) for a in nodes if a not in S):
                result.append(S)
        return result
    raise ValueError(f"unknown semantics {semantics!r}")


def reference_acceptance(
    semantics: str, nodes: List[Node], edges: Set[Edge]
) -> Dict[str, object]:
    exts = reference_extensions(semantics, nodes, edges)
    if exts:
        skeptical = frozenset.intersection(*exts)
        credulous = frozenset.union(*exts)
    else:
        skeptical = frozenset()
        credulous = frozenset()
    return {
        "extensions": exts,
        "skeptical": skeptical,
        "credulous": credulous,
        "no_extensions": not exts,
    }


def all_directed_graphs(nodes: List[Node], include_self_loops: bool = True) -> Iterable[Set[Edge]]:
    """Yield every directed graph on ``nodes`` (2^(n*n) or 2^(n*(n-1)))."""
    ordered = list(nodes)
    possible = []
    for a in ordered:
        for b in ordered:
            if a == b and not include_self_loops:
                continue
            possible.append((a, b))
    for mask in range(2 ** len(possible)):
        yield {
            edge
            for index, edge in enumerate(possible)
            if (mask >> index) & 1
        }
