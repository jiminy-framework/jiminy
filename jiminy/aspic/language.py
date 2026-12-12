## @file language.py
## @brief ASPIC+ literals, rules, knowledge base and contrariness.

"""ASPIC+ language, rules and knowledge base.

The implementation uses ground literals encoded as strings. Classical negation
is represented by a single leading ``-`` (``¬`` is accepted as input and
normalised). Rule names live in the same string namespace as literals, so a
theory must not use a rule name as an object literal.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, Mapping, Set, Tuple
import re


_RULE_NAME_RE = re.compile(r"^[A-Za-z0-9_:\-]+$")


class Literal(str):
    """A propositional literal with classical negation.

    ``Literal("a")`` and ``Literal("-a")`` are contraries in the usual
    symmetric-negation reading; the contrariness relation itself is supplied by
    the theory, so this class only provides the syntactic complement.
    """

    __slots__ = ()

    def __new__(cls, value: str) -> "Literal":
        if not isinstance(value, str):
            raise TypeError("literal must be a string")
        value = value.strip()
        if value.startswith("¬"):
            value = "-" + value[1:].strip()
        if not value or value == "-":
            raise ValueError("literal must be non-empty and not just a negation")
        if value.startswith("--"):
            raise ValueError("negation must be a single leading '-'")
        return str.__new__(cls, value)

    @property
    def negated(self) -> "Literal":
        if self.startswith("-"):
            return Literal(self[1:])
        return Literal("-" + self)

    @property
    def atom(self) -> str:
        return self[1:] if self.startswith("-") else str(self)

    @property
    def is_negated(self) -> bool:
        return self.startswith("-")

    def __repr__(self) -> str:
        return f"Literal({str(self)!r})"


@dataclass(frozen=True, order=True)
class Rule:
    """A strict (``->``) or defeasible (``=>``) inference rule."""

    name: str
    antecedents: Tuple[Literal, ...]
    consequent: Literal
    kind: str = "defeasible"
    description: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not _RULE_NAME_RE.fullmatch(self.name):
            raise ValueError(
                "rule name must be a non-empty string of letters, digits, '_', ':' or '-'"
            )
        if self.kind not in ("strict", "defeasible"):
            raise ValueError("rule kind must be 'strict' or 'defeasible'")
        antecedents = tuple(sorted({Literal(a) for a in self.antecedents}))
        object.__setattr__(self, "antecedents", antecedents)
        object.__setattr__(self, "consequent", Literal(self.consequent))
        object.__setattr__(self, "description", str(self.description or ""))

    @property
    def is_strict(self) -> bool:
        return self.kind == "strict"

    @property
    def is_defeasible(self) -> bool:
        return self.kind == "defeasible"

    def __str__(self) -> str:
        arrow = "->" if self.is_strict else "=>"
        body = ", ".join(str(a) for a in self.antecedents)
        return f"{self.name}: {body} {arrow} {self.consequent}"


def StrictRule(
    name: str,
    antecedents: Iterable[str],
    consequent: str,
    description: str = "",
) -> Rule:
    return Rule(name, tuple(antecedents), consequent, "strict", description)


def DefeasibleRule(
    name: str,
    antecedents: Iterable[str],
    consequent: str,
    description: str = "",
) -> Rule:
    return Rule(name, tuple(antecedents), consequent, "defeasible", description)


@dataclass(frozen=True)
class KnowledgeBase:
    """ASPIC+ knowledge base split into axioms and ordinary premises."""

    axioms: FrozenSet[Literal] = field(default_factory=frozenset)
    premises: FrozenSet[Literal] = field(default_factory=frozenset)
    premise_descriptions: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        axioms = frozenset(Literal(a) for a in self.axioms)
        premises = frozenset(Literal(p) for p in self.premises)
        overlap = axioms & premises
        if overlap:
            raise ValueError(
                "axioms and ordinary premises must be disjoint: "
                + ", ".join(sorted(str(x) for x in overlap))
            )
        object.__setattr__(self, "axioms", axioms)
        object.__setattr__(self, "premises", premises)
        object.__setattr__(
            self,
            "premise_descriptions",
            {str(k): str(v) for k, v in dict(self.premise_descriptions).items()},
        )

    def all(self) -> FrozenSet[Literal]:
        return self.axioms | self.premises

    def is_axiom(self, literal: str) -> bool:
        return Literal(literal) in self.axioms

    def is_premise(self, literal: str) -> bool:
        return Literal(literal) in self.premises

    def description_of(self, literal: str) -> str:
        return self.premise_descriptions.get(str(literal), "")


class Contrariness:
    """ASPIC+ contrariness function ``\\overline{}``.

    ``pairs`` contains ``(source, target)`` meaning ``target`` is a contrary of
    ``source``, i.e. ``target in \\overline{source}``.  This is the direction used
    by Modgil & Prakken (2014): an argument ``A`` undermines/rebuts/undercuts on
    element ``phi`` when ``Conc(A) in \\overline{phi}``.

    Classical negation is built in.  For every literal ``phi``, ``-phi`` is a
    contradictory of ``phi`` and vice versa, so both directions are always
    available.  This mirrors Definition 2 of Modgil & Prakken (2013/2014):
    every literal has at least one contradictory, and contradictories are
    symmetric contraries.  Set ``include_contradictories=False`` for a purely
    explicit relation (useful for low-level experiments).

    Asymmetric contrariness is supported: a pair ``(phi, alpha)`` with no
    reverse pair is a one-way contrary and yields a preference-independent
    attack (Definition 9 of Modgil & Prakken).  Symmetric explicit pairs are
    contradictories and yield preference-dependent attacks.
    """

    def __init__(
        self,
        pairs: Iterable[Tuple[str, str]] = (),
        include_contradictories: bool = True,
    ) -> None:
        self._pairs = frozenset((str(a), str(b)) for a, b in pairs)
        self._include_contradictories = bool(include_contradictories)
        self._map: Dict[str, Set[str]] | None = None

    @classmethod
    def from_mapping(
        cls,
        mapping: Mapping[str, Iterable[str]],
        include_contradictories: bool = True,
    ) -> "Contrariness":
        """Build from ``source -> contraries of source`` (ASPIC+ direction)."""
        pairs = []
        for source, targets in mapping.items():
            for target in targets:
                pairs.append((source, target))
        return cls(pairs, include_contradictories=include_contradictories)

    @classmethod
    def from_attack_mapping(
        cls,
        mapping: Mapping[str, Iterable[str]],
        include_contradictories: bool = True,
    ) -> "Contrariness":
        """Build from ``attacker -> attacked`` (JIMINY direction).

        If ``source`` attacks ``target`` then ``source in \\overline{target}``,
        so the stored pair is ``(target, source)``.
        """
        pairs = []
        for source, targets in mapping.items():
            for target in targets:
                pairs.append((str(target), str(source)))
        return cls(pairs, include_contradictories=include_contradictories)

    @property
    def pairs(self) -> FrozenSet[Tuple[str, str]]:
        """Explicit pairs only (derived contradictories are not stored)."""
        return self._pairs

    @property
    def include_contradictories(self) -> bool:
        return self._include_contradictories

    def _build(self) -> None:
        result: Dict[str, Set[str]] = {}
        for source, target in self._pairs:
            result.setdefault(source, set()).add(target)
        self._map = result

    def _negated(self, value: str) -> str:
        try:
            return str(Literal(value).negated)
        except (TypeError, ValueError):
            return ""

    def explicit_of(self, value: str) -> FrozenSet[str]:
        """Explicit contraries of ``value`` (no derived contradictories)."""
        if self._map is None:
            self._build()
        assert self._map is not None
        return frozenset(self._map.get(str(value), set()))

    def of(self, value: str) -> FrozenSet[str]:
        """Contraries of ``value``, including its classical negation."""
        result = set(self.explicit_of(value))
        if self._include_contradictories:
            negated = self._negated(str(value))
            if negated:
                result.add(negated)
        return frozenset(result)

    def is_contrary(self, source: str, target: str) -> bool:
        """True iff ``target in \\overline{source}``."""
        return str(target) in self.of(source)

    def is_contradictory(self, source: str, target: str) -> bool:
        """True iff ``source`` and ``target`` are contradictories.

        This is the case exactly when each is a contrary of the other, i.e.
        ``target in \\overline{source}`` and ``source in \\overline{target}``.
        """
        return self.is_contrary(source, target) and self.is_contrary(target, source)

    def add(self, source: str, target: str, symmetric: bool = False) -> None:
        pairs = set(self._pairs)
        pairs.add((str(source), str(target)))
        if symmetric:
            pairs.add((str(target), str(source)))
        self._pairs = frozenset(pairs)
        self._map = None

    def __repr__(self) -> str:
        return (
            f"Contrariness({sorted(self._pairs)!r}, "
            f"include_contradictories={self._include_contradictories})"
        )
