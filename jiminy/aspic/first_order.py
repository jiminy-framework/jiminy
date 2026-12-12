## @file first_order.py
## @brief Isolated first-order terms, unification and safe grounding.

"""Optional first-order layer for ASPIC+.

This module is deliberately isolated from the ground propositional core
(:mod:`jiminy.aspic.language`).  It provides:

- first-order terms: constants, variables and function applications;
- atoms over those terms;
- first-order rules;
- syntactic unification (with an occurs check);
- safe grounding of rules against a finite set of ground facts, with explicit
  limits.

The supported fragment is finite and function-symbol based.  Grounding matches
antecedents against the given facts; it never invents new terms.  It is not a
theorem prover and does not implement resolution, sorts, equality or
negation-as-failure.  Unsafe rules (a consequent variable that does not occur in
the antecedents) are rejected.  Limits raise :class:`FirstOrderLimit` instead of
returning a partial result.

The ground core is unchanged: the only bridge is :func:`to_literal`, which
converts a ground atom to a propositional ``Literal``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Set, Tuple

from .language import Literal


class FirstOrderError(ValueError):
    """Raised for invalid terms, atoms, rules or grounding results."""


class FirstOrderLimit(RuntimeError):
    """Raised when safe grounding exceeds an explicit limit."""


class Term:
    """Base class for first-order terms."""

    def is_ground(self) -> bool:
        raise NotImplementedError


@dataclass(frozen=True)
class Constant(Term):
    """A constant symbol."""

    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise FirstOrderError("constant name must be a non-empty string")

    def is_ground(self) -> bool:
        return True


@dataclass(frozen=True)
class Variable(Term):
    """A variable symbol."""

    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise FirstOrderError("variable name must be a non-empty string")

    def is_ground(self) -> bool:
        return False


@dataclass(frozen=True)
class Function(Term):
    """A function application ``symbol(args...)``."""

    symbol: str
    args: Tuple[Term, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.symbol, str) or not self.symbol:
            raise FirstOrderError("function symbol must be a non-empty string")
        object.__setattr__(self, "args", tuple(self.args))
        if not all(isinstance(arg, Term) for arg in self.args):
            raise FirstOrderError("function arguments must be terms")

    def is_ground(self) -> bool:
        return all(arg.is_ground() for arg in self.args)


@dataclass(frozen=True)
class Atom:
    """A predicate applied to a tuple of terms."""

    predicate: str
    terms: Tuple[Term, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.predicate, str) or not self.predicate:
            raise FirstOrderError("predicate must be a non-empty string")
        object.__setattr__(self, "terms", tuple(self.terms))
        if not all(isinstance(term, Term) for term in self.terms):
            raise FirstOrderError("atom arguments must be terms")

    def is_ground(self) -> bool:
        return all(term.is_ground() for term in self.terms)

    def __str__(self) -> str:
        if not self.terms:
            return self.predicate
        return f"{self.predicate}({','.join(_term_str(t) for t in self.terms)})"


@dataclass(frozen=True)
class FirstOrderRule:
    """A first-order rule with antecedents and a consequent atom."""

    name: str
    antecedents: Tuple[Atom, ...] = ()
    consequent: Atom = field(default_factory=lambda: Atom("true"))
    strict: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise FirstOrderError("rule name must be a non-empty string")
        object.__setattr__(self, "antecedents", tuple(self.antecedents))
        if not all(isinstance(a, Atom) for a in self.antecedents):
            raise FirstOrderError("rule antecedents must be atoms")
        if not isinstance(self.consequent, Atom):
            raise FirstOrderError("rule consequent must be an atom")


@dataclass(frozen=True)
class GroundRule:
    """A fully ground rule produced by :func:`safe_ground`."""

    name: str
    antecedents: Tuple[Atom, ...]
    consequent: Atom
    strict: bool = False


def _term_str(term: Term) -> str:
    if isinstance(term, Constant):
        return term.name
    if isinstance(term, Variable):
        return term.name
    if isinstance(term, Function):
        return f"{term.symbol}({','.join(_term_str(a) for a in term.args)})"
    return str(term)


def _resolve(term: Term, substitution: Mapping[str, Term]) -> Term:
    if isinstance(term, Variable):
        if term.name in substitution:
            return _resolve(substitution[term.name], substitution)
        return term
    if isinstance(term, Function):
        return Function(
            term.symbol,
            tuple(_resolve(arg, substitution) for arg in term.args),
        )
    return term


def _occurs(
    variable: Variable, term: Term, substitution: Mapping[str, Term]
) -> bool:
    term = _resolve(term, substitution)
    if isinstance(term, Variable):
        return term.name == variable.name
    if isinstance(term, Function):
        return any(_occurs(variable, arg, substitution) for arg in term.args)
    return False


def unify_terms(
    left: Term,
    right: Term,
    substitution: Optional[Mapping[str, Term]] = None,
) -> Optional[Dict[str, Term]]:
    """Return a most-general substitution unifying ``left`` and ``right``.

    Returns ``None`` when the terms do not unify.  The occurs check rejects
    cyclic substitutions such as ``X = f(X)``.
    """
    substitution = dict(substitution or {})
    left = _resolve(left, substitution)
    right = _resolve(right, substitution)
    if left == right:
        return substitution
    if isinstance(left, Variable):
        if _occurs(left, right, substitution):
            return None
        substitution[left.name] = right
        return substitution
    if isinstance(right, Variable):
        if _occurs(right, left, substitution):
            return None
        substitution[right.name] = left
        return substitution
    if isinstance(left, Constant) and isinstance(right, Constant):
        return substitution if left.name == right.name else None
    if isinstance(left, Function) and isinstance(right, Function):
        if left.symbol != right.symbol or len(left.args) != len(right.args):
            return None
        for left_arg, right_arg in zip(left.args, right.args):
            substitution = unify_terms(left_arg, right_arg, substitution)
            if substitution is None:
                return None
        return substitution
    return None


def unify_atoms(
    left: Atom,
    right: Atom,
    substitution: Optional[Mapping[str, Term]] = None,
) -> Optional[Dict[str, Term]]:
    """Return a most-general substitution unifying two atoms, or ``None``."""
    if left.predicate != right.predicate or len(left.terms) != len(right.terms):
        return None
    substitution = dict(substitution or {})
    for left_term, right_term in zip(left.terms, right.terms):
        substitution = unify_terms(left_term, right_term, substitution)
        if substitution is None:
            return None
    return substitution


def apply_term(term: Term, substitution: Mapping[str, Term]) -> Term:
    """Apply a substitution to a term."""
    return _resolve(term, substitution)


def apply_atom(atom: Atom, substitution: Mapping[str, Term]) -> Atom:
    """Apply a substitution to an atom."""
    return Atom(
        atom.predicate,
        tuple(_resolve(term, substitution) for term in atom.terms),
    )


def _term_variables(term: Term) -> Set[str]:
    if isinstance(term, Variable):
        return {term.name}
    if isinstance(term, Function):
        result: Set[str] = set()
        for arg in term.args:
            result |= _term_variables(arg)
        return result
    return set()


def _atom_variables(atom: Atom) -> Set[str]:
    result: Set[str] = set()
    for term in atom.terms:
        result |= _term_variables(term)
    return result


def safe_ground(
    rules: Iterable[FirstOrderRule],
    facts: Iterable[Atom],
    max_groundings: int = 10_000,
    max_attempts: int = 200_000,
) -> List[GroundRule]:
    """Ground first-order rules against a finite set of ground facts.

    Every consequent variable must occur in the antecedents (safety).  Facts
    must be ground.  Matching is by unification against the supplied facts, so
    no new terms are invented.  Raises :class:`FirstOrderError` for unsafe rules
    or non-ground facts, and :class:`FirstOrderLimit` when ``max_groundings`` or
    ``max_attempts`` is exceeded; no partial result is returned.
    """
    facts = tuple(facts)
    for fact in facts:
        if not fact.is_ground():
            raise FirstOrderError(f"facts must be ground; got {fact}")

    grounded: List[GroundRule] = []
    seen: Set[Tuple[str, Atom]] = set()
    attempts = 0

    for rule in rules:
        consequent_variables = _atom_variables(rule.consequent)
        antecedent_variables: Set[str] = set()
        for antecedent in rule.antecedents:
            antecedent_variables |= _atom_variables(antecedent)
        unsafe = consequent_variables - antecedent_variables
        if unsafe:
            raise FirstOrderError(
                f"unsafe rule {rule.name!r}: variables {sorted(unsafe)} do not "
                "occur in the antecedents"
            )

        substitutions: List[Dict[str, Term]] = []

        def search(index: int, substitution: Dict[str, Term]) -> None:
            nonlocal attempts
            if index == len(rule.antecedents):
                substitutions.append(dict(substitution))
                return
            for fact in facts:
                attempts += 1
                if attempts > max_attempts:
                    raise FirstOrderLimit(
                        f"safe grounding exceeded max_attempts={max_attempts}; "
                        "no complete result is available"
                    )
                extended = unify_atoms(
                    rule.antecedents[index], fact, substitution
                )
                if extended is not None:
                    search(index + 1, extended)

        search(0, {})

        for substitution in substitutions:
            consequent = apply_atom(rule.consequent, substitution)
            if not consequent.is_ground():
                raise FirstOrderError(
                    f"grounding of rule {rule.name!r} produced a non-ground "
                    f"consequent {consequent}"
                )
            key = (rule.name, consequent)
            if key in seen:
                continue
            if len(grounded) >= max_groundings:
                raise FirstOrderLimit(
                    f"safe grounding exceeded max_groundings="
                    f"{max_groundings}; no complete result is available"
                )
            seen.add(key)
            grounded.append(
                GroundRule(
                    rule.name,
                    tuple(
                        apply_atom(antecedent, substitution)
                        for antecedent in rule.antecedents
                    ),
                    consequent,
                    rule.strict,
                )
            )

    return grounded


def to_literal(atom: Atom) -> Literal:
    """Convert a ground atom to a propositional ``Literal``.

    This is the only bridge to the ground core; the core itself is unchanged.
    """
    if not atom.is_ground():
        raise FirstOrderError(
            f"cannot convert non-ground atom {atom} to a propositional literal"
        )
    return Literal(str(atom))
