## @file preferences.py
## @brief Partial preferences and ASPIC+ argument orderings.

"""Partial preference orders and ASPIC+ argument orderings."""

from __future__ import annotations

from typing import FrozenSet, Iterable, Set, Tuple


def _transitive_closure(pairs: Iterable[Tuple[str, str]]) -> FrozenSet[Tuple[str, str]]:
    closure: Set[Tuple[str, str]] = {(str(a), str(b)) for a, b in pairs}
    while True:
        extra = {(a, d) for a, b in closure for c, d in closure if b == c}
        if extra <= closure:
            return frozenset(closure)
        closure |= extra


class PreferenceRelation:
    """A strict partial order ``stronger > weaker``.

    The relation is transitively closed. Cycles are rejected because a strict
    preference order must be irreflexive.
    """

    def __init__(self, pairs: Iterable[Tuple[str, str]] = ()) -> None:
        self._pairs = frozenset((str(a), str(b)) for a, b in pairs)
        self._closure = _transitive_closure(self._pairs)
        if any(a == b for a, b in self._closure):
            raise ValueError("preference relation contains a cycle")

    @property
    def pairs(self) -> FrozenSet[Tuple[str, str]]:
        return self._pairs

    @property
    def closure(self) -> FrozenSet[Tuple[str, str]]:
        return self._closure

    def prefers(self, stronger: str, weaker: str) -> bool:
        return (str(stronger), str(weaker)) in self._closure

    def __repr__(self) -> str:
        return f"PreferenceRelation({sorted(self._pairs)!r})"


def set_less(
    left: Iterable[str],
    right: Iterable[str],
    relation: PreferenceRelation,
    comparison: str = "elitist",
) -> bool:
    """Return True when set ``left`` is strictly weaker than set ``right``.

    Implements Definition 19 of Modgil & Prakken (2013/2014):

    1. If ``left`` is empty, ``left`` is not strictly weaker.
    2. If ``right`` is empty and ``left`` is not, ``left`` is strictly weaker.
    3. Elitist: there is an element of ``left`` strictly weaker than every
       element of ``right``.
    4. Democratic: every element of ``left`` is strictly weaker than some
       element of ``right``.
    """
    left_set = {str(x) for x in left}
    right_set = {str(x) for x in right}
    if not left_set:
        return False
    if not right_set:
        return True
    if comparison == "elitist":
        # exists l in left such that for all r in right, l < r
        return any(
            all(relation.prefers(r, l) for r in right_set) for l in left_set
        )
    if comparison == "democratic":
        # for all l in left, exists r in right such that l < r
        return all(
            any(relation.prefers(r, l) for r in right_set) for l in left_set
        )
    raise ValueError("comparison must be 'elitist' or 'democratic'")


def is_weaker(
    left,
    right,
    rule_preferences: PreferenceRelation,
    premise_preferences: PreferenceRelation,
    ordering: str = "last_link",
    comparison: str = "elitist",
) -> bool:
    """Return True if argument ``left`` is strictly weaker than ``right``."""
    if ordering not in ("last_link", "weakest_link"):
        raise ValueError("ordering must be 'last_link' or 'weakest_link'")

    if ordering == "last_link":
        left_ldr = left.last_defeasible_rules
        right_ldr = right.last_defeasible_rules
        if left_ldr or right_ldr:
            return set_less(left_ldr, right_ldr, rule_preferences, comparison)
        return set_less(
            left.ordinary_premises,
            right.ordinary_premises,
            premise_preferences,
            comparison,
        )

    if left.is_strict and right.is_strict:
        return set_less(
            left.ordinary_premises,
            right.ordinary_premises,
            premise_preferences,
            comparison,
        )
    if left.is_firm and right.is_firm:
        return set_less(
            left.defeasible_rules,
            right.defeasible_rules,
            rule_preferences,
            comparison,
        )
    return set_less(
        left.ordinary_premises,
        right.ordinary_premises,
        premise_preferences,
        comparison,
    ) and set_less(
        left.defeasible_rules,
        right.defeasible_rules,
        rule_preferences,
        comparison,
    )
