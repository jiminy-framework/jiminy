## @file sensitivity.py
## @brief Formal model/graph perturbation sensitivity for causal models.

"""Formal sensitivity of a causal query to structural perturbations.

This module distinguishes two kinds of sensitivity:

- **Intervention sensitivity** (:func:`jiminy.causal.causes.intervention_sensitivity`):
  the effect of the do-operator on one variable, with the structural model held
  fixed.
- **Model/graph perturbation sensitivity** (this module): the effect of changing
  the structural equations themselves.

Perturbation semantics are explicit and deterministic:

- ``remove_edge(model, parent, child, exogenous)`` replaces the equation of
  ``child`` with one that evaluates the original equation while holding
  ``parent`` fixed at its actual value in ``exogenous``.  The edge
  ``parent -> child`` disappears from the perturbed graph; the child's
  dependence on its other parents is preserved.  The parent itself is
  unchanged because it is upstream of the removed edge.
- ``replace_equation(model, variable, value)`` replaces the equation of
  ``variable`` with the constant ``value``.  All incoming edges to
  ``variable`` are removed.

Both operations return a NEW :class:`~jiminy.causal.model.CausalModel`; the
input model is never modified.  Perturbed models may use Python-function
equations internally and therefore need not be serializable.

All queries are exhaustive over finite domains and raise
:class:`~jiminy.causal.model.CausalLimit` instead of returning partial
results.  No probabilities are inferred.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .causes import CauseSearchResult, actual_causes
from .model import (
    CausalLimit,
    CausalModel,
    CausalModelError,
    StructuralEquation,
)

_PERTURBATION_KINDS = ("remove_edge", "replace_equation")


@dataclass(frozen=True)
class Perturbation:
    """A structural perturbation of a causal model.

    ``kind`` is ``"remove_edge"`` (then ``target`` is the child and ``parent``
    the removed parent) or ``"replace_equation"`` (then ``target`` is the
    variable and ``value`` the constant it is set to).
    """

    kind: str
    target: str
    parent: Optional[str] = None
    value: Any = None

    def __post_init__(self) -> None:
        if self.kind not in _PERTURBATION_KINDS:
            raise CausalModelError(
                f"unknown perturbation kind {self.kind!r}; expected one of "
                f"{_PERTURBATION_KINDS}"
            )
        if self.kind == "remove_edge" and not self.parent:
            raise CausalModelError(
                "remove_edge perturbation requires a parent"
            )

    def as_dict(self) -> Dict[str, Any]:
        return {
            "kind": self.kind,
            "target": self.target,
            "parent": self.parent,
            "value": self.value,
        }


def _rebuild(
    model: CausalModel, equations: Mapping[str, StructuralEquation]
) -> CausalModel:
    return CausalModel(
        list(model.variables.values()),
        list(equations.values()),
        name=model.name,
        description=model.description,
    )


def remove_edge(
    model: CausalModel,
    parent: str,
    child: str,
    exogenous: Mapping[str, Any],
) -> CausalModel:
    """Return a new model with the ``parent -> child`` edge removed.

    The child's equation is replaced by one that evaluates the original
    equation while holding ``parent`` at its actual value in ``exogenous``.
    Raises :class:`CausalModelError` for unknown variables, an exogenous child,
    or a ``parent`` that is not a parent of ``child``.
    """
    if parent not in model.variables:
        raise CausalModelError(f"unknown variable {parent!r}")
    if child not in model.equations:
        raise CausalModelError(
            f"cannot remove an edge into {child!r}: not an endogenous variable "
            "with a structural equation"
        )
    equation = model.equations[child]
    if parent not in equation.parents:
        raise CausalModelError(
            f"{parent!r} is not a parent of {child!r}"
        )
    actual = model.evaluate(exogenous=exogenous)
    fixed_value = actual[parent]
    original_evaluate = equation.evaluate

    def evaluate_with_fixed_parent(
        environment: Mapping[str, Any],
        _evaluate=original_evaluate,
        _parent=parent,
        _value=fixed_value,
    ) -> Any:
        environment = dict(environment)
        environment[_parent] = _value
        return _evaluate(environment)

    new_parents = tuple(p for p in equation.parents if p != parent)
    new_equation = StructuralEquation(
        child,
        new_parents,
        function=evaluate_with_fixed_parent,
        description=(
            f"{equation.description} [edge {parent}->{child} removed; "
            f"{parent} fixed at {fixed_value!r}]"
        ).strip(),
    )
    equations = dict(model.equations)
    equations[child] = new_equation
    return _rebuild(model, equations)


def replace_equation(
    model: CausalModel, variable: str, value: Any
) -> CausalModel:
    """Return a new model whose equation for ``variable`` is a constant.

    Raises :class:`CausalModelError` for an unknown or exogenous variable, or a
    value outside the variable's domain.
    """
    if variable not in model.equations:
        raise CausalModelError(
            f"cannot replace the equation of {variable!r}: not an endogenous "
            "variable with a structural equation"
        )
    domain = model.variables[variable].domain
    if value not in domain:
        raise CausalModelError(
            f"value {value!r} is outside the domain of {variable!r}: {domain!r}"
        )

    def constant_equation(
        environment: Mapping[str, Any], _value=value
    ) -> Any:
        return _value

    equations = dict(model.equations)
    equations[variable] = StructuralEquation(
        variable,
        (),
        function=constant_equation,
        description=f"constant {value!r}",
    )
    return _rebuild(model, equations)


def apply_perturbation(
    model: CausalModel,
    perturbation: Perturbation,
    exogenous: Mapping[str, Any],
) -> CausalModel:
    """Apply a :class:`Perturbation` and return the perturbed model."""
    if perturbation.kind == "remove_edge":
        return remove_edge(
            model, perturbation.parent, perturbation.target, exogenous
        )
    if perturbation.kind == "replace_equation":
        return replace_equation(model, perturbation.target, perturbation.value)
    raise CausalModelError(
        f"unknown perturbation kind {perturbation.kind!r}"
    )


def default_perturbations(
    model: CausalModel, exogenous: Mapping[str, Any]
) -> List[Perturbation]:
    """Enumerate a complete structural sensitivity set.

    Every edge is removed once, and every endogenous variable is replaced by
    each of its domain values different from its actual value.
    """
    actual = model.evaluate(exogenous=exogenous)
    perturbations: List[Perturbation] = [
        Perturbation("remove_edge", child, parent=parent)
        for parent, child in model.graph()
    ]
    for variable in sorted(model.equations):
        for value in model.variables[variable].domain:
            if value != actual[variable]:
                perturbations.append(
                    Perturbation("replace_equation", variable, value=value)
                )
    return perturbations


def sensitivity_analysis(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    perturbations: Optional[List[Perturbation]] = None,
    max_worlds: int = 200_000,
    max_perturbations: int = 10_000,
) -> Dict[str, Any]:
    """Report how structural perturbations change the outcome and its causes.

    Compares the baseline actual-cause search with the result on each perturbed
    model.  When ``perturbations`` is omitted, :func:`default_perturbations` is
    used.  Raises :class:`CausalLimit` if the perturbation set or any cause
    search exceeds its explicit limit; no partial result is returned.
    """
    actual = model.evaluate(exogenous=exogenous)
    if outcome_variable not in actual:
        raise CausalModelError(f"unknown outcome variable {outcome_variable!r}")
    if outcome_value is None:
        outcome_value = actual[outcome_variable]

    if perturbations is None:
        perturbations = default_perturbations(model, exogenous)
    if len(perturbations) > max_perturbations:
        raise CausalLimit(
            f"sensitivity analysis exceeded max_perturbations="
            f"{max_perturbations}; no complete result is available"
        )

    baseline = actual_causes(
        model,
        exogenous,
        outcome_variable,
        outcome_value,
        max_worlds=max_worlds,
    )
    baseline_keys = {cause.variables for cause in baseline.causes}

    entries: List[Dict[str, Any]] = []
    for perturbation in perturbations:
        perturbed = apply_perturbation(model, perturbation, exogenous)
        world = perturbed.evaluate(exogenous=exogenous)
        outcome = world[outcome_variable]
        holds = outcome == outcome_value
        if holds:
            causes = actual_causes(
                perturbed,
                exogenous,
                outcome_variable,
                outcome_value,
                max_worlds=max_worlds,
            )
        else:
            causes = CauseSearchResult([], 0)
        perturbed_keys = {cause.variables for cause in causes.causes}
        entries.append(
            {
                "perturbation": perturbation.as_dict(),
                "outcome": outcome,
                "outcome_changed": outcome != actual[outcome_variable],
                "outcome_holds": holds,
                "causes": [cause.as_dict() for cause in causes.causes],
                "removed_causes": [
                    cause.as_dict()
                    for cause in baseline.causes
                    if cause.variables not in perturbed_keys
                ],
                "added_causes": [
                    cause.as_dict()
                    for cause in causes.causes
                    if cause.variables not in baseline_keys
                ],
                "evaluations": causes.evaluations,
            }
        )

    return {
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "actual_outcome": actual[outcome_variable],
        "baseline_causes": [cause.as_dict() for cause in baseline.causes],
        "perturbations": entries,
        "assumptions": [
            "finite deterministic acyclic structural causal model",
            "remove_edge holds the parent at its actual value, severing only "
            "that edge",
            "replace_equation sets the variable to a constant, severing all "
            "incoming edges",
            "perturbed models are rebuilt from scratch; the input is unchanged",
            "structural perturbation sensitivity is not intervention "
            "sensitivity and is not probabilistic",
        ],
        "note": (
            "model/graph perturbation sensitivity; distinct from "
            "intervention_sensitivity, which applies the do-operator to the "
            "fixed model"
        ),
    }
