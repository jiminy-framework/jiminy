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

    def evaluate(
        self,
        exogenous: Mapping[str, Any],
        policy: str = "reject",
        max_assignments: int = 200_000,
        max_iterations: int = 10_000,
    ) -> Dict[str, Any]:
        """Evaluate the model under a documented cycle policy.

        Returns a dictionary with ``world`` (when a single world is determined),
        ``fixed_points``, ``policy``, ``complete``, ``cycles``, ``iterations``
        and ``assignments``.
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
        current = dict(exogenous)
        for name in endogenous:
            current[name] = min(self.variables[name].domain)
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
            if new_world == current:
                return {
                    "world": new_world,
                    "fixed_points": [new_world],
                    "policy": policy,
                    "complete": True,
                    "cycles": cycles,
                    "iterations": iterations,
                    "assignments": 0,
                }
            current = new_world
