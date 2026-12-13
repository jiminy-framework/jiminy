## @file temporal.py
## @brief Finite cyclic SCMs with documented fixed-point semantics.

"""Finite cyclic structural causal models and their fixed-point semantics.

The deterministic :class:`~jiminy.causal.model.CausalModel` requires an acyclic
graph.  This optional module handles cyclic equations explicitly.  It reuses the
same ``Variable`` and ``StructuralEquation`` types but performs its own
validation (known parents, one equation per endogenous variable) and does not
require acyclicity.

Cycle policies (explicit, never silently truncated):

- ``"reject"`` — raise :class:`CyclicModelError` if the equation graph has a
  cycle; otherwise evaluate topologically (identical to the acyclic model).
- ``"fixed_point"`` — enumerate all fixed points by exact search over the finite
  endogenous domains.  Returns every fixed point; if none exists, raises
  :class:`CyclicModelError`.
- ``"unique"`` — like ``"fixed_point"`` but requires exactly one fixed point.
  Zero fixed points raise :class:`CyclicModelError`; more than one raises
  :class:`AmbiguousFixedPointError`.
- ``"least_fixed_point"`` — synchronously iterate from the bottom value
  ``min(domain)`` of each endogenous variable.  If the iteration stabilises,
  return that fixed point.  If it does not stabilise within
  ``max_iterations``, raise :class:`TemporalLimit`.  This is the least fixed
  point only for monotone equations over ordered domains; for non-monotone
  equations it may oscillate and then raise (it never returns a truncated
  result).

All enumeration is guarded by ``max_assignments`` and raises
:class:`TemporalLimit` instead of returning a partial result.

Limitations: domains must be finite and discrete; ``least_fixed_point`` assumes
comparable domain values (``min`` is used) and monotone equations for the
least-fixed-point reading.  Time-indexed (temporal) variables, delay equations
and continuous dynamics are out of scope; the module provides fixed-point
semantics and bounded iteration only.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from .model import (
    StructuralEquation,
    Variable,
    expression_names,
    validate_expression,
)


class CyclicModelError(ValueError):
    """Raised for invalid cyclic models or unsolvable fixed-point queries."""


class AmbiguousFixedPointError(CyclicModelError):
    """Raised when ``policy="unique"`` finds more than one fixed point."""


class TemporalLimit(RuntimeError):
    """Raised when cyclic evaluation exceeds an explicit limit."""


_POLICIES = ("reject", "fixed_point", "unique", "least_fixed_point")


class CyclicModel:
    """A finite cyclic structural causal model."""

    def __init__(
        self,
        variables: Iterable[Variable],
        equations: Iterable[StructuralEquation],
        name: str = "",
        description: str = "",
    ) -> None:
        self.variables: Dict[str, Variable] = {}
        for variable in variables:
            if variable.name in self.variables:
                raise CyclicModelError(f"duplicate variable {variable.name!r}")
            self.variables[variable.name] = variable
        self.equations: Dict[str, StructuralEquation] = {}
        for equation in equations:
            if equation.target in self.equations:
                raise CyclicModelError(
                    f"duplicate equation for {equation.target!r}"
                )
            self.equations[equation.target] = equation
        self.name = str(name or "")
        self.description = str(description or "")
        self.exogenous = frozenset(
            name for name, variable in self.variables.items() if variable.exogenous
        )
        self._validate()

    def _validate(self) -> None:
        for name, equation in self.equations.items():
            if name not in self.variables:
                raise CyclicModelError(
                    f"equation target {name!r} is not a variable"
                )
            if name in self.exogenous:
                raise CyclicModelError(
                    f"exogenous variable {name!r} must not have an equation"
                )
            for parent in equation.parents:
                if parent not in self.variables:
                    raise CyclicModelError(
                        f"equation for {name!r} references unknown parent "
                        f"{parent!r}"
                    )
            if equation.expression is not None:
                try:
                    validate_expression(equation.expression)
                    names = expression_names(equation.expression)
                except Exception as exc:
                    raise CyclicModelError(
                        f"equation for {name!r} is invalid: {exc}"
                    ) from exc
                unknown = sorted(names - set(self.variables))
                if unknown:
                    raise CyclicModelError(
                        f"equation for {name!r} references unknown variables "
                        f"{unknown}"
                    )
                undeclared = sorted(names - set(equation.parents))
                if undeclared:
                    raise CyclicModelError(
                        f"equation for {name!r} references undeclared parents "
                        f"{undeclared}"
                    )
        for name in self.variables:
            if name not in self.exogenous and name not in self.equations:
                raise CyclicModelError(
                    f"endogenous variable {name!r} has no equation"
                )

    # ------------------------------------------------------------------
    # Cycle detection
    # ------------------------------------------------------------------
    def cycles(self) -> List[Tuple[str, ...]]:
        """Return the cycles found in the equation dependency graph."""
        state: Dict[str, int] = {}
        stack: List[str] = []
        found: List[Tuple[str, ...]] = []

        def visit(name: str) -> None:
            state[name] = 1
            stack.append(name)
            equation = self.equations.get(name)
            parents = equation.parents if equation is not None else ()
            for parent in parents:
                if state.get(parent, 0) == 0:
                    visit(parent)
                elif state.get(parent) == 1:
                    index = stack.index(parent)
                    found.append(tuple(stack[index:]))
            stack.pop()
            state[name] = 2

        for name in sorted(self.variables):
            if state.get(name, 0) == 0:
                visit(name)
        return found

    # ------------------------------------------------------------------
    # Evaluation
    # ------------------------------------------------------------------
    def _check_exogenous(self, exogenous: Mapping[str, Any]) -> Dict[str, Any]:
        exogenous = dict(exogenous)
        if set(exogenous) != set(self.exogenous):
            raise CyclicModelError(
                f"exogenous values must assign exactly {sorted(self.exogenous)}; "
                f"got {sorted(exogenous)}"
            )
        for name, value in exogenous.items():
            if value not in self.variables[name].domain:
                raise CyclicModelError(
                    f"value {value!r} of {name!r} is outside its domain"
                )
        return exogenous

    def _check_world_domains(self, world: Mapping[str, Any]) -> None:
        """Raise if any assigned value lies outside its variable's domain."""
        for name, value in world.items():
            variable = self.variables.get(name)
            if variable is not None and value not in variable.domain:
                raise CyclicModelError(
                    f"value {value!r} of {name!r} is outside its domain "
                    f"{variable.domain!r}"
                )

    def _topological_order(self) -> Tuple[str, ...]:
        order: List[str] = []
        visiting: Set[str] = set()
        visited: Set[str] = set()

        def visit(name: str) -> None:
            if name in visited:
                return
            if name in visiting:
                raise CyclicModelError(
                    f"cycle detected involving {name!r}"
                )
            visiting.add(name)
            equation = self.equations.get(name)
            if equation is not None:
                for parent in equation.parents:
                    visit(parent)
            visiting.remove(name)
            visited.add(name)
            if name not in self.exogenous:
                order.append(name)

        for name in sorted(self.variables):
            visit(name)
        return tuple(order)

    def _require_total_order(
        self, domains: Mapping[str, Sequence[Any]]
    ) -> None:
        """Raise unless every domain is totally ordered by ``<=``.

        ``least_fixed_point`` uses ``min`` and pointwise ``<=``; both are only
        well defined for a total order.  Partially ordered domains (for
        example sets compared by inclusion) can leave incomparable fixed points
        with no least element.
        """
        for name, domain in domains.items():
            values = list(domain)
            for lower in values:
                for upper in values:
                    try:
                        comparable = (lower <= upper) or (upper <= lower)
                    except TypeError as exc:
                        raise CyclicModelError(
                            f"domain of {name!r} is not totally ordered; "
                            "least_fixed_point requires a total order"
                        ) from exc
                    if not comparable:
                        raise CyclicModelError(
                            f"domain of {name!r} is not totally ordered "
                            f"({lower!r} and {upper!r} are incomparable); "
                            "least_fixed_point requires a total order"
                        )

    def _endogenous_assignments(self) -> Iterable[Dict[str, Any]]:
        endogenous = sorted(self.equations)
        domains = [self.variables[name].domain for name in endogenous]
        for values in product(*domains):
            yield dict(zip(endogenous, values))

    def _apply_equations(
        self, exogenous: Mapping[str, Any], assignment: Mapping[str, Any]
    ) -> Dict[str, Any]:
        world = dict(exogenous)
        world.update(assignment)
        return {
            name: self.equations[name].evaluate(world)
            for name in self.equations
        }

    def check_monotone(
        self,
        exogenous: Mapping[str, Any],
        max_pairs: int = 200_000,
    ) -> Dict[str, Any]:
        """Exhaustively check that the equation map is monotone.

        Monotonicity is the precondition that makes synchronous iteration from
        the bottom value converge to the **least** fixed point (Kleene).  The
        check is exact for finite models: for every pair of endogenous
        assignments ``a <= b`` (pointwise, using the natural order on domain
        values), it verifies ``F(a) <= F(b)`` pointwise.

        Returns ``monotone`` (``True``/``False``/``None`` when the check was
        truncated), ``complete``, ``pairs_checked`` and, for a violation, a
        witness.  Domains must be totally ordered; otherwise a
        :class:`CyclicModelError` is raised.
        """
        if max_pairs <= 0:
            raise ValueError("max_pairs must be positive")
        exogenous = self._check_exogenous(exogenous)
        endogenous = sorted(self.equations)
        self._require_total_order(
            {name: self.variables[name].domain for name in endogenous}
        )
        assignments = list(self._endogenous_assignments())
        pairs_checked = 0
        for lower in assignments:
            for upper in assignments:
                try:
                    ordered = all(
                        lower[name] <= upper[name] for name in endogenous
                    )
                except TypeError as exc:
                    raise CyclicModelError(
                        "check_monotone requires totally ordered domain values"
                    ) from exc
                if not ordered:
                    continue
                pairs_checked += 1
                if pairs_checked > max_pairs:
                    return {
                        "monotone": None,
                        "complete": False,
                        "pairs_checked": pairs_checked,
                        "reason": (
                            f"monotonicity check exceeded max_pairs={max_pairs}"
                        ),
                    }
                f_lower = self._apply_equations(exogenous, lower)
                f_upper = self._apply_equations(exogenous, upper)
                violated = [
                    name
                    for name in endogenous
                    if not (f_lower[name] <= f_upper[name])
                ]
                if violated:
                    return {
                        "monotone": False,
                        "complete": True,
                        "pairs_checked": pairs_checked,
                        "witness": {
                            "lower": dict(lower),
                            "upper": dict(upper),
                            "f_lower": f_lower,
                            "f_upper": f_upper,
                            "violated_variables": violated,
                        },
                    }
        return {
            "monotone": True,
            "complete": True,
            "pairs_checked": pairs_checked,
        }

    def evaluate(
        self,
        exogenous: Mapping[str, Any],
        policy: str = "reject",
        max_assignments: int = 200_000,
        max_iterations: int = 10_000,
        require_monotone: bool = False,
    ) -> Dict[str, Any]:
        """Evaluate the model under a documented cycle policy.

        Returns a dictionary with ``world`` (when a single world is determined),
        ``fixed_points``, ``policy``, ``complete``, ``cycles``, ``iterations``
        and ``assignments``.  For ``least_fixed_point`` the result also carries
        a ``guarantees`` record:

        - ``is_fixed_point``: the returned world satisfies every equation;
        - ``monotonicity``: ``"verified"`` when :meth:`check_monotone` succeeded,
          ``"not_verified"`` otherwise;
        - ``is_least``: true only when monotonicity was verified (Kleene's
          theorem); otherwise the returned world is *a* fixed point reached by
          synchronous iteration, not a guaranteed least fixed point.

        ``require_monotone=True`` makes the precondition explicit: the
        monotonicity check is run and a non-monotone model raises
        :class:`CyclicModelError` instead of silently returning a non-least
        fixed point.

        For ``least_fixed_point`` the ``fixed_points`` list contains only the
        point reached by iteration and ``fixed_points_complete`` is ``False``:
        other fixed points may exist.  Use the ``fixed_point`` or ``unique``
        policy to enumerate all fixed points.
        """
        if policy not in _POLICIES:
            raise ValueError(
                f"policy must be one of {_POLICIES}, got {policy!r}"
            )
        if max_assignments <= 0 or max_iterations <= 0:
            raise ValueError("limits must be positive")
        exogenous = self._check_exogenous(exogenous)
        cycles = self.cycles()

        if policy == "reject":
            if cycles:
                raise CyclicModelError(
                    f"cyclic equation graph detected: {cycles}"
                )
            world = dict(exogenous)
            for name in self._topological_order():
                world[name] = self.equations[name].evaluate(world)
            for name, value in world.items():
                if value not in self.variables[name].domain:
                    raise CyclicModelError(
                        f"value {value!r} of {name!r} is outside its domain"
                    )
            return {
                "world": world,
                "fixed_points": [world],
                "policy": policy,
                "complete": True,
                "cycles": [],
                "iterations": 0,
                "assignments": 0,
            }

        endogenous = sorted(self.equations)
        domains = [self.variables[name].domain for name in endogenous]

        if policy in ("fixed_point", "unique"):
            fixed_points: List[Dict[str, Any]] = []
            assignments = 0
            for values in product(*domains):
                assignments += 1
                if assignments > max_assignments:
                    raise TemporalLimit(
                        f"fixed-point search exceeded max_assignments="
                        f"{max_assignments}; no complete result is available"
                    )
                assignment = dict(zip(endogenous, values))
                world = dict(exogenous)
                world.update(assignment)
                if all(
                    self.equations[name].evaluate(world) == assignment[name]
                    for name in endogenous
                ):
                    fixed_points.append(world)
            if not fixed_points:
                raise CyclicModelError(
                    "the cyclic model has no fixed point"
                )
            if policy == "unique" and len(fixed_points) > 1:
                raise AmbiguousFixedPointError(
                    f"the cyclic model has {len(fixed_points)} fixed points; "
                    "the unique policy requires exactly one"
                )
            world = fixed_points[0] if len(fixed_points) == 1 else None
            return {
                "world": world,
                "fixed_points": fixed_points,
                "policy": policy,
                "complete": True,
                "cycles": cycles,
                "iterations": 0,
                "assignments": assignments,
            }

        # least_fixed_point: synchronous iteration from the bottom value.
        # Check the precondition BEFORE iterating so that a non-monotone model
        # raises CyclicModelError instead of oscillating into TemporalLimit.
        monotone_report: Optional[Dict[str, Any]] = None
        if require_monotone:
            self._require_total_order(
                {name: self.variables[name].domain for name in endogenous}
            )
            monotone_report = self.check_monotone(exogenous)
            if not monotone_report["complete"]:
                raise TemporalLimit(
                    "cannot establish the least-fixed-point guarantee: "
                    + str(
                        monotone_report.get(
                            "reason", "monotonicity check was truncated"
                        )
                    )
                )
            if not monotone_report["monotone"]:
                raise CyclicModelError(
                    "least_fixed_point requires monotone equations; "
                    "the model is not monotone"
                )
        current = dict(exogenous)
        try:
            for name in endogenous:
                current[name] = min(self.variables[name].domain)
        except TypeError as exc:
            raise CyclicModelError(
                "least_fixed_point requires totally ordered domain values"
            ) from exc
        iterations = 0
        while True:
            iterations += 1
            if iterations > max_iterations:
                raise TemporalLimit(
                    f"least-fixed-point iteration did not converge within "
                    f"max_iterations={max_iterations}; no result is returned"
                )
            new_world = dict(exogenous)
            for name in endogenous:
                new_world[name] = self.equations[name].evaluate(current)
            self._check_world_domains(new_world)
            if new_world == current:
                if require_monotone:
                    guarantees = {
                        "is_fixed_point": True,
                        "monotonicity": "verified",
                        "is_least": True,
                        "monotone_report": monotone_report,
                    }
                else:
                    guarantees = {
                        "is_fixed_point": True,
                        "monotonicity": "not_verified",
                        "is_least": False,
                    }
                return {
                    "world": new_world,
                    "fixed_points": [new_world],
                    "fixed_points_complete": False,
                    "policy": policy,
                    "complete": True,
                    "cycles": cycles,
                    "iterations": iterations,
                    "assignments": 0,
                    "guarantees": guarantees,
                }
            current = new_world
