## @file learning.py
## @brief Limited structure learning for finite deterministic SCMs (C27).

"""Limited structure learning for finite deterministic causal models.

This module learns a :class:`~jiminy.causal.model.CausalModel` from a table of
complete, deterministic observations.  It is deliberately limited; it does not
claim to discover causality from correlation.

Assumptions
-----------
- Variables are finite and discrete with known domains.
- The structural equations are deterministic: the value of every endogenous
  variable is a total function of a subset of the variables earlier in the
  supplied order.
- The supplied ``order`` is a topological order (parents before children).
  This order must come from domain knowledge or from interventions; the learner
  never infers edge directions from observational data alone.
- The observations are complete (every row assigns every variable a value in
  its domain) and cover every combination of the parents of each learned
  equation, so the learned equation is a total function.

What is learned
---------------
For each endogenous variable the learner selects the smallest set of earlier
variables that determines it and builds an exact lookup table over that set.
The resulting model is validated with ``CausalModel.validate`` and reproduces
every observation.

Identifiability limits
----------------------
- Only *a* minimal deterministic representation is returned, not necessarily
  the true causal graph.  When several earlier variables determine a child
  equally well (for example a deterministic chain where a descendant is also a
  function of an ancestor), the learner picks the first minimal set in the
  supplied order.
- Incomplete data can yield underdetermined equations or an explicit
  :class:`LearningError`; it is never silently imputed.
- Correlational structure alone cannot orient edges.  Without a justified
  order (or interventions) the result is only a compact description of the
  data, not a causal claim.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from .model import CausalModel, StructuralEquation, Variable


class LearningError(ValueError):
    """Raised when the data or the learning assumptions are inconsistent."""


def _validate_inputs(
    observations: Sequence[Mapping[str, Any]],
    variables: Sequence[Variable],
    order: Sequence[str],
    exogenous: Optional[Iterable[str]],
    max_parents: Optional[int],
) -> Tuple[Dict[str, Variable], FrozenOrder]:
    if not observations:
        raise LearningError("at least one observation is required")

    variable_map: Dict[str, Variable] = {}
    for variable in variables:
        if variable.name in variable_map:
            raise LearningError(f"duplicate variable {variable.name!r}")
        variable_map[variable.name] = variable

    names = [variable.name for variable in variables]
    if len(order) != len(names) or set(order) != set(names):
        raise LearningError(
            "order must be a permutation of the variable names; "
            f"got {list(order)!r} for {names!r}"
        )

    if exogenous is None:
        exogenous_set = {
            variable.name for variable in variables if variable.exogenous
        }
    else:
        exogenous_set = set(exogenous)
        unknown = exogenous_set - set(names)
        if unknown:
            raise LearningError(
                f"exogenous set contains unknown variables: {sorted(unknown)!r}"
            )

    if max_parents is not None:
        if not isinstance(max_parents, int) or max_parents < 0:
            raise LearningError("max_parents must be a non-negative integer")

    expected_names = set(names)
    for index, row in enumerate(observations):
        if not isinstance(row, Mapping):
            raise LearningError(f"observation {index} is not a mapping")
        row_names = set(row.keys())
        if row_names != expected_names:
            missing = sorted(expected_names - row_names)
            extra = sorted(row_names - expected_names)
            raise LearningError(
                f"observation {index} has the wrong variables "
                f"(missing={missing!r}, extra={extra!r})"
            )
        for name in names:
            value = row[name]
            if value not in variable_map[name].domain:
                raise LearningError(
                    f"observation {index} assigns {value!r} to {name!r}, "
                    f"outside its domain {variable_map[name].domain!r}"
                )

    rebuilt = [
        Variable(
            variable.name,
            variable.domain,
            exogenous=(variable.name in exogenous_set),
            description=variable.description,
        )
        for variable in variables
    ]
    rebuilt_map = {variable.name: variable for variable in rebuilt}
    return rebuilt_map, FrozenOrder(tuple(order), exogenous_set)


class FrozenOrder:
    """A validated topological order plus its exogenous set."""

    def __init__(self, order: Tuple[str, ...], exogenous: Set[str]) -> None:
        self.order = order
        self.exogenous = frozenset(exogenous)
        self.position = {name: index for index, name in enumerate(order)}

    def earlier(self, name: str) -> List[str]:
        return [n for n in self.order if self.position[n] < self.position[name]]


def _build_table(
    observations: Sequence[Mapping[str, Any]],
    child: str,
    parents: Tuple[str, ...],
    variable_map: Mapping[str, Variable],
) -> Optional[Dict[Tuple[Any, ...], Any]]:
    table: Dict[Tuple[Any, ...], Any] = {}
    for row in observations:
        key = tuple(row[parent] for parent in parents)
        value = row[child]
        if key in table:
            if table[key] != value:
                return None
        else:
            table[key] = value

    expected = 1
    for parent in parents:
        expected *= len(variable_map[parent].domain)
    if len(table) != expected:
        return None
    return table


def _table_function(
    table: Mapping[Tuple[Any, ...], Any], parents: Tuple[str, ...]
) -> Any:
    def function(environment: Mapping[str, Any]) -> Any:
        return table[tuple(environment[parent] for parent in parents)]

    return function


def learn_model(
    observations: Sequence[Mapping[str, Any]],
    variables: Sequence[Variable],
    order: Sequence[str],
    exogenous: Optional[Iterable[str]] = None,
    max_parents: Optional[int] = None,
    name: str = "learned",
    description: str = "",
) -> CausalModel:
    """Learn a finite deterministic SCM from complete observations.

    Parameters
    ----------
    observations:
        Complete rows mapping every variable to a value in its domain.
    variables:
        The variable declarations (names and finite domains).
    order:
        A topological order of all variables (parents before children).  It must
        be justified by domain knowledge or interventions; it is not inferred.
    exogenous:
        Optional explicit exogenous set.  Defaults to the variables flagged as
        exogenous.  When supplied it overrides those flags.
    max_parents:
        Optional cap on the number of parents considered per equation.  If the
        data needs more parents, a :class:`LearningError` is raised instead of
        silently truncating.
    name, description:
        Metadata stored on the returned model.

    Raises
    ------
    LearningError
        If the inputs are inconsistent, the data is non-deterministic or
        incomplete for every admissible parent set, or ``max_parents`` is too
        small.
    """
    variable_map, frozen = _validate_inputs(
        observations, variables, order, exogenous, max_parents
    )

    equations: List[StructuralEquation] = []
    for child in frozen.order:
        if child in frozen.exogenous:
            continue
        earlier = frozen.earlier(child)
        limit = len(earlier) if max_parents is None else min(max_parents, len(earlier))
        learned: Optional[Tuple[Tuple[str, ...], Dict[Tuple[Any, ...], Any]]] = None
        for size in range(limit + 1):
            for parents in combinations(earlier, size):
                table = _build_table(observations, child, parents, variable_map)
                if table is not None:
                    learned = (parents, table)
                    break
            if learned is not None:
                break
        if learned is None:
            raise LearningError(
                f"could not learn a deterministic equation for {child!r} with "
                f"at most {limit} parent(s); the data may be non-deterministic, "
                "incomplete, or the order may not be topological"
            )
        parents, table = learned
        equations.append(
            StructuralEquation(
                child,
                parents,
                function=_table_function(table, parents),
                description=f"learned table over {parents!r}",
            )
        )

    model = CausalModel(
        list(variable_map.values()),
        equations,
        name=name,
        description=description
        or "Learned from deterministic observations with a supplied topological order.",
    )
    issues = model.validate()
    if issues:
        raise LearningError(
            "learned model failed validation: " + "; ".join(issues)
        )
    return model
