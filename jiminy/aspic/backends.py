## @file backends.py
## @brief Pluggable semantics backends for ASPIC+ abstract frameworks.

"""Pluggable semantics backends.

The reference backend is the exhaustive subset enumeration used by
``jiminy.aspic.semantics``.  The native backend uses backtracking and the
characteristic function, avoiding the full powerset.  An optional SAT backend
is available only when an external solver is installed; absence is reported
explicitly, never silently replaced by a different semantics.
"""

from __future__ import annotations

from itertools import combinations
from typing import Dict, FrozenSet, Iterable, List, Sequence, Set, Tuple

from .arguments import Argument
from .attacks import Defeat
from . import semantics as reference


class BackendError(RuntimeError):
    """Base class for backend failures."""


class BackendUnavailable(BackendError):
    """Raised when an optional backend dependency is not installed."""


class BackendLimit(BackendError):
    """Raised when a backend exceeds an explicit enumeration limit."""


class SemanticsBackend:
    """Common interface for semantics backends."""

    name = "abstract"

    def extensions(
        self,
        semantics: str,
        arguments: Sequence[Argument],
        defeats: Iterable[Defeat],
        max_subsets: int = 1_000_000,
    ) -> List[FrozenSet[Argument]]:
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r})"


class ReferenceBackend(SemanticsBackend):
    """Exhaustive reference enumeration (current production algorithm)."""

    name = "reference"

    def extensions(self, semantics, arguments, defeats, max_subsets=1_000_000):
        return reference.extensions(
            semantics, arguments, defeats, max_subsets=max_subsets
        )


class NativeBackend(SemanticsBackend):
    """Backtracking backend with no external dependency.

    It implements the same documented semantics as the reference backend and
    is differentially tested against it.  Enumeration limits raise
    :class:`BackendLimit` instead of returning a partial result.
    """

    name = "native"

    def extensions(self, semantics, arguments, defeats, max_subsets=1_000_000):
        items = list(arguments)
        n = len(items)
        index = {a: i for i, a in enumerate(items)}
        attacks: List[Set[int]] = [set() for _ in range(n)]
        incoming: List[Set[int]] = [set() for _ in range(n)]
        for defeat in defeats:
            attacker = index[defeat.attacker]
            target = index[defeat.target]
            attacks[attacker].add(target)
            incoming[target].add(attacker)

        def conflict_free(chosen: Set[int]) -> bool:
            return not any(attacks[i] & chosen for i in chosen)

        def defends(chosen: Set[int], target: int) -> bool:
            return all(
                any(attacker in attacks[member] for member in chosen)
                for attacker in incoming[target]
            )

        def admissible(chosen: Set[int]) -> bool:
            return conflict_free(chosen) and all(
                defends(chosen, member) for member in chosen
            )

        def can_include(start: int, chosen: Set[int]) -> bool:
            if start in attacks[start]:
                return False
            if attacks[start] & chosen:
                return False
            if any(start in attacks[member] for member in chosen):
                return False
            return True

        def grounded() -> FrozenSet[Argument]:
            chosen: Set[int] = set()
            changed = True
            while changed:
                changed = False
                for i in range(n):
                    if i not in chosen and defends(chosen, i):
                        chosen.add(i)
                        changed = True
            return frozenset(items[i] for i in chosen)

        def all_conflict_free() -> List[FrozenSet[Argument]]:
            result: List[FrozenSet[Argument]] = []
            chosen: Set[int] = set()

            def recurse(start: int) -> None:
                if start == n:
                    if len(result) >= max_subsets:
                        raise BackendLimit(
                            f"native backend exceeded max_subsets={max_subsets}; "
                            "no complete result is available"
                        )
                    result.append(frozenset(items[i] for i in chosen))
                    return
                # Exclude.
                recurse(start + 1)
                # Include if conflict-free.
                if can_include(start, chosen):
                    chosen.add(start)
                    recurse(start + 1)
                    chosen.remove(start)

            recurse(0)
            return result

        def maximal(sets: List[FrozenSet[Argument]]) -> List[FrozenSet[Argument]]:
            return [S for S in sets if not any(S < T for T in sets)]

        def all_admissible() -> List[FrozenSet[Argument]]:
            result = []
            chosen: Set[int] = set()

            def recurse(start: int) -> None:
                if start == n:
                    if admissible(chosen):
                        if len(result) >= max_subsets:
                            raise BackendLimit(
                                f"native backend exceeded max_subsets={max_subsets}; "
                                "no complete result is available"
                            )
                        result.append(frozenset(items[i] for i in chosen))
                    return
                recurse(start + 1)
                if can_include(start, chosen):
                    chosen.add(start)
                    recurse(start + 1)
                    chosen.remove(start)

            recurse(0)
            return result

        def all_complete() -> List[FrozenSet[Argument]]:
            complete = []
            for S in all_admissible():
                chosen = {index[a] for a in S}
                defended = {i for i in range(n) if defends(chosen, i)}
                if defended <= chosen:
                    complete.append(S)
            return complete

        def stable() -> List[FrozenSet[Argument]]:
            result = []
            for S in all_conflict_free():
                chosen = {index[a] for a in S}
                if all(
                    any(target in attacks[member] for member in chosen)
                    for target in range(n)
                    if target not in chosen
                ):
                    result.append(S)
            return result

        if semantics == "conflict_free":
            result = all_conflict_free()
        elif semantics == "admissible":
            result = all_admissible()
        elif semantics == "complete":
            result = all_complete()
        elif semantics == "grounded":
            result = [grounded()]
        elif semantics == "preferred":
            result = maximal(all_admissible())
        elif semantics == "stable":
            result = stable()
        elif semantics == "naive":
            result = maximal(all_conflict_free())
        else:
            raise ValueError(
                "semantics must be one of conflict_free, admissible, complete, "
                "grounded, preferred, stable, naive"
            )
        return reference._sort_extensions(result)


class SATBackend(SemanticsBackend):
    """Optional SAT backend.

    Uses ``pysat`` when available.  If the dependency is absent, construction
    raises :class:`BackendUnavailable` with an explicit message.  The SAT
    encoding is intentionally minimal (stable and preferred); other semantics
    fall back to the native backend, and this is reported in ``notes``.
    """

    name = "sat"

    def __init__(self) -> None:
        try:
            from pysat.solvers import Solver  # type: ignore
        except Exception as exc:  # pragma: no cover - environment dependent
            raise BackendUnavailable(
                "SAT backend requires the optional 'python-sat' package "
                "(pysat); install it or use backend='native'"
            ) from exc
        self._solver_cls = Solver
        self.notes: List[str] = []

    def extensions(self, semantics, arguments, defeats, max_subsets=1_000_000):
        # The optional solver is used for stable extensions.  For other
        # semantics we deliberately reuse the native backend and record that
        # the external solver was not used.
        if semantics != "stable":
            self.notes.append(
                f"semantics={semantics} computed by the native backend; "
                "the SAT encoding currently covers stable extensions"
            )
            return NativeBackend().extensions(
                semantics, arguments, defeats, max_subsets=max_subsets
            )
        return self._stable(arguments, defeats, max_subsets)

    def _stable(self, arguments, defeats, max_subsets):
        items = list(arguments)
        n = len(items)
        index = {a: i for i, a in enumerate(items)}
        attack_pairs = {(index[d.attacker], index[d.target]) for d in defeats}
        # Variables 1..n mean "argument is in the extension".
        clauses = []
        # Conflict-free: not both i and j when i attacks j.
        for i, j in attack_pairs:
            clauses.append([-(i + 1), -(j + 1)])
        # Every argument outside is attacked by some member: for each j,
        # j in S OR (some i in S with i attacks j).
        for j in range(n):
            clause = [j + 1]
            for i, target in attack_pairs:
                if target == j:
                    clause.append(i + 1)
            clauses.append(clause)
        results = []
        for model in self._solve_all(clauses, n, max_subsets):
            S = frozenset(items[i] for i in range(n) if model[i] > 0)
            results.append(S)
        return reference._sort_extensions(results)

    def _solve_all(self, clauses, n, max_subsets):
        solver = self._solver_cls(name="g3")
        for clause in clauses:
            solver.add_clause(clause)
        results = []
        while True:
            if len(results) >= max_subsets:
                solver.delete()
                raise BackendLimit(
                    f"SAT backend exceeded max_subsets={max_subsets}"
                )
            if not solver.solve():
                break
            model = solver.get_model()
            results.append(model)
            # Block this model.
            solver.add_clause([-literal for literal in model])
        solver.delete()
        return results


BACKENDS = {
    "reference": ReferenceBackend,
    "native": NativeBackend,
    "sat": SATBackend,
}


def get_backend(name: str) -> SemanticsBackend:
    try:
        factory = BACKENDS[name]
    except KeyError as exc:
        raise ValueError(
            "backend must be one of " + ", ".join(sorted(BACKENDS))
        ) from exc
    return factory()


def compute_extensions(
    backend: str,
    semantics: str,
    arguments: Sequence[Argument],
    defeats: Iterable[Defeat],
    max_subsets: int = 1_000_000,
) -> List[FrozenSet[Argument]]:
    return get_backend(backend).extensions(
        semantics, arguments, defeats, max_subsets=max_subsets
    )
