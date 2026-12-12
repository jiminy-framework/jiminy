## @file semantics.py
## @brief Dung-style semantics over ASPIC+ defeats.

"""Dung-style semantics over the defeat relation of an ASPIC+ theory."""

from __future__ import annotations

from itertools import combinations
from typing import FrozenSet, Iterable, List, Sequence, Set, Tuple

from .arguments import Argument
from .attacks import Defeat


class SemanticsLimit(RuntimeError):
    """Raised when subset enumeration exceeds an explicit limit."""


def _defeat_pairs(defeats: Iterable[Defeat]) -> Set[Tuple[Argument, Argument]]:
    return {(d.attacker, d.target) for d in defeats}


def conflict_free(S: Iterable[Argument], defeats: Iterable[Defeat]) -> bool:
    pairs = _defeat_pairs(defeats)
    members = set(S)
    return not any((a, b) in pairs for a in members for b in members)


def defends(S: Iterable[Argument], A: Argument, defeats: Iterable[Defeat]) -> bool:
    pairs = _defeat_pairs(defeats)
    members = set(S)
    attackers = {d.attacker for d in defeats if d.target == A}
    return all(any((c, b) in pairs for c in members) for b in attackers)


def admissible(
    S: Iterable[Argument], arguments: Sequence[Argument], defeats: Iterable[Defeat]
) -> bool:
    members = set(S)
    return conflict_free(members, defeats) and all(
        defends(members, a, defeats) for a in members
    )


def _powerset(items: Sequence[Argument], max_subsets: int) -> Iterable[FrozenSet[Argument]]:
    n = len(items)
    if 2**n > max_subsets:
        raise SemanticsLimit(
            f"semantics enumeration requires {2**n} subsets, exceeding max_subsets={max_subsets}; "
            "no complete result is available"
        )
    for r in range(n + 1):
        for combo in combinations(items, r):
            yield frozenset(combo)


def _sort_extensions(exts: Iterable[FrozenSet[Argument]]) -> List[FrozenSet[Argument]]:
    return sorted(
        set(exts),
        key=lambda e: tuple(sorted(a.id for a in e)),
    )


def all_conflict_free_sets(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    """Return every conflict-free set (including the empty set)."""
    return _sort_extensions(
        S for S in _powerset(arguments, max_subsets) if conflict_free(S, defeats)
    )


def maximal_conflict_free_sets(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    conflict_free_sets = all_conflict_free_sets(arguments, defeats, max_subsets)
    maximal = [
        S for S in conflict_free_sets if not any(S < T for T in conflict_free_sets)
    ]
    return _sort_extensions(maximal)


def admissible_sets(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    sets = [
        S
        for S in _powerset(arguments, max_subsets)
        if admissible(S, arguments, defeats)
    ]
    return _sort_extensions(sets)


def complete_extensions(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    admissible_sets_list = admissible_sets(arguments, defeats, max_subsets)
    complete = []
    for S in admissible_sets_list:
        defended = {
            a for a in arguments if defends(S, a, defeats)
        }
        if defended <= set(S):
            complete.append(S)
    return _sort_extensions(complete)


def grounded_extension(
    arguments: Sequence[Argument], defeats: Iterable[Defeat]
) -> FrozenSet[Argument]:
    S: Set[Argument] = set()
    changed = True
    while changed:
        changed = False
        for a in arguments:
            if a not in S and defends(S, a, defeats):
                S.add(a)
                changed = True
    return frozenset(S)


def preferred_extensions(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    admissible_sets_list = admissible_sets(arguments, defeats, max_subsets)
    preferred = [
        S
        for S in admissible_sets_list
        if not any(S < T for T in admissible_sets_list)
    ]
    return _sort_extensions(preferred)


def stable_extensions(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    pairs = _defeat_pairs(defeats)
    stable = []
    for S in _powerset(arguments, max_subsets):
        if not conflict_free(S, defeats):
            continue
        outside = [a for a in arguments if a not in S]
        if all(any((s, a) in pairs for s in S) for a in outside):
            stable.append(S)
    return _sort_extensions(stable)


def naive_extensions(
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    return maximal_conflict_free_sets(arguments, defeats, max_subsets)


def extensions(
    semantics: str,
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    if semantics == "conflict_free":
        # "conflict_free" is the property, not an extension semantics.  Return
        # all conflict-free sets; naive_extensions() returns the maximal ones.
        return all_conflict_free_sets(arguments, defeats, max_subsets)
    if semantics == "admissible":
        return admissible_sets(arguments, defeats, max_subsets)
    if semantics == "complete":
        return complete_extensions(arguments, defeats, max_subsets)
    if semantics == "grounded":
        return [grounded_extension(arguments, defeats)]
    if semantics == "preferred":
        return preferred_extensions(arguments, defeats, max_subsets)
    if semantics == "stable":
        return stable_extensions(arguments, defeats, max_subsets)
    if semantics == "naive":
        return naive_extensions(arguments, defeats, max_subsets)
    raise ValueError(
        "semantics must be one of conflict_free, admissible, complete, grounded, "
        "preferred, stable, naive"
    )
